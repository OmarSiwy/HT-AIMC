"""Inclusive area (study/AREA.md) and a TOPS/mm2 sweep. Usage: GEOM_NR=.. N01_LSB=.. python3 area2.py (one NR per process); sweep driver: area2_run.py.
Status of every item: I included (from card/liberty/deck), E estimated (method in the item), M missing (named, not added)."""
import json, math, sys
import derive as D, geom as G
from derive import DIG, LIBA, SIM
CC = json.load(open(D.HERE / "results/ccsum.json"))
DENS = 0.70
SC = {k: v for k, v in LIBA.items()}
ANALOG = 1.15                                                                  # overhead on analog blocks (routing, guard rings, dummies): ASSUMED 15 % as in derive.py
def cc_stage(P, c):                                                            # ccsum stage at a corner: liberty stage + clk-q + setup of the tt lib, scaled by the hd FO4 ratio
    h = G.CARD["logic"]["hd"]["fo"]
    s = h[c[0]][D.CT[c[1]]][D.VK[c[2]]]["tp_fo4"] / h["tt"]["27"]["1.8"]["tp_fo4"]
    r = DIG["tt_025C_1v80"]
    return s * (CC[P]["delay_s"] + r["clk_to_q_s"] + r["setup_s"])

def vref_um2(Cs, n_il, t_bit, vref):
    """E. CDAC reference: per tile, MOS decap and buffer sized so that the charge of the MSB decisions of the 4 columns, coherent, leaves <= 1/2 LSB (2^-9 of Vref) at the last decision.
    Events: bit k takes Cs 2^-(k+1) Vref from the rail, 8 bits, spaced t_bit; rail recovers through R_buf = 50 ohm. C_dec by scan. Buffer: gm 20 mS at gm/Id 10 -> 2 mA."""
    R = 50.0
    for Cd in (x * 1e-12 for x in (1, 2, 5, 10, 20, 40, 80, 160, 320)):
        tau = R * Cd
        err = sum(4 * Cs * vref * 2 ** -(k + 1) / Cd * math.exp(-(7 - k) * t_bit / tau) for k in range(8)) / vref
        if err <= 2 ** -9:
            break
    dec = Cd / (G.CARD["switch"]["nfet_01v8_lvt"]["caps"]["0"]["cgg_on_w"] / 0.15 * 1e0) * 2.0     # MOS gate area at 1/(C per um2), x2 layout: cgg_on_w / L gives F/um2
    return dec + 300.0, Cd                                                      # +300 um2: buffer transistors (E)

def dig_of(view, n_il, R):
    """Smallest digital MSB slice (n04, n08) that keeps up at all 60 corners when the tile issues as often as the analog part allows; standard cells at 0.70."""
    if view == "n01_ascpa":
        return None
    best = None
    for P in (0, 1):
        Mx = max(math.ceil(D.dig(P, c)[0] / (max(R[c]["t_ch"] if view == "n04_hybrid_msb" else R[c]["t_hop"], R[c]["t_ch"] / n_il if view != "n04_hybrid_msb" else 0)) - 1e-9) for c in D.CORNERS)
        Mx = max(Mx, 1)
        raw = Mx * (4 * D.dig(P, D.TT0)[1] - 3 * 64 * LIBA["dfxtp_1"])
        if best is None or raw < best["raw"]:
            best = dict(P=P, M=Mx, raw=raw)
    return best

def items(view, n_il, t_bit, M, dg=None):
    d = D.VIEWS[view]
    D_, NR = G.DES[d], G.NR
    nb = D_["nbit"]
    ncell = NR * 4
    ref = view == "n08_casp"
    cs = G.C_SUB * D_["cdac"]
    it = {}
    it["1 weight storage (4 dlxtp per weight, in the cell)"] = ("I", 0.0)
    it["2 cells: MIM (bottom plates 1.2 um apart) or logic at 0.70, the larger"] = ("I", ANALOG * (ncell * G.cell_area(d, LIBA) + (NR * 2 * G.arm_area((1,)) if ref else 0)))
    it["3 row: input registers 4 flops + drivers (8 inv per bit), liberty"] = ("E", NR * (4 * SC["dfxtp_1"] + 4 * 8 * SC["inv_1"]) / DENS)
    it["4a ADC: logic (flops, trim latches) at 0.70 vs CDAC MIM footprint, the larger"] = ("I", ANALOG * (4 * n_il + (n_il if ref else 0)) * adc(d))
    it["4b ADC clocks, channel registers and 8 output flops per channel"] = ("E", (4 * n_il) * 8 * 2 * SC["dfxtp_1"] / DENS)
    it["4c reset and sample switches"] = ("I", ANALOG * (8 + ref) * (D_["w_rst"] + 1.5 * n_il * D_["w_sw"]) * G.CPP)
    va, cd = vref_um2(cs, n_il, t_bit, 0.5)
    it[f"4d CDAC reference: MOS decap {cd * 1e12:.0f} pF and buffer (droop model)"] = ("E", va * 1.0)
    if d == "n01":
        nb_ = 256 // NR
        cc = CC[f"NB{nb_}_SH0"]
        it[f"6 pass recombination and the {nb_}-block adder column (yosys, {M} copies, share of this tile)"] = ("E", 4 * M * cc["area_um2"] / DENS / nb_)
    else:
        cc = CC["NB16_SH0"]
        it["6 pass recombination and block adders (per column share; digital MSB tree separate)"] = ("E", 4 * M * cc["area_um2"] / DENS / 16)
    if dg:
        it[f"4e digital MSB tree, P{dg['P']}, {dg['M']} copies, at 0.70 (liberty)"] = ("I", dg["raw"] / DENS)
    sub = sum(v for _, v in it.values())
    it["7a clock tree, tile timing generation (3 % of the above)"] = ("E", 0.03 * sub)
    it["7b calibration / trim sequencer, shared by 1024 tiles (0.5 % of the above)"] = ("E", 0.005 * sub)
    it["8 routing inside blocks: density 0.70 for std cells, analog overhead 15 % (already in each item)"] = ("I", 0.0)
    return it

