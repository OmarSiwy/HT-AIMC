// aimc_socket_push.vh: last statements inside the start event.
// The architecture has set code[], t_lat, t_iss and e_op. The result joins the
// queue and leaves t_lat later (never before the previous result); rdy stays low for t_iss; e_op is drawn from
// vdd as a constant current over t_iss.

      for (j = 0; j < `NC; j = j + 1) begin
        if (code[j] < `CMIN) code[j] = `CMIN;
        if (code[j] > `CMAX) code[j] = `CMAX;
        fq_y[((fq_head + fq_cnt) % `QD) * `NC + j] = code[j];
      end
      // due times stay in order and at least one done pulse apart
      t_last = max($abstime + t_lat, t_last + tpulse + 100p);
      fq_t[(fq_head + fq_cnt) % `QD] = t_last;
      fq_cnt = fq_cnt + 1;
      if (fq_cnt == 1)
        t_pop = fq_t[fq_head];
      qr    = 0;
      t_rdy = $abstime + t_iss;
      i_dyn = e_op / (vdd_nom * t_iss);
