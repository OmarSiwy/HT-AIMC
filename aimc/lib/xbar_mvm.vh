// xbar_mvm.vh: one crossbar read, inside the start event.
// In:  vr[i] row voltages, t_on read time. Out: ip[j], in_[j] (A), e_cells (J).
// Uses only its own scratch variables (xa, xb, xk), so the caller's loop
// counters survive.
//
// First-order IR drop. Ideal currents set the wire drops; each cell then sees
//   veff = vr[i] * (1 - r_wire * sum_{seg <= c} sum_{c' >= seg} G(i, c'))  wordline, driver at c = 0
//        - r_wire * sum_{seg >= i} sum_{i' <= seg} G(i', c) * vr[i']       bitline, sense at row NR-1
// Read noise: one Gaussian per physical column, sigma^2 = sum (rn * G * veff)^2.

      // wordline factor of every cell: suffix sums of G along the row, then their running sum
      for (xa = 0; xa < `NR; xa = xa + 1) begin
        bl_t = 0;
        for (xk = 2 * `NC - 1; xk >= 0; xk = xk - 1) begin
          bl_t = bl_t + `GC(xa, xk);
          wlf[xa * 2 * `NC + xk] = bl_t;               // current share crossing segment xk
        end
        wl_d = 0;
        for (xk = 0; xk < 2 * `NC; xk = xk + 1) begin
          wl_d = wl_d + wlf[xa * 2 * `NC + xk];
          wlf[xa * 2 * `NC + xk] = 1 - r_wire * wl_d;   // veff / vr from the wordline alone
        end
      end
      for (xb = 0; xb < `NC; xb = xb + 1) begin
        ip[xb]  = 0;
        in_[xb] = 0;
      end
      e_cells = 0;
      for (xk = 0; xk < 2 * `NC; xk = xk + 1) begin
        bl_t = 0;
        for (xa = 0; xa < `NR; xa = xa + 1) begin
          bl_t     = bl_t + `GC(xa, xk) * vr[xa];      // current in the segment below row xa
          bl_r[xa] = bl_t;
        end
        bl_t = 0;
        for (xa = `NR - 1; xa >= 0; xa = xa - 1) begin
          bl_t     = bl_t + bl_r[xa];
          bl_r[xa] = r_wire * bl_t;                    // bitline rise at row xa
        end
        ivar = 0;
        for (xa = 0; xa < `NR; xa = xa + 1) begin
          veff = vr[xa] * wlf[xa * 2 * `NC + xk] - bl_r[xa];
          gk   = `GC(xa, xk);
          if (xk % 2 == 0)
            ip[xk / 2] = ip[xk / 2] + gk * veff;
          else
            in_[xk / 2] = in_[xk / 2] + gk * veff;
          ivar    = ivar + (rn * gk * veff) * (rn * gk * veff);
          e_cells = e_cells + gk * veff * veff * t_on;
        end
        nrm = sqrt(ivar) * $rdist_normal(s, 0, 1);
        if (xk % 2 == 0)
          ip[xk / 2] = ip[xk / 2] + nrm;
        else
          in_[xk / 2] = in_[xk / 2] + nrm;
      end
