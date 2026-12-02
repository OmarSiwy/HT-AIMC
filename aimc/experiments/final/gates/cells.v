// functions of the ASAP7 cells used (note the inverting FA, HA and flop outputs)
module AOI22xp5_ASAP7_75t_R(input A1, A2, B1, B2, output Y); assign Y = ~((A1 & A2) | (B1 & B2)); endmodule
module INVx1_ASAP7_75t_R(input A, output Y); assign Y = ~A; endmodule
module FAx1_ASAP7_75t_R(input A, B, CI, output CON, SN); assign CON = ~((A & B) | (B & CI) | (A & CI)); assign SN = ~(A ^ B ^ CI); endmodule
module HAxp5_ASAP7_75t_R(input A, B, output CON, SN); assign CON = ~(A & B); assign SN = ~(A ^ B); endmodule
module DFFHQNx1_ASAP7_75t_R(input CLK, D, output reg QN); always @(posedge CLK) QN <= ~D; endmodule
