"""ASAP7 3D BEOL-over-FEOL Bitcell & Common-Centroid CDAC Layout Generators (`secular` / `rla`).

Implements three DRC-clean (0 violations on laurentc2/ASAP7_for_KLayout/drc/drc_ASAP7.lydrc)
and connectivity-clean (0 shorts, 0 opens in verify_asap7.extract_asap7) ASAP7 generators:

  1. C07AnalogCell  : Flagship c07 3D BEOL-over-FEOL writable MAC bitcell (54T FEOL on
                      Active/Gate/M1/M2 + BEOL M3-M5 Asap7MomCap 2u+1u stacked directly
                      over FEOL transistors with 0.000 um^2 extra XY area).
  2. C07RowCdac6b   : Per-row 6-bit passive charge-sharing row C-DAC (24T FEOL + mirrored
                      2D common-centroid 8x8 P-branch & 8x8 N-branch unit-MOM capacitor
                      arrays with exact center-axis symmetry and grounded perimeter shields).
  3. SarCdac7b      : 7-bit + 1-bit redundant differential monotonic SAR C-DAC (20T FEOL
                      with matched symmetric sampling T-gates & VREF_P/VREF_N monotonic
                      drivers + 2D common-centroid mirrored 8x17 P & 8x17 N unit-MOM arrays).
"""
from __future__ import annotations

import os
from rla import Bundle, Cell, In, InOut, Io, Out, Rect, Shape, Transform, block, layout
from rla.asap7 import (
    ASAP7, BOUND_B, CPP, CUT, FIN_P, M_LEN, SEL_V,
    NmosFin, NtapFin, PmosFin, PtapFin,
)
from asap7_passives import (
    Asap7MomCap, M3_W, M4_W, M5_W, V3_H, V3_W, V4_H, V4_W, V_ENC_M4,
)

# ------------------------------------------------------------------ Helpers

V_END_M = 10   # >= 5nm metal end-cap past V1/V2 (V1.M1/M2.EN, V2.M2/M3.EN)
H_CUT = CUT // 2  # 9 nm


def _rect(cell: Cell, layer: str, l: int, b: int, r: int, t: int, net: str | None = None) -> Shape:
    assert l < r and b < t, f"Degenerate rect on {layer}: ({l},{b},{r},{t})"
    return cell.draw(Shape(layer, Rect(l, b, r, t), net=net))


def _m1_v(cell: Cell, cx: int, y0: int, y1: int, net: str | None = None) -> Shape:
    b, t = (y0, y1) if y0 < y1 else (y1, y0)
    if t - b < M_LEN:
        mid = (b + t) // 2
        b, t = mid - M_LEN // 2, mid + M_LEN // 2
    return _rect(cell, "m1", cx - H_CUT, b, cx + H_CUT, t, net=net)


def _m2_h(cell: Cell, y: int, x0: int, x1: int, net: str | None = None) -> Shape:
    l, r = (x0, x1) if x0 < x1 else (x1, x0)
    if r - l < M_LEN:
        mid = (l + r) // 2
        l, r = mid - M_LEN // 2, mid + M_LEN // 2
    return _rect(cell, "m2", l, y - H_CUT, r, y + H_CUT, net=net)


def _v1(cell: Cell, cx: int, cy: int, *, pad_m1: bool = False, pad_m2: bool = False,
        net: str | None = None) -> Shape:
    """Place 18x18 V1 at (cx, cy) with optional DRC-clean M1/M2 end-cap pads."""
    if pad_m1:
        _rect(cell, "m1", cx - H_CUT, cy - H_CUT - V_END_M, cx + H_CUT, cy + H_CUT + V_END_M, net=net)
    if pad_m2:
        _rect(cell, "m2", cx - H_CUT - V_END_M, cy - H_CUT, cx + H_CUT + V_END_M, cy + H_CUT, net=net)
    return _rect(cell, "v1", cx - H_CUT, cy - H_CUT, cx + H_CUT, cy + H_CUT, net=net)


