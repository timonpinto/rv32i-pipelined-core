// Register File of 32, 32-bit registers (2 combinational read ports, 1 synchronous write port)
// Hardwired x0: writes are ignored. reads return 0
// Internal WB-to-ID bypass (fast reg feature): same-cycle write-to-read on matching register
// Active-low synchronous reset clears all registers to 0

module regfile
    (input logic        clk,
    input  logic        rst_n,     // active-low synchronous reset
    input  logic [4:0]  rs1_addr,
    input  logic [4:0]  rs2_addr,
    input  logic [4:0]  rd_addr,
    input  logic [31:0] rd_wdata,
    input  logic        writeEnable,
    output logic [31:0] rs1_data,
    output logic [31:0] rs2_data);

    logic [31:0] regs [31:0]; // array for 32, 32-bit registers
    logic writeEnable2;
    assign writeEnable2 = writeEnable & (rd_addr != '0); // defensive enable against overwriting x0

    always_ff @(posedge clk) begin
        if (!rst_n) begin
            for (int i = 0; i < 32; i++) begin
                regs[i] <= '0;
            end
        end
        else begin
            if (writeEnable2) regs[rd_addr] <= rd_wdata;
        end
    end
    
    always_comb begin
        rs1_data = regs[rs1_addr];
        rs2_data = regs[rs2_addr];
        
        if (writeEnable2) begin
            if (rs1_addr == rd_addr) rs1_data = rd_wdata;
            if (rs2_addr == rd_addr) rs2_data = rd_wdata;
        end
        // Fast Register File feature, where write occurs before read, considering the same reg
        // with regards to a RAW hazard, the data is ready at end of EX, so forwarding from M
    end

endmodule
