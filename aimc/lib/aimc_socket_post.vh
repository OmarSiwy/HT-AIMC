// aimc_socket_post.vh: last statements of every tile's analog block.
// Queue pop, done pulse, rdy, outputs behind rout, supply current.

    // results leave the queue in start order
    @(timer(t_pop)) begin
      for (j = 0; j < `NC; j = j + 1)
        yq[j] = fq_y[fq_head * `NC + j];
      fq_head = (fq_head + 1) % `QD;
      fq_cnt  = fq_cnt - 1;
      t_pop   = (fq_cnt > 0) ? fq_t[fq_head] : 1.0;
      qd      = 1;
      t_doff  = $abstime + tpulse;
    end
    @(timer(t_doff)) begin
      qd     = 0;
      t_doff = 1.0;
    end
    @(timer(t_rdy)) begin
      qr    = 1;
      i_dyn = 0;
      t_rdy = 1.0;
    end

    // outputs: levels change through transition, supply multiplies outside it
    for (g = 0; g < `NC; g = g + 1)
      I(y[g], vss) <+ (V(y[g], vss) - V(vdd, vss) * (0.5 + transition(yq[g] / 256.0, 0, tr))) / rout;
    I(done, vss) <+ (V(done, vss) - V(vdd, vss) * transition(qd, tdo, tr)) / rout;
    I(rdy, vss)  <+ (V(rdy, vss) - act * V(vdd, vss) * transition(qr, 0, tr)) / rout;

    // supply current: static plus the energy of the vector in flight
    I(vdd, vss) <+ act * (iq + transition(i_dyn, 0, tr));
