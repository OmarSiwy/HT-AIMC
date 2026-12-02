// clocked: a NEW vector every cycle; the output must equal the exact sum of the vector 19 edges earlier, every cycle. 4 weight sets (random, all +, all -, sparse), 400 vectors each, extremes included.
module tb; localparam N = 128, W = 16, LAT = 19;
  reg clk = 0; reg [N*6-1:0] x; reg [N-1:0] dp, dn; wire [W-1:0] sum; integer r, s, v, e, xi, bad = 0, n = 0, seed = 7; reg [W-1:0] hist [0:63]; integer con;
  top_bit_column_128 dut (.clk(clk), .x(x), .xb(~x), .dp(dp), .dn(dn), .sum(sum)); always #5 clk = ~clk;
  initial begin for (s = 0; s < 4; s = s+1) begin con = 0;
    for (r = 0; r < N; r = r+1) begin e = $random(seed); dp[r] = (s == 1) | ((s == 0) & e[0] & e[1]) | ((s == 3) & (e[3:0] == 0)); dn[r] = ((s == 2) | ((s == 0) & e[0] & ~e[1]) | ((s == 3) & (e[3:0] == 1))); con = con + (dn[r] ? 4 : 0) - 128; end
    for (v = 0; v < 400; v = v+1) begin @(negedge clk); if (v > LAT) begin n = n+1; if (((sum + con) & ((1<<W)-1)) !== hist[LAT-1]) bad = bad+1; end
      for (e = 63; e > 0; e = e-1) hist[e] = hist[e-1]; e = 0;
      for (r = 0; r < N; r = r+1) begin xi = (v % 10 == 3) ? 31 : (v % 10 == 7) ? -31 : ($random(seed) % 32); x[r*6 +: 6] = xi; e = e + (dp[r] ? 4*xi : dn[r] ? -4*xi : 0); end
      hist[0] = e; end end
    $display("N=%0d latency=%0d checked=%0d bad=%0d", N, LAT, n, bad); $finish; end
endmodule