def adc(d):
    D_ = G.DES[d]
    nb = D_["nbit"]
    K = G.CMP
    sw_w = K["tail"] + 2 * (K["inp"] + K["nlat"] + K["plat"] + K["rst_x"] + K["rst_o"])
    act = nb * (2 * SC["dfxtp_1"] + 2 * SC["nand2_1"] + 2 * SC["inv_1"]) + 6 * SC["dlxtp_1"]
    act = act / DENS + (sw_w + nb * 3 * D_["w_dac"] / 2) * G.CPP
    n = D_["cdac"]
    # CDAC: one bottom sheet per bit group (7 groups: 1..64 units), groups 1.2 um apart plus the plate surround, two sides
    side = 2 * (n * (G.side_for(G.C_SUB) + G.MIM_S) ** 2 + 8 * (G.BOT_SPACE + 2 * G.MIM_SUR) * math.sqrt(n) * (G.side_for(G.C_SUB) + G.MIM_S))
    return max(act, side)

def tile_area(view, n_il, t_bit, M, dg=None):
    it = items(view, n_il, t_bit, M, dg)
    return sum(v for _, v in it.values()), it

def points():
    """All designs of the allowed variants at one NR; returns list of dict."""
    out = []
    for view in D.VIEWS:
        if view != "n01_ascpa" and G.NR != 16:
            continue
        R = D.design(view)["R"]
        d = D.VIEWS[view]
        n_col_tiles = 256 // G.NR
        CCk = f"NB{n_col_tiles}_SH0" if d == "n01" else "NB16_SH0"
        n_il_max = 1 if view == "n04_hybrid_msb" else 8
        for n_il in range(1, n_il_max + 1):
            dg = dig_of(view, n_il, R)
            for M in range(1, 13):
                t = {}
                for c in D.CORNERS:
                    r = R[c]
                    tb = r["t_bit"] if True else 0
                    base = D.issue(view, r, n_il) if view != "n01_ascpa" else max(r["t_hop"], r["t_ch"] / n_il)
                    t[c] = max(base, cc_stage(CCk, c) / M)
                tt = t[("tt", 27, 1.8)]
                A, it = tile_area(view, n_il, R[("tt", 27, 1.8)]["t_bit"], M, dg)
                # n08/n04 digital M copies already in items
                ninst = 1024 * 16 // G.NR
                mm2 = A * ninst / 1e6                                                             # ninst tiles of NR rows x 4 columns cover the 256 x 256 MVM
                out.append(dict(view=view, nr=G.NR, n_il=n_il, M=M, area_um2=A, mm2=mm2, dig=dg, size=D.sizes.K, t_iss={"%s/%d/%g" % c: x for c, x in t.items()},
                                tops={"%s/%d/%g" % c: 131.072 / (4 * x * 1e9) for c, x in t.items()}, tops_mm2={"%s/%d/%g" % c: 131.072 / (4 * x * 1e9) / mm2 for c, x in t.items()},
                                items={k: (s, round(v, 1)) for k, (s, v) in it.items()}))
    return out

if __name__ == "__main__":
    import sys
    pts = points()
    json.dump(pts, open(D.HERE / f"results/area2{G.SFX}_lsb{D.N01_LSB:g}.json", "w"))
    tt = "tt/27/1.8"
    for view in D.VIEWS:
        P = [p for p in pts if p["view"] == view]
        if not P:
            continue
        b = max(P, key=lambda p: p["tops_mm2"][tt])
        print(view, "NR", G.NR, "best at tt n_il %d M %d: A/tile %.0f um2, %.1f mm2, TOPS %.1f, TOPS/mm2 %.3f" % (b["n_il"], b["M"], b["area_um2"], b["mm2"], b["tops"][tt], b["tops_mm2"][tt]))
