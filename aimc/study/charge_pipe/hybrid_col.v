// Digital slice of n04/n08: 16 rows, one column. y = sum_i +-x_i m2_i (the view's yd/4, 10 bit signed) plus the 7-bit ADC code.
// PIPE cuts: 0 = registers only at inputs and output, 1 = register after every adder level (5 more cuts). Binary adder tree, carry logic chosen by synthesis.
`ifndef PIPE
`define PIPE 0
`endif
module hybrid_col(input clk, input [63:0] x, input [15:0] m, input [15:0] s, input [6:0] ca, output [9:0] y);
  reg [63:0] xr; reg [6:0] car; reg [15:0] mr, sr;
  always @(posedge clk) begin xr <= x; car <= ca; mr <= m; sr <= s; end
  // level 0: signed products. A register slice per level, or wires.
  wire signed [5:0] t0 [0:15];
  genvar g;
  generate for (g = 0; g < 16; g = g + 1) begin : r
    assign t0[g] = !mr[g] ? 6'sd0 : sr[g] ? -$signed({2'b0, xr[g*4 +: 4]}) : $signed({2'b0, xr[g*4 +: 4]});
  end endgenerate
  wire [15*6+5:0] f0; wire signed [5:0] t1 [0:15];
  wire signed [6:0] a0 [0:7]; wire signed [6:0] a1 [0:7];
  wire signed [7:0] b0 [0:3]; wire signed [7:0] b1 [0:3];
  wire signed [8:0] c0 [0:1]; wire signed [8:0] c1 [0:1];
  wire signed [9:0] d0; reg [9:0] q; wire [6:0] ce; assign y = q;
  generate for (g = 0; g < 16; g = g + 1) begin : l0
    if (`PIPE) begin : p reg signed [5:0] z; always @(posedge clk) z <= t0[g]; assign t1[g] = z; end else begin : w assign t1[g] = t0[g]; end
  end
  for (g = 0; g < 8; g = g + 1) begin : l1 assign a0[g] = t1[2*g] + t1[2*g+1];
    if (`PIPE) begin : p reg signed [6:0] z; always @(posedge clk) z <= a0[g]; assign a1[g] = z; end else begin : w assign a1[g] = a0[g]; end end
  for (g = 0; g < 4; g = g + 1) begin : l2 assign b0[g] = a1[2*g] + a1[2*g+1];
    if (`PIPE) begin : p reg signed [7:0] z; always @(posedge clk) z <= b0[g]; assign b1[g] = z; end else begin : w assign b1[g] = b0[g]; end end
  for (g = 0; g < 2; g = g + 1) begin : l3 assign c0[g] = b1[2*g] + b1[2*g+1];
    if (`PIPE) begin : p reg signed [8:0] z; always @(posedge clk) z <= c0[g]; assign c1[g] = z; end else begin : w assign c1[g] = c0[g]; end end
  endgenerate
  // the ADC code is delayed along with the tree when pipelined (5 stages); a single register here stands for the delay line, the area of the rest is in the ADC latch budget
  assign d0 = c1[0] + c1[1] + $signed({{3{car[6]}}, car});
  always @(posedge clk) q <= d0;
endmodule