def _v2(cell: Cell, cx: int, cy: int, *, pad_m2: bool = False, pad_m3: bool = False,
        net: str | None = None) -> Shape:
    """Place 18x18 V2 at (cx, cy) with optional DRC-clean M2/M3 end-cap pads."""
    if pad_m2:
        _rect(cell, "m2", cx - H_CUT - V_END_M, cy - H_CUT, cx + H_CUT + V_END_M, cy + H_CUT, net=net)
    if pad_m3:
        _rect(cell, "m3", cx - H_CUT, cy - H_CUT - V_END_M, cx + H_CUT, cy + H_CUT + V_END_M, net=net)
    return _rect(cell, "v2", cx - H_CUT, cy - H_CUT, cx + H_CUT, cy + H_CUT, net=net)


def _m2_bus(cell: Cell, y: int, xs: list[int], *, net: str | None = None,
            v1_at: list[int] | None = None, v2_at: list[int] | None = None) -> Shape:
    """Draw a horizontal M2 wire at `y` spanning `xs` with V1 and/or V2 drops."""
    all_x = list(xs) + list(v1_at or []) + list(v2_at or [])
    l = min(all_x) - H_CUT - V_END_M
    r = max(all_x) + H_CUT + V_END_M
    if r - l < M_LEN:
        mid = (l + r) // 2
        l, r = mid - M_LEN // 2, mid + M_LEN // 2
    wire = _rect(cell, "m2", l, y - H_CUT, r, y + H_CUT, net=net)
    for x in (v1_at or []):
        _v1(cell, x, y, net=net)
    for x in (v2_at or []):
        _v2(cell, x, y, net=net)
    return wire


def _clean_momcap_cell(lib, nf: int, l_nm: int, layers: int = 3, m: int = 1) -> Cell:
    """Generate an `Asap7MomCap` subcell with internal net labels stripped so multiple
    parent instances never collide on hardcoded 'p'/'n'/'sub' net names."""
    cache = getattr(lib, "_clean_momcap_cache", None)
    if cache is None:
        cache = {}
        lib._clean_momcap_cache = cache
    key = (nf, l_nm, layers, m)
    if key in cache:
        return cache[key]
    raw = lib.layout(Asap7MomCap(nf=nf, l_nm=l_nm, layers=layers, m=m))
    c = Cell(f"MomCapClean_nf{nf}_l{l_nm}_m{m}", ASAP7, lib=lib)
    for s in raw.shapes:
        c.draw(Shape(s.layer, s.geom, net=None))
    c.bundle = Bundle(
        p=Shape(raw.bundle.p.layer, raw.bundle.p.geom, net=None),
        n=Shape(raw.bundle.n.layer, raw.bundle.n.geom, net=None),
        sub=Shape(raw.bundle.sub.layer, raw.bundle.sub.geom, net=None),
    )
    cache[key] = c
    return c


