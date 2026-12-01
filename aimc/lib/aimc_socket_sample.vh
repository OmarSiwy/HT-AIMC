// aimc_socket_sample.vh: first statements inside the start event.
// The row register re-quantises each code voltage to its 4-bit activation.

      for (i = 0; i < `NR; i = i + 1) begin
        xc[i] = floor(`XMAX * vx[i] / max(V(vdd, vss), 1e-3) + 0.5);
        if (xc[i] < 0)     xc[i] = 0;
        if (xc[i] > `XMAX) xc[i] = `XMAX;
      end
