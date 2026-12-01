// xbar_cells_init.vh: program the weight image into G+ / G- (after socket_pre).
// gp = (g_min + g_max |w+| / WMAX) (1 + sigma_g n1) (t_drift)^-(nu + sigma_nu n2) * comp

    @(initial_step) begin
      for (m = 0; m < `NW; m = m + 1) begin
        gp[m] = (g_min + g_max * max(wq[m], 0) / (1.0 * `WMAX))
              * (1 + sigma_g * $rdist_normal(s, 0, 1))
              * pow(t_drift, -(nu + sigma_nu * $rdist_normal(s, 0, 1)));
        gn[m] = (g_min + g_max * max(-wq[m], 0) / (1.0 * `WMAX))
              * (1 + sigma_g * $rdist_normal(s, 0, 1))
              * pow(t_drift, -(nu + sigma_nu * $rdist_normal(s, 0, 1)));
        if (drift_comp == 1) begin
          gp[m] = gp[m] * pow(t_drift, nu);
          gn[m] = gn[m] * pow(t_drift, nu);
        end
      end
    end
