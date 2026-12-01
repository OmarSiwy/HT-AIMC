"""Inclusive area (study/AREA.md, eight items) and the two throughput values. python3 area.py -> results/area.json
 A = TOPS at 256 x 256; B = TOPS in 100 mm2 of inclusive area. Items not in params.json are estimated here from kit cells; every estimate's method is in NOTE."""
import json, math, sys
from pathlib import Path
import derive as D
HERE = Path(__file__).resolve().parent
KITD = HERE.parents[1] / "flow/kit/sky130A"
U = 0.70                                            # AREA.md item 8 density; the same for analog (CHOICE: no utilisation figure of our own)
NINST = 256 // 16 * 64
GAIN_B, SUM_B, ACC_B, CLK = 6, 16, 20, 1 / 8         # CHOICE: range-multiplier gain bits, block adder and pass accumulator widths, one clkbuf_4 per 8 registers
NOTE = {"1 storage": "included (SRAM 6T x 4 from min footprint); write drivers estimated as one register per weight column bit per instance",
        "2 elements": "included", "3 row": "tap switches included; input register and the tap buffer that sources the row current estimated",
        "4 converter": "included; CDAC reference buffer (gm for 8-bit settling in t_cdac) and 5-bit trim estimated", "5 range": "estimated: 8 x 6 bit digital multiplier and gain register per output",
        "6 recombination": "estimated: one block adder + register per output, one pass accumulator per 16 blocks", "7 clock, bias": "clock buffers estimated; bias and calibration engine MISSING (no estimate)",
        "8 density": "0.70 on everything"}


def std(n):
    import re, os
    if not hasattr(std, "t"):
        std.t = (Path(D.card["meta"]["pdk_root"] if not os.environ.get("PDK_ROOT") else os.environ["PDK_ROOT"]) / "sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib").read_text(); std.c = {}
    if n not in std.c:
        std.c[n] = float(re.search(r'cell \("sky130_fd_sc_hd__%s"\).*?area : ([0-9.]+)' % n, std.t, re.S)[1])
    return std.c[n]


def inclusive(v, c, p, ar):
    NR, NC = D.NR, D.NC
    ff, fa, an = std("dfxtp_1"), std("fa_1"), std("and2_0")
    n_adc = {"a02_xbar_isaac": 1, "n02_pingpong": 1, "n06_abft": NC + 1, "a03_xbar_cco": 0}.get(v, NC)
    x = {k: a for k, a in ar.items() if k not in ("cell_um2", "total", "note_t_unit_s")}
    x["write_drv"] = NC * 4 * ff
    x["in_reg"] = NR * 4 * ff
    if "g_max" in p or "g_c" in p:                  # triode rows draw static current: a source follower per row sized at gm/ID 10
        g = D.g_unit(c); i = NC * D.WMAX * g * D.CHOICE["v_rd"]
        x["tap_buffer"] = NR * 2 * D.fp(i / D.lut("nfet_01v8_lvt", c).point(gm_id=D.CHOICE["gmid_in"], l=0.15e-6).jd * 1e6, 0.15)
    gm = D.CDAC() * (D.CHOICE["nbit"] + 1) * math.log(2) / D.t_cdac(c)
    w = gm / D.CHOICE["gmid_ota"] / D.lut("pfet_01v8", ("tt", 27, 1.8)).point(gm_id=D.CHOICE["gmid_ota"], l=D.CHOICE["l_ota"] * 1e-6).jd * 1e6
    x["ref_buffer"] = n_adc * 4 * D.fp(w, D.CHOICE["l_ota"])
    x["trim"] = n_adc * (2 ** D.CHOICE["trim_bits"] * D.card["rules"]["min_transistor_footprint"]["value"] + D.CHOICE["trim_bits"] * ff)
    x["range_mult"] = NC * (8 * GAIN_B * an + 8 * (GAIN_B - 1) * fa + (8 + GAIN_B) * ff + GAIN_B * ff)
    x["recomb"] = NC * (SUM_B * (fa + ff) + ACC_B * (fa + ff) / (256 / NR))
    nff = 4 * NC + 4 * NR + NC * (8 + 2 * GAIN_B + SUM_B) + n_adc * (2 * D.CHOICE["nbit"] + D.CHOICE["trim_bits"])
    x["clock"] = nff * CLK * std("clkbuf_4")
    x = {k: a / U for k, a in x.items()}
    return sum(x.values()), x


def tops(v, R, key, passes):
    from table import t_iss
    return 2 * 256 * 256 / (passes * t_iss(v, R[v][key]["params"])) / 1e12


if __name__ == "__main__":
    import table
    out = {}
    for l in (None, 0.5, 1.0, 4.0, 8.0):
        R = D.main(str(KITD), l)
        out[str(R["_l_cell_um"])] = o = {}
        for v in D.VIEWS:
            if v == "a07_mram_rsum":
                continue
            o[v] = {}
            for k, r in R[v].items():
                s, t, vd = k.split("/"); c = (s, int(t), float(vd))
                if k not in ("tt/27/1.8", "ss/-40/1.62", "ss/125/1.62", "ff/125/1.98", "ff/-40/1.98"):
                    continue
                tot, x = inclusive(v, c, r["params"], r["area_um2"]); mm2 = tot * NINST / 1e6; ps = 2 if v == "a03_xbar_cco" else 4
                A = tops(v, R, k, ps); o[v][k] = dict(A=A, B=A / mm2 * 100, area_mm2=mm2, bare_mm2=r["area_um2"]["total"] * NINST / 1e6, passes=ps, parts={q: y * NINST / 1e6 for q, y in x.items()})
    (HERE / "results" / "area.json").write_text(json.dumps(dict(note=NOTE, by_length=out), indent=1) + "\n")
    for l, o in out.items():
        for v in ("a01_xbar_tia", "n05_os_accum", "a03_xbar_cco"):
            print("L", l, v, {k: "A %.2f B %.1f (%.1f mm2, bare %.1f)" % (x["A"], x["B"], x["area_mm2"], x["bare_mm2"]) for k, x in o[v].items() if k in ("tt/27/1.8", "ss/-40/1.62")})
    print({k: round(x, 2) for k, x in out["2.0"]["a01_xbar_tia"]["tt/27/1.8"]["parts"].items()})
