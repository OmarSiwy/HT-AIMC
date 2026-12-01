"""Arithmetic of analog segment summing on c01 (sky130A card, c01's own numbers): area, time, power, A, B, TOPS/W per design and corner. -> results/derive.json, results/table.md
Inputs, all read-only: study/charge_static/params.json (c01 area items, widths, reference buffers), c01_ref.json (c01 per corner as study/topology measured it: 'huge' and 'hn40' comparators),
results/floor_*.json (this directory's floor runs), results/buf.json, results/smpn.json (this directory's decks), the card (fringe density, device rules).
Area per tile instance (64 rows x 4 columns), AREA.md items as charge_static counts them, power-of-two range as its amendment counts it (checked below against 30.34 mm2):
  cells / 0.9 + dummy / 0.9 (none when the reference is a signal line) + rows + n_conv x (comparator and CDAC / 0.8 + logic / 0.7 + range bank + trim and clock) + level-bus buffer + CDAC buffer
  + shifter and recombination per conversion + summing stages.   n_conv = 32 / H (8 interleaved converters per conversion group, as c01).
CDAC of c_s per side: plates at the card's M1-M4 fringe density, reference drivers and samplers widened with c_s (same settling), a second bank of the same size (range), reference buffer current ~ c_s.
Two-pair comparator (P4x) = two comparator cores in parallel on shared outputs: twice the comparator area and energy, noise referred to the sum x sqrt 2 (superposition; not simulated), same decision time.
ASSUMED (not kit, not paper): hn40 comparator area = the 0.94 mm2 that study/topology's table adds, spread per converter;
chain: the buffers stay biased all the time; E_ADC of the view is kept whatever c_s is; utilisations 0.9 / 0.8 / 0.7 as charge_static."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
AIMC = HERE.parents[2]
sys.path[:0] = [str(AIMC / "flow")]
import prim
CARD = json.load(open(AIMC / "flow/kit/sky130A/card.json"))
CS = json.load(open(AIMC / "study/charge_static/params.json"))["views"]["c01_tall_seg"]
REF = json.load(open(HERE / "c01_ref.json"))["corners"]
R = CARD["rules"]
A_T = R["min_transistor_footprint"]["value"]
DA = lambda w: prim.device_area(w, R["poly_width_min"]["value"], 0, R["poly_overhang_of_gate"]["value"], R["sd_extension_end"]["value"], R["diff_space"]["value"], R["poly_space_min"]["value"])
D14 = CARD["passives"]["fringe_mom"]["stack_m1_m4_density_F_um2"]
std = lambda t: t * A_T / 0.70
IT, AD, W = CS["inclusive_area"], CS["area_um2"]["adc_detail_um2"], CS["widths"]
RB = IT["ref_buffer"]["detail"]
CORNERS = ["tt/27/1.8", "ss/-40/1.62", "ss/125/1.62", "fs/125/1.62", "sf/125/1.62"]
E_SA, K, N = 5e-15, 256, 256
HN40_UM2 = (31.28 - 30.34) * 1e6 / 8192          # study/topology/results/c01/table.md: inclusive mm2 of c_hn40 minus p0, per converter


def cdac(cs):
    k = cs / 50e-15
    return 2 * cs / D14 + 8 * 2 * DA(W["w_ref"] * k) + 2 * DA(W["w_s"] * k)


def conv(cmp_, cs, two_pair=False):
    """um2 of one converter with everything charged per converter."""
    a = (AD["comparator"] + cdac(cs)) / 0.8 + AD["logic"] / 0.7 + (cdac(cs) / 0.8 + std(3 * 24)) + (std(7 * 24 + 14) + 0.10 * AD["logic"] / 0.7)
    a += HN40_UM2 if cmp_ == "hn40" else 0.0
    if two_pair:
        a += (AD["comparator"] + 2 * cs / D14 + 2 * DA(W["w_s"] * cs / 50e-15)) / 0.8     # a second whole comparator core in parallel on the same outputs (noise x sqrt 2 by superposition), two more sampling capacitors and samplers; one trim
    return a


def tile(d):
    H, n = d["H"], 32 / d["H"]
    cells = CS["area_um2"]["cell_um2"] / 0.9
    dummy = CS["area_um2"]["dummy_um2"] / 0.9 if d.get("dummy", True) else 0.0
    rows = IT["items_um2"]["3 row DAC / drivers + input registers + decode"]["um2"]
    refs = RB["row level bus"]["area_um2"] / 0.8 + RB["CDAC references"]["area_um2"] / 0.8 * (n / 32) * (d["cs"] / 50e-15)
    nb = 4 // H
    dig = (4 * std(16 * 3 * 6) + 4 * std(16 * (28 + 24)) * (1 + ((nb - 1) / nb if nb > 1 else 0))) / H
    stage = d.get("buf_um2", 0.0) * 4 * (H - 1) / H / 0.8
    parts = dict(cells=cells, dummy=dummy, rows=rows, converters=n * conv(d["cmp"], d["cs"], d.get("two_pair", False)), refs=refs, digital=dig, stage=stage)
    return sum(parts.values()), parts


def e_adc(v, bits=8):
    return (100e-15 * bits + 1e-18 * 4.0 ** bits) * v * v


def row(d, c):
    ref = REF[c][d["cmp"]]
    v, p = float(c.split("/")[2]), ref["params"]
    t = ref["t_iss"] * d.get("t_fac", {}).get(c, d.get("t_fac_all", 1.0))
    A = 2 * K * N / (2 * t) / 1e12
    a_um2, parts = tile(d)
    mm2 = a_um2 * 256 / 1e6
    H = d["H"]
    e_op = ref["e_op"] - 4 * (1 - 1 / H) * (e_adc(v) + 8 * p["e_cmp"] + E_SA) + (4 / H * 8 * p["e_cmp"] if d.get("two_pair") else 0.0)
    e_vec = 256 * 2 * e_op + E_SA * N + E_SA * N * (K // (64 * H) - 1) * 2
    p_floor = e_vec / (2 * t)
    p_ref = (RB["row level bus"]["i_A"] + RB["CDAC references"]["i_A"] / H * d["cs"] / 50e-15) * 1.8 * 256
    p_buf = d.get("buf_A", 0.0) * v * 256 * (H - 1)
    return dict(A=A, mm2=mm2, B=A / mm2 * 100, tops_w_floor=A / p_floor, tops_w=A / (p_floor + p_ref + p_buf), t_iss=t, p_W=dict(floor=p_floor, ref=p_ref, stage=p_buf), parts=parts)


def floor(tag):
    o = {}
    for c in ("sf/125/1.62", "fs/125/1.62"):
        f = HERE / f"results/floor_{tag}_{c.replace('/', '_')}.json"
        if f.exists():
            r = json.load(open(f)); o[c] = (r["mean"], r["se"], r["snr_min"], r["clip"], r["rows"])
    return o


BUFJ = {(r["kind"], r["corner"]): r for r in json.load(open(HERE / "results/buf.json"))} if (HERE / "results/buf.json").exists() else {}
buf_um2 = lambda k: 8 * DA(64 if k == "fast" else 150)                       # charge_static's reference-buffer convention: 4 x 2 DA(W)
# the buffer has to settle inside t_dac: the cycle stretches by what it lacks (simulated 100 mV step to 66 uV, ideal tail source)
chain_t = {c: 1 + max(0.0, BUFJ[("fast", c)]["t_settle_66uV_s"] - REF[c]["hn40"]["params"]["t_dac"]) / REF[c]["hn40"]["t_iss"] for c in CORNERS} if BUFJ else {}
P128 = {"ss/-40/1.62": 31.74 / 30.68}                                          # 128-row line: charge_static's nr128 t_iss against nr64 at the cold corner (amendment.md), no gain taken elsewhere
DESIGNS = {      # name: design and the tag of its floor run. 'today' = c01's noise model as it stands; 'smp' = with the simulated kT/C of the sampled converter nodes; 'rep' = narrow layers written again into idle segments
    "c01 hn40, today":                              dict(H=1, cmp="hn40", cs=50e-15, floor="c01_hn40_a"),
    "c01 hn40, smp":                                dict(H=1, cmp="hn40", cs=50e-15, floor="c01_hn40_s"),
    "c01 hn40, smp, CDAC 200 fF":                   dict(H=1, cmp="hn40", cs=200e-15, floor="c01_hn40_s_ch200"),
    "c01 hn40, smp, CDAC 500 fF":                   dict(H=1, cmp="hn40", cs=500e-15, floor="c01_hn40_s_ch500"),
    "c01 hn40, smp, CDAC 1 pF":                     dict(H=1, cmp="hn40", cs=1000e-15, floor="c01_hn40_s_ch1000"),
    "avg4 charge sharing (256-row column), today":  dict(H=4, cmp="hn40", cs=50e-15, floor="avg4_hn40_a"),
    "P4 two 128-row lines, hn40, today":            dict(H=4, cmp="hn40", cs=50e-15, dummy=False, t_fac=P128, floor="p4_hn40_a"),
    "P2 two 64-row lines, hn40, today":             dict(H=2, cmp="hn40", cs=50e-15, dummy=False, floor="p2_hn40_a"),
    "P2, huge, today":                              dict(H=2, cmp="huge", cs=50e-15, dummy=False, floor="p2_huge_a"),
    "P2, hn40, smp":                                dict(H=2, cmp="hn40", cs=50e-15, dummy=False, floor="p2_hn40_s"),
    "P2, hn40, smp, CDAC 200 fF":                   dict(H=2, cmp="hn40", cs=200e-15, dummy=False, floor="p2_hn40_s_ch200"),
    "P2, hn40, today, rep":                         dict(H=2, cmp="hn40", cs=50e-15, dummy=False, floor="p2_hn40_a_rep"),
    "P2, hn40, smp, rep":                           dict(H=2, cmp="hn40", cs=50e-15, dummy=False, floor="p2_hn40_s_rep"),
    "P2, huge, smp, rep":                           dict(H=2, cmp="huge", cs=50e-15, dummy=False, floor="p2_huge_s_rep"),
    "P4x four 64-row lines, two hn40 cores, today, gated": dict(H=4, cmp="hn40", cs=50e-15, dummy=False, two_pair=True, floor="p4x_hn40_a_gate"),
    "P4x, two hn40 cores, smp, gated":              dict(H=4, cmp="hn40", cs=50e-15, dummy=False, two_pair=True, floor="p4x_hn40_s_gate"),
    "P4x, two hn40 cores, smp, rep":                dict(H=4, cmp="hn40", cs=50e-15, dummy=False, two_pair=True, floor="p4x_hn40_s_rep"),
    "P4x, two huge cores, smp, rep":                dict(H=4, cmp="huge", cs=50e-15, dummy=False, two_pair=True, floor="p4x_huge_s_rep"),
    "LS4 level shift in the CDAC, hn40, CDAC 200 fF, smp, rep": dict(H=4, cmp="hn40", cs=200e-15, dummy=False, floor="ls4_hn40_s_ch200_rep"),
    "chain H=4 (the document), simulated buffer, fixed reference ratio, today": dict(H=4, cmp="hn40", cs=50e-15, buf_um2=buf_um2("fast"), buf_A=3.2e-3, t_fac=chain_t, floor="ch4_buf_fixedref_a"),
    "chain H=4, simulated buffer, replica-tracked ratio, today": dict(H=4, cmp="hn40", cs=50e-15, buf_um2=buf_um2("fast"), buf_A=3.2e-3, t_fac=chain_t, floor="ch4_buf_replica_a"),
    "chain H=2, simulated buffer, fixed reference ratio, today": dict(H=2, cmp="hn40", cs=50e-15, buf_um2=buf_um2("fast"), buf_A=3.2e-3, t_fac=chain_t, floor="ch2_buf_fixedref_a"),
}

if __name__ == "__main__":
    a0, _ = tile(dict(H=1, cmp="huge", cs=50e-15))
    assert abs(a0 * 256 / 1e6 - 30.34) < 0.02, a0 * 256 / 1e6                # c01 A, power-of-two range, as the amendment and study/topology's table have it
    assert abs(cdac(50e-15) - AD["cdac"]) < 0.5 and abs(row(DESIGNS["c01 hn40, today"], "tt/27/1.8")["A"] - 62.3) < 0.1
    r0 = row(dict(H=1, cmp="huge", cs=50e-15), "ss/-40/1.62")
    assert abs(r0["tops_w_floor"] - REF["ss/-40/1.62"]["huge"]["tops_w"]) < 0.02 and abs(r0["p_W"]["ref"] - IT["ref_power_W_total"]) < 0.01, r0
    conv_share = 32 * (conv("huge", 50e-15) - cdac(50e-15) / 0.8 - std(72) - std(7 * 24 + 14) - 0.1 * AD["logic"] / 0.7) / (IT["total_um2"])
    out, L = {}, ["| design | incl. mm2 | " + " | ".join(f"{c}: A / B / TOPS/W" for c in CORNERS) + " | sf/125: D, worst dB, rows | fs/125: D, worst dB, rows |", "|---|---|" + "---|" * (len(CORNERS) + 2)]
    for name, d in DESIGNS.items():
        rr = {c: row(d, c) for c in CORNERS}
        fl = floor(d["floor"])
        out[name] = dict(design={k: v for k, v in d.items()}, corners=rr, floor=fl)
        f = lambda c: "%.4f, %.1f, %s" % (fl[c][0], fl[c][2], "pass" if fl[c][4] else "FAIL") if c in fl else "not run"
        L.append(f"| {name} | {rr[CORNERS[0]]['mm2']:.1f} | " + " | ".join(f"{rr[c]['A']:.1f} / {rr[c]['B']:.0f} / {rr[c]['tops_w']:.2f}" for c in CORNERS) + f" | {f('sf/125/1.62')} | {f('fs/125/1.62')} |")
    # embedded C-DAC flash-SAR against c01's per-segment SAR (arithmetic only)
    cmp1 = AD["comparator"] / 0.8 + std(7 * 24 + 14)                           # one more full-accuracy comparator with its trim
    c8 = conv("huge", 50e-15)
    q = REF["ss/-40/1.62"]["huge"]["params"]
    fs = dict(conv_um2=c8, extra_comparator_um2=cmp1,
              no_redundancy=dict(cycles=7, comparators=3, group_um2=7 * (c8 + 2 * cmp1), c01_group_um2=8 * c8, ratio=7 * (c8 + 2 * cmp1) / (8 * c8)),
              with_redundancy=dict(cycles=8, note="1 flash + 7 SAR decisions for 8 bits: no cycle saved, three more comparators"),
              doc_7bit_time_s={c: 6 * REF[c]["huge"]["params"]["t_bit"] for c in CORNERS}, doc_claim_s=1.77e-9,
              line_as_cdac=dict(note="the line is busy for the whole conversion: n_il = 1", t_iss_s=CS["n_il_table"]["1"]["t_iss_s"], A_ss_m40=2 * K * N / (2 * CS["n_il_table"]["1"]["t_iss_s"]) / 1e12),
              t_bit_parts_ss_m40=dict(t_bit=q["t_bit"]))
    json.dump(dict(conv_share_of_c01_tile=conv_share, conv_all_per_converter_share=32 * conv("huge", 50e-15) / a0, designs=out, flash_sar=fs, hn40_um2_per_converter=HN40_UM2,
                   ktc_0p1lsb_cap_F=dict(lsb_V=1.66 * CS["corners"]["ss/-40/1.62"]["info"]["v_unit_V"], at_300K=prim.ktc_cap(0.1 * 1.66 * CS["corners"]["ss/-40/1.62"]["info"]["v_unit_V"], 300.15),
                                         at_398K=prim.ktc_cap(0.1 * 1.66 * CS["corners"]["ss/-40/1.62"]["info"]["v_unit_V"], 398.15))), open(HERE / "results/derive.json", "w"), indent=1, default=float)
    (HERE / "results/table.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"converters as c01 counts them: {conv_share * 100:.1f} % of the tile (real-valued range); with bank, trim and clock per converter: {32 * c8 / a0 * 100:.1f} % of the power-of-two tile")
    print("flash-SAR:", json.dumps(fs, default=float)[:900])
