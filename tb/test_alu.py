import cocotb
from cocotb.triggers import Timer

@cocotb.test()
async def test_smoke(dut):
    for a, b, exp in [(3, 4, 7), (10, 25, 35)]:
        dut.a.value = a
        dut.b.value = b
        await Timer(1, "ns")
        assert int(dut.c.value) == exp