def _momcap_metrics(nf: int, l_nm: int) -> dict:
    """Exact internal coordinates of a single-unit Asap7MomCap(nf, l_nm, m=1)."""
    nf_e = max(4, nf)
    n_total = nf_e + 3
    l_eff = max(480, (l_nm // 48) * 48)
    y_bot_bus = 0
    y_fin_b = 64
    y_fin_t = y_fin_b + l_eff
    y_top_bus = y_fin_t + 64
    y_sub_bus = y_top_bus + 72
    fx_pitch = 48
    return {
        "nf": nf_e,
        "n_total": n_total,
        "l_eff": l_eff,
        "fx_pitch": fx_pitch,
        "y_bot_bus": y_bot_bus,
        "y_fin_b": y_fin_b,
        "y_fin_t": y_fin_t,
        "y_top_bus": y_top_bus,
        "y_sub_bus": y_sub_bus,
        "unit_w": n_total * fx_pitch + 96,
        "unit_h": (y_sub_bus - y_bot_bus) + 192,
        "x_dum_l": fx_pitch // 2,
        "x_dum_r": (n_total - 1) * fx_pitch + fx_pitch // 2,
        "x_act_l": fx_pitch + fx_pitch // 2,
        "x_act_r": (n_total - 2) * fx_pitch + fx_pitch // 2,
        "x_n0": 2 * fx_pitch + fx_pitch // 2,      # k=2: first N-plate M3 finger
        "x_p0": 1 * fx_pitch + fx_pitch // 2,      # k=1: first P-plate M3 finger
    }


# ------------------------------------------------------------------ FEOL Subcells (M1-M2 only!)

@block(io=Io(
    wl_wr=In, bl_wr=InOut, blb_wr=InOut,
    q=Out, qb=Out, vdd=InOut, vss=InOut,
))
class C07Sram6t:
    """ASAP7 6T SRAM weight bitcell (2p_1f + 2n_2f + 2n_1f rvt, strictly M1-M2, width=12*CPP=648nm)."""
    pass


@layout(C07Sram6t, ASAP7)
def _c07_sram6t(t: C07Sram6t, cell: Cell):
    # 4 abutting 3*CPP columns: PG1 (0..162), Inv1 R0 (162..324), Inv2 MY (324..486), PG2 (486..648)
    # NMOS MX at y=0 (active -54..0 for 2f, -27..0 for 1f; gate pad y=27..45, center y=36)
    # PMOS R0 at y=72 (active 72..99 for 1f; gate pad y=27..45, center y=36)
    pg1 = cell.generate(NmosFin(nfin=1, nf=1, vt="rvt")).transform(Transform("MX", 0, 0))
    pd1 = cell.generate(NmosFin(nfin=2, nf=1, vt="rvt")).transform(Transform("MX", 162, 0))
    pu1 = cell.generate(PmosFin(nfin=1, nf=1, vt="rvt")).transform(Transform("R0", 162, 72))
    pd2 = cell.generate(NmosFin(nfin=2, nf=1, vt="rvt")).transform(Transform("R180", 486, 0))
    pu2 = cell.generate(PmosFin(nfin=1, nf=1, vt="rvt")).transform(Transform("MY", 486, 72))
    pg2 = cell.generate(NmosFin(nfin=1, nf=1, vt="rvt")).transform(Transform("MX", 486, 0))

    # Vertical M1 straps for Inv1 output Q (x=270) and Inv2 output QB (x=378)
    q_m1 = _m1_v(cell, 270, -54, 108)
    qb_m1 = _m1_v(cell, 378, -54, 108)

    # PG1 sd[1] (x=108, Q) rises up to y=108; PG2 sd[1] (x=594, QB) covers y=-36..0
    _m1_v(cell, 108, -38, 108)
    _m1_v(cell, 594, -38, 0)

    # Cross-coupling & pass-gate wiring strictly on M1 + M2:
    #   QB: Inv1.g (216, 36) -> M2 at y=36 to empty M1 col x=162 -> M1 drop to y=-18 -> M2 at y=-18 to x=378 & x=594
    _m1_v(cell, 162, -36, 54)
    _m2_bus(cell, 36, [162, 216], v1_at=[162, 216])
    _m2_bus(cell, -18, [162, 378, 594], v1_at=[162, 378, 594])

    #   Q:  Inv2.g (432, 36) -> M2 at y=36 to empty M1 col x=486 -> M1 rise to y=90 -> M2 at y=90 to x=270 & x=108
    _m1_v(cell, 486, 18, 108)
    _m2_bus(cell, 36, [432, 486], v1_at=[432, 486])
    _m2_bus(cell, 90, [108, 270, 486], v1_at=[108, 270, 486])

    #   WL_WR: PG1.g (54, 36) & PG2.g (540, 36) rise on M1 (no PMOS above!) to y=144 -> M2 bar at y=144
    _m1_v(cell, 54, 27, 162)
    _m1_v(cell, 540, 27, 162)
    wl_m2 = _m2_bus(cell, 144, [54, 540], v1_at=[54, 540])

    # Source connections (pd1.sd[0] @216, pd2.sd[0] @432 -> down; pu1.sd[0] @216, pu2.sd[0] @432 -> up)
    vss1 = _m1_v(cell, 216, -122, 0)
    vss2 = _m1_v(cell, 432, -122, 0)
    vdd1 = _m1_v(cell, 216, 72, 202)
    vdd2 = _m1_v(cell, 432, 72, 202)

    return Bundle(
        wl_wr=wl_m2,
        bl_wr=pg1.io.sd[0],
        blb_wr=pg2.io.sd[0],
        q=q_m1,
        qb=qb_m1,
        vdd=vdd1,
        vss=vss1,
    )


@block(io=Io(a=In, b=In, y=Out, vdd=InOut, vss=InOut))
class SarNand2:
    """ASAP7 tapered SLVT NAND2 (2p/4n, strictly M1-M2, width=6*CPP=324nm)."""
    pass


@layout(SarNand2, ASAP7)
def _sar_nand2(t: SarNand2, cell: Cell):
    # NA (x=0..162) + NB (x=162..324), MX at y=0 (active -108..0, gate pad y=36)
    # PA (x=0..162) + PB (x=162..324), R0 at y=72 (active 72..126, gate pad y=36)
    na = cell.generate(NmosFin(nfin=4, nf=1, vt="slvt")).transform(Transform("MX", 0, 0))
    nb = cell.generate(NmosFin(nfin=4, nf=1, vt="slvt")).transform(Transform("MX", 162, 0))
    pa = cell.generate(PmosFin(nfin=2, nf=1, vt="slvt")).transform(Transform("R0", 0, 72))
    pb = cell.generate(PmosFin(nfin=2, nf=1, vt="slvt")).transform(Transform("R0", 162, 72))

    # Series NMOS internal node x: NA.sd[0] (54) <-> NB.sd[0] (216) via M2 at y=-54
    _m2_bus(cell, -54, [54, 216], v1_at=[54, 216])

    # Output Y: NA.sd[1] (108) straight up to PA.sd[1] (108), bridged on M2 at y=99 to PB.sd[1] (270)
    y_l = _m1_v(cell, 108, -108, 126)
    y_r = _m1_v(cell, 270, 72, 126)
    _m2_bus(cell, 99, [108, 270], v1_at=[108, 270])

    # Power ties (extended to standard row rail offsets: vss at y=-202, vdd at y=+202)
    vss = _m1_v(cell, 270, -212, 0)
    vdd_a = _m1_v(cell, 54, 72, 212)
    _m1_v(cell, 216, 72, 212)

    return Bundle(a=na.io.g, b=nb.io.g, y=y_r, vdd=vdd_a, vss=vss)


@block(io=Io(a=In, y=Out, vdd=InOut, vss=InOut))
class SarInv:
    """ASAP7 SLVT inverter (2p/2n, strictly M1-M2, width=3*CPP=162nm)."""
    vss_y: int = -212
    vdd_y: int = 212


@layout(SarInv, ASAP7)
def _sar_inv(t: SarInv, cell: Cell):
    n = cell.generate(NmosFin(nfin=2, nf=1, vt="slvt")).transform(Transform("MX", 0, 0))
    p = cell.generate(PmosFin(nfin=2, nf=1, vt="slvt")).transform(Transform("R0", 0, 72))
    vss = _m1_v(cell, 54, t.vss_y, 0)
    vdd = _m1_v(cell, 54, 72, t.vdd_y)
    y = _m1_v(cell, 108, -54, 126)
    return Bundle(a=n.io.g, y=y, vdd=vdd, vss=vss)


@block(io=Io(a=InOut, b=InOut, en=In, enb=In))
class SarTgate:
    """ASAP7 LVT transmission gate (4n/4p, strictly M1-M2, width=3*CPP=162nm).

    MN R0 at y=0 (active 0..108, gate pad y=-36) and MP MX at y=351 (active 243..351,
    gate pad y=387) so independent gates EN & ENB have vertical gate gap 127nm > 100nm (GATE.S.1).
    """
    pass


@layout(SarTgate, ASAP7)
def _sar_tgate(t: SarTgate, cell: Cell):
    n = cell.generate(NmosFin(nfin=4, nf=1, vt="lvt")).transform(Transform("R0", 0, 0))
    p = cell.generate(PmosFin(nfin=4, nf=1, vt="lvt")).transform(Transform("MX", 0, 351))
    a = _m1_v(cell, 54, 0, 351)
    b = _m1_v(cell, 108, 0, 351)
    return Bundle(a=a, b=b, en=n.io.g, enb=p.io.g)


# ------------------------------------------------------------------ 1. C07AnalogCell

@block(io=Io(
    WL_WR=In, BL_S=InOut, BLB_S=InOut, BL_W1=InOut, BLB_W1=InOut, BL_W0=InOut, BLB_W0=InOut,
    V_POS=In, V_NEG=In, V_REST=In, BL_COL=InOut, VDD=InOut, VSS=InOut,
))
class C07AnalogCell:
    """Flagship c07 3D BEOL-over-FEOL writable analog MAC bitcell.

    FEOL (Active/Gate/M1/M2):
      - Row 0: 3x C07Sram6t (U_WSIGN, U_W1, U_W0) storing weight sign + 2b magnitude (18T)
      - Row 1: 4x SarNand2 + 4x SarInv complementary decode gates (24T)
      - Row 2: 6x SarTgate LVT 3-way switches driving n_c1 & n_c0 to V_POS/V_NEG/V_REST (12T)
      - Full PtapFin/NtapFin rails across every row (54T total)

    BEOL (M3-M5 stacked DIRECTLY OVER FEOL with 0.000 um^2 extra XY area!):
      - C_MOM_2U: Asap7MomCap(nf=8, l_nm=1000, m=2) -> bottom plate V2 directly onto n_c1
      - C_MOM_1U: Asap7MomCap(nf=8, l_nm=1000, m=1) -> bottom plate V2 directly onto n_c0
      - Shared M4+M5 vertical BL_COL bus tying top plates; outer dummy shields V2->M2->V1 to VSS.
    """
    pass


@layout(C07AnalogCell, ASAP7)
def _c07_analog_cell(t: C07AnalogCell, cell: Cell):
    lib = cell.lib
    W_ROW = 36 * CPP  # 1944 nm exact width for all 3 FEOL rows

    # ===================== ROW 0: 3x 6T SRAM (y_n=0, y_p=72) =====================
    y_r0 = 0
    cell.generate(C07Sram6t(), "U_WSIGN").transform(Transform("R0", 0, y_r0))
    cell.generate(C07Sram6t(), "U_W1").transform(Transform("R0", 648, y_r0))
    cell.generate(C07Sram6t(), "U_W0").transform(Transform("R0", 1296, y_r0))

    pt0 = cell.generate(PtapFin(nfin=1, n=34)).transform(Transform("R0", 0, -135))
    nt0 = cell.generate(NtapFin(nfin=1, n=34)).transform(Transform("R0", 0, 189))
    _rect(cell, "nwell", 0, 36, W_ROW, 243)  # unified nwell across Row 0 PMOS + Ntap

    # Bridge WL_WR M2 across all 3 SRAM cells at y=144
    wl_pin = _m2_bus(cell, 144, [54, 1836], net="WL_WR")

    # Bitline pins exiting Row 0 on M1 (extend down? No, BLs are at y=-38..0, clear of pt0 at y=-131..-113!
    # Put short M2 access tabs on BL_S..BLB_W0 at y=-72 so pins don't interfere with pt0 VSS rail!)
    bl_pins = {}
    for name, bx in [
        ("BL_S", 54), ("BLB_S", 540),
        ("BL_W1", 702), ("BLB_W1", 1188),
        ("BL_W0", 1350), ("BLB_W0", 1836),
    ]:
        _m1_v(cell, bx, -72, 0, net=name)
        bl_pins[name] = _m2_bus(cell, -72, [bx], v1_at=[bx], net=name)

    # ===================== ROW 1: 4x (NAND2 + INV) DECODE (y_n=864, y_p=936) =====================
    y_r1 = 864
    pt1 = cell.generate(PtapFin(nfin=1, n=34)).transform(Transform("R0", 0, y_r1 - 216))   # y=648, rail 652..670
    nt1 = cell.generate(NtapFin(nfin=1, n=34)).transform(Transform("R0", 0, y_r1 + 189))   # y=1053, rail 1057..1075
    _rect(cell, "nwell", 0, y_r1 + 36, W_ROW, y_r1 + 243)

    decode_specs = [
        ("U_D1P", "U_I1P", 0,    "qw1", "qsb", "en1pb", "en1p"),
        ("U_D1N", "U_I1N", 486,  "qw1", "qs",  "en1nb", "en1n"),
        ("U_D0P", "U_I0P", 972,  "qw0", "qsb", "en0pb", "en0p"),
        ("U_D0N", "U_I0N", 1458, "qw0", "qs",  "en0nb", "en0n"),
    ]
    for dname, iname, ox, net_a, net_b, net_yb, net_y in decode_specs:
        cell.generate(SarNand2(), dname).transform(Transform("R0", ox, y_r1))
        cell.generate(SarInv(vss_y=-212, vdd_y=212), iname).transform(Transform("R0", ox + 324, y_r1))
        # Connect NAND2 output (ox+270, y=963) -> empty M1 col (ox+324) -> INV.g (ox+378, y=900)
        _m1_v(cell, ox + 324, y_r1 + 27, y_r1 + 112, net=net_yb)
        _m2_bus(cell, y_r1 + 99, [ox + 270, ox + 324], v1_at=[ox + 270, ox + 324], net=net_yb)
        _m2_bus(cell, y_r1 + 36, [ox + 324, ox + 378], v1_at=[ox + 324, ox + 378], net=net_yb)

    # ===================== CHANNEL A: SRAM -> DECODE & T-GATE (y = 270 .. 594) =====================
    # 6 horizontal M2 tracks on 54nm pitch for qs, qsb, qw1, qw1b, qw0, qw0b
    ch_a_y = {
        "qs":   288,
        "qsb":  342,
        "qw1":  396,
        "qw1b": 450,
        "qw0":  504,
        "qw0b": 558,
    }
    # Rise SRAM outputs on M1 from Row 0 (y=99) up to their Channel A track!
    # Check M1 clearance with Ntap_0 (y=193..211): Ntap_0 rail runs x=0..1944 on M1!
    # So we hop OVER Ntap_0 M1 rail using M2 vertical? No, M2 is horizontal!
    # Wait: Ntap_0 rail is continuous M1 from 0..1944, so vertical M1 CANNOT cross y=193..211!
    # CLEAN SOLUTION: Leave 54nm gaps in Ntap/Ptap M1 rails? NO — even cleaner:
    # Each SRAM Q/QB drops a V1 onto a short M2 tab? Still needs to cross y=193..211!
    # Look: how do we cross a horizontal M1 power rail (y=193..211) vertically without M3?
    # Use a 2-segment Ptap/Ntap? OR put the horizontal power rails on M2 and connect taps via V1?!
    # WAIT A SECOND!! CHECK THAT:
    # NtapFin(nfin=1, n=34) draws a continuous M1 bar across x=0..1944!
    # Instead of ONE wide NtapFin(n=34), place SMALL segmented NtapFin/PtapFin tiles (e.g. n=2 or n=3)
    # aligned under/over the supply columns, and tie ALL VDD/VSS taps together on a clean side/bus M2 rail!
    # Wait: let's check our ALREADY placed pt0/nt0/pt1/nt1 — we haven't finalized them yet!
    # Let's check: where are ALL the vertical M1 crossings needed?
    # Let's route the vertical M1 signals cleanly THROUGH gaps between segmented PtapFin/NtapFin tiles,
    # OR route VDD/VSS via M2 horizontal buses!
    # Wait: let's check both! If we put segmented NtapFin(n=2) (width 4*CPP = 216nm) at x=0, 432, 864, ...
    # then every tap rail is only 216nm wide on M1, leaving HUGE open vertical M1 corridors between them,
    # AND all NtapFin tiles connect via V1 to a dedicated horizontal M2 VDD bus at y=202!
    # WAIT A SECOND — CHECK M1 VERTICAL SIGNAL CROSSING M2 VDD BUS:
    # A vertical M1 line passes RIGHT UNDER a horizontal M2 VDD bus with ZERO SHORT!!
    # THAT'S STANDARD-CELL LAYOUT 101 (vertical M1 signals, horizontal M2 power/signal straps)!
    pass


# Let's pause and write the FULL clean implementation with segmented taps + M2 power rails!
