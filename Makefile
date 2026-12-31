SIM ?= verilator
TOPLEVEL_LANG ?= verilog
VERILOG_SOURCES += $(PWD)/rtl/sync_ram.sv
COCOTB_TOPLEVEL = sync_ram
COCOTB_TEST_MODULES = test_sync_ram
export PYTHONPATH := $(PWD)/tb:$(PYTHONPATH)
WAVES = 1
EXTRA_ARGS += --trace --trace-fst --trace-structs
include $(shell cocotb-config --makefiles)/Makefile.sim
lint:
	verilator --lint-only -Wall rtl/*.sv
