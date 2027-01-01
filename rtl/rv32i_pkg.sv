// Official RV32I ISA encodings
// Defines internal control enums
// Sourced from RISC-V Unprivileged ISA Manual, Section 35.1

package rv32i_pkg;

    // Opcodes: instr[6:0]
    typedef enum logic [6:0] {
        OP_LUI      = 7'b0110111,
        OP_AUIPC    = 7'b0010111,
        OP_JAL      = 7'b1101111,
        OP_JALR     = 7'b1100111,
        OP_BRANCH   = 7'b1100011,
        OP_LOAD     = 7'b0000011,
        OP_STORE    = 7'b0100011,
        OP_IMM      = 7'b0010011,
        OP_REG      = 7'b0110011,
        OP_FENCE    = 7'b0001111,
        OP_SYSTEM   = 7'b1110011  // ECALL / EBREAK
    } opcode_t;

    // ALU Operation Select: {instr[30], funct3}
    // Standard for R type. Can be used for I type with extra decode logic
    typedef enum logic [3:0] {
        ALU_ADD  = 4'b0000, // funct7[5]=0, funct3=000
        ALU_SUB  = 4'b1000, // funct7[5]=1, funct3=000
        ALU_SLL  = 4'b0001, // funct7[5]=0, funct3=001
        ALU_SLT  = 4'b0010, // funct7[5]=0, funct3=010
        ALU_SLTU = 4'b0011, // funct7[5]=0, funct3=011
        ALU_XOR  = 4'b0100, // funct7[5]=0, funct3=100
        ALU_SRL  = 4'b0101, // funct7[5]=0, funct3=101
        ALU_SRA  = 4'b1101, // funct7[5]=1, funct3=101
        ALU_OR   = 4'b0110, // funct7[5]=0, funct3=110
        ALU_AND  = 4'b0111  // funct7[5]=0, funct3=111
    } alu_op_t;

    // Branch funct3: instr[14:12]
    typedef enum logic [2:0] {
        BR_BEQ  = 3'b000,
        BR_BNE  = 3'b001,
        BR_BLT  = 3'b100,
        BR_BGE  = 3'b101,
        BR_BLTU = 3'b110,
        BR_BGEU = 3'b111
    } branch_funct3_t;

    // Load & Store funct3: instr[14:12]
    typedef enum logic [2:0] {
        LD_LB  = 3'b000,
        LD_LH  = 3'b001,
        LD_LW  = 3'b010,
        LD_LBU = 3'b100,
        LD_LHU = 3'b101
    } load_funct3_t;
    
    typedef enum logic [2:0] {
        ST_SB = 3'b000,
        ST_SH = 3'b001,
        ST_SW = 3'b010
    } store_funct3_t;

endpackage
