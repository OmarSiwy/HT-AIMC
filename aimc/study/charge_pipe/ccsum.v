// Output side of one column (n01; n04/n08 on their codes): NB block codes (8 bit signed) -> registered adder tree -> pass weight +-1 or +-16/15 -> accumulator over the 4 'split' passes.
// 16/15 is built as 1 + 1/16 + 1/256 (relative error 2.5e-4), 8 fraction bits. SH = 1 adds a 2-bit shift per code (power-of-two LSB per tile and pass).
`ifndef NB
`define NB 16
`endif
`ifndef SH
`define SH 0
`endif
module ccsum(input clk, input [8*`NB-1:0] code, input [2*`NB-1:0] sh, input hi, input neg, input first, output reg signed [26:0] y);
  localparam L = $clog2(`NB), G = `SH ? 3 : 0;            // G: growth of the shifter
  genvar g, l;
  wire signed [8+G-1:0] v0 [0:`NB-1];
  reg signed [8+G+L-1:0] n [0:L][0:`NB-1];
  generate for (g = 0; g < `NB; g = g + 1) begin : in
    reg signed [7:0] c; reg [1:0] s;
    always @(posedge clk) begin c <= code[8*g +: 8]; s <= sh[2*g +: 2]; end
    if (`SH) begin : sc reg signed [8+G-1:0] q; always @(posedge clk) q <= $signed(c) <<< s; assign v0[g] = q; end
    else begin : ns assign v0[g] = c; end
    always @* n[0][g] = v0[g];
  end
  for (l = 1; l <= L; l = l + 1) begin : lev
    for (g = 0; g < (`NB >> l); g = g + 1) begin : a
      reg signed [8+G+l-1:0] q;
      wire signed [8+G+l-1:0] p = $signed(n[l-1][2*g]) , r = $signed(n[l-1][2*g+1]);
      always @(posedge clk) q <= p + r;
      always @* n[l][g] = q;
    end
  end endgenerate
  wire signed [8+G+L-1:0] t = n[L][0];
  localparam W = 8 + G + L + 8 + 3;                       // 8 fraction bits, x(16/15) and 4 passes: 3 more bits
  wire signed [W-1:0] e = $signed({t, 8'b0});
  reg signed [W-1:0] w1, h1, w2, acc;
  reg n1, n2, f1, f2;
  wire signed [W-1:0] e4 = e >>> 4, e8 = e >>> 8, zero = 0, wx = w2 ^ {W{n2}}, base = f2 ? zero : acc;   // kept signed: a mixed expression would shift logically
  wire [W:0] s = {base, 1'b1} + {wx, n2};                     // one adder, the +1 of the negation is its carry in
  always @(posedge clk) begin
    w1 <= e; h1 <= hi ? e4 + e8 : zero; n1 <= neg; f1 <= first;
    w2 <= w1 + h1; n2 <= n1; f2 <= f1;
    acc <= s[W:1];
    y <= acc;
  end
endmodule
