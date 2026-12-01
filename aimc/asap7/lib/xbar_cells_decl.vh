// xbar_cells_decl.vh: resistive crossbar cells (RRAM / PCM), two devices per
// weight: G+ on column 2j, G- on column 2j+1. Shared by every current-domain tile.

  parameter real    g_max      = 10u              from (0:inf);  // S, device at |w| = WMAX
  parameter real    g_min      = `NI(0.1u, 0)     from [0:inf);  // S, reset-state floor of every device
  parameter real    sigma_g    = `NI(0.02, 0)     from [0:inf);  // programming error, sigma dG/G
  parameter real    nu         = `NI(0.05, 0)     from [0:inf);  // drift exponent, G ~ (t / 1 s)^-nu
  parameter real    sigma_nu   = `NI(0.002, 0)    from [0:inf);  // device spread of nu (PCM worst case ~0.01)
  parameter real    t_drift    = 3600             from [1:inf);  // s since programming
  parameter integer drift_comp = 1                from [0:1];    // 1: global drift gain correction
  parameter real    r_wire     = `NI(2.0, 0)      from [0:inf);  // ohm per cell pitch, word- and bitline
  parameter real    rn         = `NI(0.01, 0)     from [0:inf);  // read noise, sigma I / I per device

  real gp[0:`NW-1], gn[0:`NW-1];    // device conductances, after error and drift
  real vr[0:`NR-1];                 // row (wordline driver) voltages
  real ip[0:`NC-1], in_[0:`NC-1];   // column currents into the virtual ground
  real e_cells;                     // J, cell dissipation of one read
  real wl_d, bl_t, bl_r[0:`NR-1], wlf[0:2*`NW-1], veff, gk, ivar, nrm;
  integer xa, xb, xk;               // scratch counters of xbar_mvm.vh
  real t_on;                        // s, read pulse length (set by the tile)

  // conductance of physical column c in row i: even c = G+, odd c = G-
`ifndef XBAR_GC
`define XBAR_GC
`define GC(i, c) ((((c) % 2) == 0) ? gp[(i) * `NC + (c) / 2] : gn[(i) * `NC + (c) / 2])
`endif
