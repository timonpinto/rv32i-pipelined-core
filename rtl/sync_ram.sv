// Parameterized synchronous single-port RAM targeting FPGA Block RAM (BRAM)
// takes in word address of byte addressable scheme, which is assumed to be aligned given data size
// 1 cycle read and write latency
// assumes standard read first collision

module sync_ram
    #(parameter int WIDTH = 32,
      parameter int DEPTH = 2048,
      parameter string INIT_FILE = "")
    
    (input logic [$clog2(DEPTH)-1:0] wordAddress,
    input logic [WIDTH-1:0] wData,
    input logic [WIDTH/8 - 1:0] wstrb, // write mask
    input logic en, // active high read/write enable
    input logic clk,
    output logic [WIDTH-1:0] rData);

    // forced inference of BRAM
    (* ram_style = "block" *) logic [WIDTH-1:0] mem [0:DEPTH-1];

    // init bram with what's in bitstream
    initial begin
        for (int i = 0; i < DEPTH; i++) begin
            mem[i] = '0;
        end
        if (INIT_FILE != "") begin
            $readmemh(INIT_FILE, mem);
        end
    end

    always_ff @(posedge clk) begin
    if (en) begin
        for (int i = 0; i < WIDTH/8; i++) begin
            if (wstrb[i] == 1'b1) begin
                mem[wordAddress][8*i+: 8] <= wData[8*i +: 8];
            end
        end
        rData <= mem[wordAddress];
    end
    end

endmodule
