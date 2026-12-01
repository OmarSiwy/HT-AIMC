// aimc_socket_decl.vh: the interface contract of every aimc_tile view.
// Included inside the module header of each architecture, right after
//   module aimc_tile(x, start, rdy, y, done, ibias, en, vdd, vss);
//
// Pins
//   x[i]   in   activation i as a code voltage: V(x[i], vss) = V(vdd, vss) * x / 15
//   start  in   rising edge samples x and starts one MVM
//   rdy    out  high when the tile accepts the next start (issue interval)
//   y[j]   out  result code: V(y[j], vss) = V(vdd, vss) * (0.5 + code / 256)
//   done   out  pulse when a new y is valid, in start order
//   ibias  in   bias current from aimc_bias, 10 uA nominal
//   en     in   enable, active high
//   vdd    io   supply; vss is the reference of every pin

  input  [0:`NR-1] x;
  input  start, ibias, en;
  output [0:`NC-1] y;
  output rdy, done;
  inout  vdd, vss;
  electrical [0:`NR-1] x;
  electrical [0:`NC-1] y;
  electrical start, rdy, done, ibias, en, vdd, vss;

  // socket specs, identical for every architecture
  parameter real    vdd_nom = 0.7   from (0:inf);    // V, supply that energy is booked at
  parameter real    vdd_min = 0.5   from (0:inf);    // V, tile dies below this
  parameter real    ib_nom  = 10u   from (0:inf);    // A, expected bias
  parameter real    vb_nom  = 0.6   from (0:inf);    // V at ibias when ib = ib_nom
  parameter real    iq      = 0     from [0:inf);    // A, static supply current when on
  parameter real    cin     = 2f    from [0:inf);    // F, each x input to vss
  parameter real    rout    = 1k    from (0:inf);    // ohm, every output
  parameter real    tr      = 20p   from (0:inf);    // s, output edge time
  parameter real    tdo     = 50p   from [0:inf);    // s, done follows y by this
  parameter real    tpulse  = 200p  from (0:inf);    // s, done pulse width
  parameter integer wseed   = 1     from [0:1000];   // weight image programmed into the array
  parameter integer seed    = 11    from [1:inf);    // mismatch and noise stream of this instance

  // socket state
  real    ib, act, vth;
  real    vx[0:`NR-1];                // input pin voltages, this time point
  integer xc[0:`NR-1];                // input codes sampled at start
  integer wq[0:`NW-1];                // weight codes, row-major i * NC + j
  integer code[0:`NC-1];              // result of the vector just started
  real    t_lat, t_iss, e_op;         // its latency, issue interval and energy
  integer s;                          // random stream, seeded once
  real    fq_t[0:`QD-1];              // result queue: due times
  integer fq_y[0:`QD*`NC-1];          // result queue: codes
  integer fq_head, fq_cnt;
  integer yq[0:`NC-1];                // codes on the y pins
  integer qd, qr;                     // done and rdy levels
  real    t_pop, t_doff, t_rdy, i_dyn, t_last;
  integer i, j, k, m, b;
  genvar  g;
