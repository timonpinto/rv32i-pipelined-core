SIM ?= verilator
TOPLEVEL_LANG ?= verilog
VERILOG_SOURCES += $(PWD)/rtl/alu.sv
COCOTB_TOPLEVEL = alu
COCOTB_TEST_MODULES = test_alu
export PYTHONPATH := $(PWD)/tb:$(PYTHONPATH)
WAVES = 1
EXTRA_ARGS += --trace --trace-fst --trace-structs
include $(shell cocotb-config --makefiles)/Makefile.sim
lint:
	verilator --lint-only -Wall rtl/*.sv
