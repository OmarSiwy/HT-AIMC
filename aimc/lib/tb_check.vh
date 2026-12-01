// tb_check.vh: self-check macros. Every check prints got, want and ok=0/1,
// so a check that never ran cannot pass (VerA testbench convention).

`ifndef TB_CHECK_VH
`define TB_CHECK_VH

`define CHECK(NAME, GOT, WANT, TOL) \
  $strobe("%s got=%g want=%g ok=%d", NAME, GOT, WANT, (abs((GOT) - (WANT)) <= (TOL)))

// one-sided: pass when GOT <= LIMIT
`define CHECKLE(NAME, GOT, LIMIT) \
  $strobe("%s got=%g want<=%g ok=%d", NAME, GOT, LIMIT, ((GOT) <= (LIMIT)))

// one-sided: pass when GOT >= LIMIT
`define CHECKGE(NAME, GOT, LIMIT) \
  $strobe("%s got=%g want>=%g ok=%d", NAME, GOT, LIMIT, ((GOT) >= (LIMIT)))

`endif
