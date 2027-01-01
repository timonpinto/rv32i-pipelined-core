import random
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer


async def init_regfile(dut):
    """Start clock and pulse active-low synchronous reset for 1 cycle."""
    cocotb.start_soon(Clock(dut.clk, 10, "ns").start())
    dut.rst_n.value = 0
    dut.rs1_addr.value = 0
    dut.rs2_addr.value = 0
    dut.rd_addr.value = 0
    dut.rd_wdata.value = 0
    dut.writeEnable.value = 0
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1


async def write_reg(dut, addr, data):
    """Commit a single synchronous write on the next rising edge."""
    dut.rd_addr.value = addr
    dut.rd_wdata.value = data
    dut.writeEnable.value = 1
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.writeEnable.value = 0


async def read_regs(dut, rs1, rs2):
    """Drive both read addresses and sample combinational outputs."""
    dut.rs1_addr.value = rs1
    dut.rs2_addr.value = rs2
    await Timer(1, "ns")
    return int(dut.rs1_data.value), int(dut.rs2_data.value)


@cocotb.test()
async def test_1_two_random_writes_and_reads(dut):
    """Write 2 random non-zero registers, then read both back."""
    await init_regfile(dut)
    rng = random.Random(2026)

    r1, r2 = rng.sample(range(1, 32), 2)
    v1 = rng.getrandbits(32)
    v2 = rng.getrandbits(32)

    await write_reg(dut, r1, v1)
    await write_reg(dut, r2, v2)

    got1, got2 = await read_regs(dut, r1, r2)
    assert got1 == v1, f"x{r1}: expected {v1:#010x}, got {got1:#010x}"
    assert got2 == v2, f"x{r2}: expected {v2:#010x}, got {got2:#010x}"


@cocotb.test()
async def test_2_read_write_read_change(dut):
    """Read a register, overwrite it, and read again to confirm the update."""
    await init_regfile(dut)
    reg = 5

    before, _ = await read_regs(dut, reg, 0)
    assert before == 0x00000000, f"expected 0 after reset, got {before:#010x}"

    await write_reg(dut, reg, 0x12345678)

    after, _ = await read_regs(dut, reg, 0)
    assert after == 0x12345678, f"expected 0x12345678 after write, got {after:#010x}"


@cocotb.test()
async def test_3_write_and_read_separate_regs(dut):
    """Write reg A while reading reg B: B must not bypass, and A updates after the clock edge."""
    await init_regfile(dut)
    reg_a, reg_b = 3, 4

    await write_reg(dut, reg_a, 0x11111111)
    await write_reg(dut, reg_b, 0x22222222)

    # Set up write to reg_a while reading reg_b (before rising edge)
    dut.rd_addr.value = reg_a
    dut.rd_wdata.value = 0xAAAA5555
    dut.writeEnable.value = 1
    got_b, _ = await read_regs(dut, reg_b, 0)
    assert got_b == 0x22222222, f"false bypass onto x{reg_b}: got {got_b:#010x}"

    # Clock once to commit reg_a, then read both
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.writeEnable.value = 0

    got_a, got_b = await read_regs(dut, reg_a, reg_b)
    assert got_a == 0xAAAA5555, f"x{reg_a} did not update: got {got_a:#010x}"
    assert got_b == 0x22222222, f"x{reg_b} corrupted: got {got_b:#010x}"


@cocotb.test()
async def test_4_same_cycle_bypass(dut):
    """Read reg, then write & read that same reg on the same cycle to verify instant bypass."""
    await init_regfile(dut)
    reg = 7

    await write_reg(dut, reg, 0xDEAD0001)

    # Baseline read: should see old data
    old1, old2 = await read_regs(dut, reg, reg)
    assert old1 == 0xDEAD0001 and old2 == 0xDEAD0001

    # writeEnable=0 with matching rd_addr must NOT bypass
    dut.rd_addr.value = reg
    dut.rd_wdata.value = 0xBAD0C0DE
    dut.writeEnable.value = 0
    no_byp1, no_byp2 = await read_regs(dut, reg, reg)
    assert no_byp1 == 0xDEAD0001, f"rs1 bypassed with writeEnable=0: got {no_byp1:#010x}"
    assert no_byp2 == 0xDEAD0001, f"rs2 bypassed with writeEnable=0: got {no_byp2:#010x}"

    # Now assert writeEnable=1 on the same cycle: bypass must fire immediately verifying it's a fast regfile
    dut.rd_wdata.value = 0xBEEF9999
    dut.writeEnable.value = 1
    byp1, byp2 = await read_regs(dut, reg, reg)
    assert byp1 == 0xBEEF9999, f"rs1 bypass failed: got {byp1:#010x}"
    assert byp2 == 0xBEEF9999, f"rs2 bypass failed: got {byp2:#010x}"

    # Commit on rising edge and drop writeEnable to confirm value persists in the register
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.writeEnable.value = 0

    stored1, stored2 = await read_regs(dut, reg, reg)
    assert stored1 == 0xBEEF9999 and stored2 == 0xBEEF9999


@cocotb.test()
async def test_5_x0_hardwired_and_reset(dut):
    """Verify x0 ignores writes and never bypasses, and rst_n clears registers."""
    await init_regfile(dut)

    # Attempt to write x0 while reading x0 (must not bypass)
    dut.rd_addr.value = 0
    dut.rd_wdata.value = 0xFFFFFFFF
    dut.writeEnable.value = 1
    byp1, byp2 = await read_regs(dut, 0, 0)
    assert byp1 == 0 and byp2 == 0, f"x0 bypassed non-zero: {byp1:#010x}, {byp2:#010x}"

    # Clock it and check x0 is still 0
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.writeEnable.value = 0
    got1, got2 = await read_regs(dut, 0, 0)
    assert got1 == 0 and got2 == 0, f"x0 was overwritten: {got1:#010x}, {got2:#010x}"

    # Verify synchronous reset clears a written register
    await write_reg(dut, 10, 0xCAFEBABE)
    dut.rst_n.value = 0
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1

    cleared, _ = await read_regs(dut, 10, 0)
    assert cleared == 0, f"x10 not cleared by reset: got {cleared:#010x}"