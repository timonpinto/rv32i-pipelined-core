module alu
    import rv32i_pkg::*;
    (input logic [31:0] a,
    input logic [31:0] b,
    input alu_op_t alu_op,
    output logic [31:0] result);

    logic signed [31:0] a_s, b_s;
    always_comb begin
        // obtain signed variants of a, b
        a_s = $signed(a);
        b_s = $signed(b);

        case (alu_op)
            ALU_ADD: result = a + b;
            ALU_SUB: result = a - b;
            ALU_SLL: result = a << b[4:0]; // shifts only consider lower 5 bits of the shift amount
            ALU_SLT: result = {31'd0, (a_s < b_s)};
            ALU_SLTU: result = {31'd0, (a < b)};
            ALU_XOR: result = a ^ b;
            ALU_SRL: result = a >> b[4:0];
            ALU_SRA: result = a_s >>> b[4:0];
            ALU_OR: result = a | b;
            ALU_AND: result = a & b;

            `ifdef SYNTHESIS
                default: result = '0;
            `else
                default: result = 'x;
            `endif
            
        endcase
    end

endmodule
