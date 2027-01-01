SIM ?= verilator
TOPLEVEL_LANG ?= verilog
VERILOG_SOURCES += $(PWD)/rtl/regfile.sv
COCOTB_TOPLEVEL = regfile
COCOTB_TEST_MODULES = test_regfile
export PYTHONPATH := $(PWD)/tb:$(PYTHONPATH)
WAVES = 1
EXTRA_ARGS += --trace --trace-fst --trace-structs
include $(shell cocotb-config --makefiles)/Makefile.sim
lint:
	verilator --lint-only -Wall rtl/*.sv
