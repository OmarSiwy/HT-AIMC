// aimc_socket_pre.vh: first statements of every tile's analog block.
// Socket initial state, weight image, bias pin, enable gate, input loading.

    @(initial_step) begin
      s       = seed;
      fq_head = 0;
      fq_cnt  = 0;
      qd      = 0;
      qr      = 1;
      i_dyn   = 0;
      t_last  = 0;
      t_pop   = 1.0;                       // 1 s: later than any run
      t_doff  = 1.0;
      t_rdy   = 1.0;
      for (j = 0; j < `NC; j = j + 1)
        yq[j] = 0;
      for (i = 0; i < `NR; i = i + 1)
        for (j = 0; j < `NC; j = j + 1)
          wq[i * `NC + j] = `WCODE(i, j, wseed);
    end

    // bias pin looks like vb_nom / ib_nom ohms (Lesson 3); checked in the testbench
    ib = V(ibias, vss) * ib_nom / vb_nom;
    I(ibias, vss) <+ ib;

    // enabled AND supply high enough, both smooth
    act = 0.25 * (1 + tanh((V(en, vss) - 0.5 * V(vdd, vss)) / 0.05))
               * (1 + tanh((V(vdd, vss) - vdd_min) / 0.05));
    vth = 0.5 * V(vdd, vss);

    // inputs load their driver; their voltages are read here for the start event
    for (g = 0; g < `NR; g = g + 1) begin
      I(x[g], vss) <+ cin * ddt(V(x[g], vss));
      vx[g] = V(x[g], vss);
    end
