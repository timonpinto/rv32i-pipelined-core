import random
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge


async def step(dut, addr, wdata=0, wstrb=0, en=1):
    """Drive inputs on falling edge, clock once, and return settled rData."""
    dut.wordAddress.value = addr
    dut.wData.value = wdata
    dut.wstrb.value = wstrb
    dut.en.value = en
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    return int(dut.rData.value)


async def init_ram(dut):
    cocotb.start_soon(Clock(dut.clk, 10, "ns").start())
    dut.wordAddress.value = 0
    dut.wData.value = 0
    dut.wstrb.value = 0
    dut.en.value = 0
    await FallingEdge(dut.clk)


@cocotb.test()
async def test_basic_and_boundaries(dut):
    """Write and read back at address 0, mid, and max (DEPTH - 1)."""
    await init_ram(dut)
    depth = int(dut.DEPTH.value)

    vectors = [
        (0, 0xDEADBEEF),
        (42, 0x12345678),
        (depth - 1, 0xCAFEBABE),
    ]

    for addr, data in vectors:
        await step(dut, addr, wdata=data, wstrb=0xF, en=1)

    for addr, expected in vectors:
        got = await step(dut, addr, wstrb=0x0, en=1)
        assert got == expected, f"addr={addr}: expected {expected:#010x}, got {got:#010x}"


@cocotb.test()
async def test_byte_strobes(dut):
    """Verify partial wstrb updates only the selected byte lanes."""
    await init_ram(dut)
    addr = 10

    # Seed word
    await step(dut, addr, wdata=0x11223344, wstrb=0xF, en=1)

    # Overwrite byte 0 to 0x112233AA
    await step(dut, addr, wdata=0xFFFFFFAA, wstrb=0b0001, en=1)
    got = await step(dut, addr, wstrb=0x0, en=1)
    assert got == 0x112233AA, f"byte 0 mask failed: got {got:#010x}"

    # Overwrite upper halfword (bytes 2 & 3) to 0xBEEF33AA
    await step(dut, addr, wdata=0xBEEF0000, wstrb=0b1100, en=1)
    got = await step(dut, addr, wstrb=0x0, en=1)
    assert got == 0xBEEF33AA, f"upper halfword mask failed: got {got:#010x}"


@cocotb.test()
async def test_enable_hold_and_read_first(dut):
    """Verify en=0 blocks writes & holds rData, and simultaneous R/W is READ_FIRST."""
    await init_ram(dut)

    await step(dut, 5, wdata=0xAAAA5555, wstrb=0xF, en=1)
    got = await step(dut, 5, wstrb=0x0, en=1)
    assert got == 0xAAAA5555

    # en=0: attempt to overwrite and read addr 5; rData must stay 0xAAAA5555
    got = await step(dut, 5, wdata=0xFFFFFFFF, wstrb=0xF, en=0)
    assert got == 0xAAAA5555, f"en=0 did not hold rData: got {got:#010x}"

    # en=0: switch address to addr 6 (holds 0), trying to overwrite and read; rData must still hold 0xAAAA5555
    got = await step(dut, 6, wstrb=0x0, en=0)
    assert got == 0xAAAA5555, f"en=0 updated rData from addr 6: got {got:#010x}"

    # READ_FIRST collision: write new data to addr 5, rData must return old data on this edge
    got = await step(dut, 5, wdata=0x01020304, wstrb=0xF, en=1)
    assert got == 0xAAAA5555, f"READ_FIRST failed (or en=0 leaked write): got {got:#010x}"

    # Next read must return the new data
    got = await step(dut, 5, wstrb=0x0, en=1)
    assert got == 0x01020304, f"post-collision read failed: got {got:#010x}"


@cocotb.test()
async def test_random_stress(dut):
    """200-cycle randomized read/write/strobe/enable stress against a golden model."""
    await init_ram(dut)
    rng = random.Random(2026)
    depth = int(dut.DEPTH.value)

    # Track only touched addresses; initialize them to 0 first so DUT matches model
    addrs = [rng.randrange(depth) for _ in range(32)]
    model = {a: 0 for a in addrs}
    for a in addrs:
        await step(dut, a, wdata=0, wstrb=0xF, en=1)

    last_rdata = await step(dut, addrs[0], wstrb=0x0, en=1)

    for cycle in range(200):
        addr = rng.choice(addrs)
        wdata = rng.getrandbits(32)
        wstrb = rng.getrandbits(4) if rng.random() < 0.5 else 0
        en = 1 if rng.random() < 0.85 else 0

        got = await step(dut, addr, wdata=wdata, wstrb=wstrb, en=en)

        if en:
            expected_rdata = model[addr]  # READ_FIRST
            new_word = model[addr]
            for byte_idx in range(4):
                if (wstrb >> byte_idx) & 1:
                    mask = 0xFF << (8 * byte_idx)
                    new_word = (new_word & ~mask) | (wdata & mask)
            model[addr] = new_word
            last_rdata = expected_rdata
        else:
            expected_rdata = last_rdata

        assert got == expected_rdata, (
            f"cycle {cycle} addr={addr} en={en} wstrb={wstrb:#x}: "
            f"expected {expected_rdata:#010x}, got {got:#010x}"
        )