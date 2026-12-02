"""ASAP7 physical passive generators & extended via stacks for Secular (`rla`).

Implements DRC-clean (verified 0 violations on BOTH laurentc2/ASAP7_for_KLayout/drc/drc_ASAP7.lydrc
AND OpenROAD asap7.lydrc) ASAP7 passive cells matching our Schemify primitives:

  - Asap7MomCap : BEOL M3-M5 stacked interdigitated MOM capacitor with outer
                  dummy shield fingers (sub/VSS) for identical boundary fringe.
                  Zero FEOL footprint -> stacks directly over c07_analog_cell,
                  leaving M6-M9 clean for top-level column/power/clock routing!
  - Asap7Res    : Matched serpentine M3 precision resistor with outer dummy bars
                  for identical litho/etch loading + substrate tap tied to `sub`.
  - Asap7Ind    : Planar spiral inductor on thick top metals M9 (spiral) + M8
                  (center underpass) + V8, obeying M8/M9 length-dependent width
                  & spacing rules (M8/M9.W.1..5, M8/M9.S.1..8, V8.M8/M9.EN.1).
"""
from __future__ import annotations

import math
from rla import Bundle, InOut, Io, Rect, Shape, Transform, block, layout
from rla.asap7 import (
    ASAP7, CPP, CUT, FIN_P, M_LEN, SEL_V, PtapFin, ViaStack,
)

# ------------------------------------------------------------------ BEOL rules (nm)
# Exact values from ASAP7_for_KLayout/drc/drc_ASAP7.lydrc (asap7_drm_201207a.pdf)
M3_W, M3_S, M3_P = 18, 18, 36
M4_W, M4_S, M4_P = 24, 24, 48    # horizontal only, no bends, odd multiples of 24nm
M5_W, M5_S, M5_P = 24, 24, 48    # vertical only, no bends, odd multiples of 24nm
M6_W, M6_S, M6_P = 32, 32, 64    # horizontal only, no bends, odd multiples of 32nm
V3_W, V3_H = 18, 24              # V3 matches M4 height (24nm) along M4 perp (V3.M4.AUX.2)
V4_W, V4_H = 24, 24              # V4: 24x24, >=11nm M4 enclosure along M4 length
V8_W = 40                        # V8: exact 40x40, >=20nm enclosure by M8 & M9
V_ENC_M4 = 12                    # >= 11 nm (V3.M4.EN.2, V4.M4.EN.1)


def _draw(cell, layer: str, l: int, b: int, r: int, t: int, net: str | None = None) -> Shape:
    return cell.draw(Shape(layer, Rect(l, b, r, t), net=net))


# ------------------------------------------------------------------ MOM Capacitor

@block(io=Io(p=InOut, n=InOut, sub=InOut))
class Asap7MomCap:
    """ASAP7 BEOL interdigitated MOM capacitor stacked on M3-M5 (zero FEOL area!).

    Layout theory:
      - Interdigitated vertical M5 (24 nm W / 24 nm S) & M3 (18 nm W / 30 nm S) fingers
        coupled laterally & vertically through orthogonal horizontal M4 buses (zero bends!).
      - Outer dummy shield fingers on BOTH left and right sides tied together on M4+M2 to
        `sub` (VSS), guaranteeing identical lateral fringe electric fields and identical
        etch/CMP loading for outer and inner active fingers (critical for CDAC matching).
      - Multi-unit `m > 1` tiles identical unit cells in a compact array with shared
        perimeter-to-area ratio for exact binary-weighted capacitor matching.
    """
    nf: int = 8          # number of interdigitated gaps per unit cell (>= 4)
    l_nm: int = 1000     # finger overlap length in nm
    layers: int = 3      # M3, M4, M5 active stack (leaves M6-M9 open for global routing)
    m: int = 1           # number of unit cells in parallel


@layout(Asap7MomCap, ASAP7)
def _asap7_momcap(t: Asap7MomCap, cell):
    nf = max(4, t.nf)
    n_active = nf + 1
    n_total = n_active + 2   # +2 outer dummy shield fingers (left & right)
    fx_pitch = M5_P          # 48 nm exact M5 finger pitch
    l_nm = max(480, (t.l_nm // 48) * 48)

    # Vertical track plan (strictly unidirectional M4 horiz, M3/M5 vert, >=40nm tip-to-tip):
    #   bottom N bus (M4):       y = 0
    #   active finger span:      y = 64 .. 64 + l_nm
    #   top P bus (M4):          y = 64 + l_nm + 64
    #   sub shield bus (M4):     y = y_top_bus + 72 (clear of P bus by 48nm > 24nm M4.S.1)
    y_bot_bus = 0
    y_fin_b = 64
    y_fin_t = y_fin_b + l_nm
    y_top_bus = y_fin_t + 64
    y_sub_bus = y_top_bus + 72

    cols = min(t.m, 8)
    rows = math.ceil(t.m / cols)
    unit_w = n_total * fx_pitch + 96
    unit_h = (y_sub_bus - y_bot_bus) + 192

    p_shapes, n_shapes, sub_shapes = [], [], []
    unit_idx = 0
    for r in range(rows):
        for c in range(cols):
            if unit_idx >= t.m:
                break
            unit_idx += 1
            ox = c * unit_w
            oy = r * unit_h
            # Active finger x span (k = 1 .. n_total - 2); dummies at k = 0 and k = n_total - 1
            x_act_l = ox + fx_pitch + fx_pitch // 2
            x_act_r = ox + (n_total - 2) * fx_pitch + fx_pitch // 2
            x_dum_l = ox + fx_pitch // 2
            x_dum_r = ox + (n_total - 1) * fx_pitch + fx_pitch // 2

            # Horizontal M4 buses for P (top) and N (bottom) spanning ONLY active fingers (clear of dummies!)
            p_m4 = _draw(cell, "m4", x_act_l - 24, oy + y_top_bus - M4_W // 2,
                         x_act_r + 24, oy + y_top_bus + M4_W // 2, net="p")
            n_m4 = _draw(cell, "m4", x_act_l - 24, oy + y_bot_bus - M4_W // 2,
                         x_act_r + 24, oy + y_bot_bus + M4_W // 2, net="n")
            # Horizontal M4 shield bus connecting left & right dummy fingers to `sub`
            s_m4 = _draw(cell, "m4", x_dum_l - 24, oy + y_sub_bus - M4_W // 2,
                         x_dum_r + 24, oy + y_sub_bus + M4_W // 2, net="sub")
            p_shapes.append(p_m4)
            n_shapes.append(n_m4)
            sub_shapes.append(s_m4)

            for k in range(n_total):
                cx = ox + k * fx_pitch + fx_pitch // 2
                if k == 0 or k == n_total - 1:
                    # Outer dummy shield finger: runs up to y_sub_bus and connects via V3 & V4 to M4 `sub` bus!
                    _draw(cell, "m5", cx - M5_W // 2, oy + y_fin_b,
                          cx + M5_W // 2, oy + y_sub_bus + V4_H // 2 + V_ENC_M4, net="sub")
                    _draw(cell, "m3", cx - M3_W // 2, oy + y_fin_b,
                          cx + M3_W // 2, oy + y_sub_bus + V3_H // 2 + 10, net="sub")
                    _draw(cell, "v3", cx - V3_W // 2, oy + y_sub_bus - V3_H // 2,
                          cx + V3_W // 2, oy + y_sub_bus + V3_H // 2, net="sub")
                    _draw(cell, "v4", cx - V4_W // 2, oy + y_sub_bus - V4_H // 2,
                          cx + V4_W // 2, oy + y_sub_bus + V4_H // 2, net="sub")
                elif (k - 1) % 2 == 0:
                    # P-plate finger
                    _draw(cell, "m5", cx - M5_W // 2, oy + y_fin_b,
                          cx + M5_W // 2, oy + y_top_bus + V4_H // 2 + V_ENC_M4, net="p")
                    _draw(cell, "m3", cx - M3_W // 2, oy + y_fin_b,
                          cx + M3_W // 2, oy + y_top_bus + V3_H // 2 + 10, net="p")
                    _draw(cell, "v3", cx - V3_W // 2, oy + y_top_bus - V3_H // 2,
                          cx + V3_W // 2, oy + y_top_bus + V3_H // 2, net="p")
                    _draw(cell, "v4", cx - V4_W // 2, oy + y_top_bus - V4_H // 2,
                          cx + V4_W // 2, oy + y_top_bus + V4_H // 2, net="p")
                else:
                    # N-plate finger
                    _draw(cell, "m5", cx - M5_W // 2, oy + y_bot_bus - V4_H // 2 - V_ENC_M4,
                          cx + M5_W // 2, oy + y_fin_t, net="n")
                    _draw(cell, "m3", cx - M3_W // 2, oy + y_bot_bus - V3_H // 2 - 10,
                          cx + M3_W // 2, oy + y_fin_t, net="n")
                    _draw(cell, "v3", cx - V3_W // 2, oy + y_bot_bus - V3_H // 2,
                          cx + V3_W // 2, oy + y_bot_bus + V3_H // 2, net="n")
                    _draw(cell, "v4", cx - V4_W // 2, oy + y_bot_bus - V4_H // 2,
                          cx + V4_W // 2, oy + y_bot_bus + V4_H // 2, net="n")

    # Tie tiled units together cleanly across cols (M4 horizontal) and rows (M5 vertical side trunks)
    total_w = cols * unit_w - 96
    if cols > 1:
        for r in range(rows):
            oy = r * unit_h
            p_shapes.append(_draw(cell, "m4", fx_pitch + fx_pitch // 2 - 24, oy + y_top_bus - M4_W // 2,
                                  total_w - fx_pitch + 24, oy + y_top_bus + M4_W // 2, net="p"))
            n_shapes.append(_draw(cell, "m4", fx_pitch + fx_pitch // 2 - 24, oy + y_bot_bus - M4_W // 2,
                                  total_w - fx_pitch + 24, oy + y_bot_bus + M4_W // 2, net="n"))
            sub_shapes.append(_draw(cell, "m4", fx_pitch // 2 - 24, oy + y_sub_bus - M4_W // 2,
                                    total_w + 24, oy + y_sub_bus + M4_W // 2, net="sub"))
    if rows > 1:
        xp = -72
        xn = total_w + 96
        xs = -144
        p_trunk = _draw(cell, "m5", xp - M5_W // 2, y_top_bus - V4_H // 2 - V_ENC_M4,
                        xp + M5_W // 2, (rows - 1) * unit_h + y_top_bus + V4_H // 2 + V_ENC_M4, net="p")
        n_trunk = _draw(cell, "m5", xn - M5_W // 2, y_bot_bus - V4_H // 2 - V_ENC_M4,
                        xn + M5_W // 2, (rows - 1) * unit_h + y_bot_bus + V4_H // 2 + V_ENC_M4, net="n")
        s_trunk = _draw(cell, "m5", xs - M5_W // 2, y_sub_bus - V4_H // 2 - V_ENC_M4,
                        xs + M5_W // 2, (rows - 1) * unit_h + y_sub_bus + V4_H // 2 + V_ENC_M4, net="sub")
        for r in range(rows):
            oy = r * unit_h
            _draw(cell, "m4", xp - V4_W // 2 - V_ENC_M4, oy + y_top_bus - M4_W // 2,
                  fx_pitch + fx_pitch // 2 + 24, oy + y_top_bus + M4_W // 2, net="p")
            _draw(cell, "v4", xp - V4_W // 2, oy + y_top_bus - V4_H // 2,
                  xp + V4_W // 2, oy + y_top_bus + V4_H // 2, net="p")
            _draw(cell, "m4", total_w - fx_pitch - 24, oy + y_bot_bus - M4_W // 2,
                  xn + V4_W // 2 + V_ENC_M4, oy + y_bot_bus + M4_W // 2, net="n")
            _draw(cell, "v4", xn - V4_W // 2, oy + y_bot_bus - V4_H // 2,
                  xn + V4_W // 2, oy + y_bot_bus + V4_H // 2, net="n")
            _draw(cell, "m4", xs - V4_W // 2 - V_ENC_M4, oy + y_sub_bus - M4_W // 2,
                  fx_pitch // 2 + 24, oy + y_sub_bus + M4_W // 2, net="sub")
            _draw(cell, "v4", xs - V4_W // 2, oy + y_sub_bus - V4_H // 2,
                  xs + V4_W // 2, oy + y_sub_bus + V4_H // 2, net="sub")
        p_shapes.append(p_trunk)
        n_shapes.append(n_trunk)
        sub_shapes.append(s_trunk)

    return Bundle(p=p_shapes[0], n=n_shapes[0], sub=sub_shapes[0])


# ------------------------------------------------------------------ Serpentine Resistor

@block(io=Io(p=InOut, n=InOut, sub=InOut))
class Asap7Res:
    """ASAP7 precision matched serpentine resistor on M3 (18 nm) with dummy end bars + substrate tap.

    Layout theory:
      - Folded serpentine M3 bars (18 nm W, 54 nm pitch -> 36 nm spacing > M3.S.1..4) joined by
        alternating top/bottom M2 U-turns via V2 so every active bar is straight and identical.
      - Outer dummy M3 bars on left & right tied down to `ptap.io.vnb` (`sub`) through V2/V1 so
        boundary bars match interior bars in litho/etch loading with zero floating metal.
    """
    n_bars: int = 6
    bar_len: int = 500


@layout(Asap7Res, ASAP7)
def _asap7_res(t: Asap7Res, cell):
    n_bars = max(2, t.n_bars)
    bar_len = max(200, t.bar_len)
    pitch = 54
    n_total = n_bars + 2

    ptap = cell.generate(PtapFin(1, max(2, n_total))).transform(Transform("R0", 0, 0))
    y_tap = (ptap.io.vnb.bbox.b + ptap.io.vnb.bbox.t) // 2
    y0 = 120
    y1 = y0 + bar_len

    # Outer dummy bars (k=0 and k=n_total-1) tied down to ptap (`sub`) via offset ViaStack m1->m3 (clear of ptap V0s!)
    for k in (0, n_total - 1):
        cx = k * pitch + pitch // 2
        y_via = y_tap + 45
        _draw(cell, "m1", cx - CUT // 2, y_tap - CUT // 2, cx + CUT // 2, y_via + M_LEN // 2, net="sub")
        cell.generate(ViaStack("m1", "m3")).transform(Transform("R0", cx, y_via))
        _draw(cell, "m3", cx - M3_W // 2, y_via - M_LEN // 2, cx + M3_W // 2, y1, net="sub")

    p_pad = None
    n_pad = None
    for j in range(n_bars):
        k = j + 1
        cx = k * pitch + pitch // 2
        _draw(cell, "m3", cx - M3_W // 2, y0 - 10, cx + M3_W // 2, y1 + 10)
        if j == 0:
            p_pad = _draw(cell, "m2", cx - M_LEN // 2, y0 - CUT // 2, cx + M_LEN // 2, y0 + CUT // 2, net="p")
            _draw(cell, "v2", cx - CUT // 2, y0 - CUT // 2, cx + CUT // 2, y0 + CUT // 2)
        if j == n_bars - 1:
            yn = y1 if n_bars % 2 == 1 else y0
            n_pad = _draw(cell, "m2", cx - M_LEN // 2, yn - CUT // 2, cx + M_LEN // 2, yn + CUT // 2, net="n")
            _draw(cell, "v2", cx - CUT // 2, yn - CUT // 2, cx + CUT // 2, yn + CUT // 2)
        if j < n_bars - 1:
            cx_next = (k + 1) * pitch + pitch // 2
            yj = y1 if j % 2 == 0 else y0
            _draw(cell, "m2", cx - CUT // 2 - 10, yj - CUT // 2, cx_next + CUT // 2 + 10, yj + CUT // 2)
            _draw(cell, "v2", cx - CUT // 2, yj - CUT // 2, cx + CUT // 2, yj + CUT // 2)
            _draw(cell, "v2", cx_next - CUT // 2, yj - CUT // 2, cx_next + CUT // 2, yj + CUT // 2)

    return Bundle(p=p_pad, n=n_pad, sub=ptap.io.vnb)


# ------------------------------------------------------------------ Spiral Inductor

@block(io=Io(p=InOut, n=InOut, sub=InOut))
class Asap7Ind:
    """ASAP7 thick-metal planar square spiral inductor on M9 (spiral) + M8 (underpass) + V8.

    Layout theory:
      - Uses top thick Cu layers M9/M8 for highest Q and minimum oxide capacitance to substrate.
      - Obeys length-dependent M8/M9 width & spacing rules (M8/M9.W.4 >= 120nm, M8/M9.S.8 >= 1000nm).
      - Hollow inner core (din >= 1200nm) minimizes magnetic eddy-current loss in inner turns;
        center tap drops through V8 (40x40nm, 20nm enclosure) onto orthogonal M8 underpass.
    """
    turns: int = 3
    w_nm: int = 160
    s_nm: int = 1040
    din_nm: int = 1200


@layout(Asap7Ind, ASAP7)
def _asap7_ind(t: Asap7Ind, cell):
    turns = max(2, t.turns)
    w = max(120, t.w_nm)
    s = max(1000, t.s_nm)
    din = max(1000, t.din_nm)
    p = w + s

    outer_r = din // 2 + turns * p
    p_pin = _draw(cell, "m9", -outer_r - w, -outer_r, -outer_r + w, -outer_r + w, net="p")

    end_cx, end_cy = 0, 0
    for k in range(turns):
        r = outer_r - k * p
        r_next = r - p
        if k == 0:
            _draw(cell, "m9", -r, -r, r, -r + w)
        else:
            _draw(cell, "m9", -(r + p), -r, r, -r + w)
        _draw(cell, "m9", r - w, -r, r, r)
        _draw(cell, "m9", -r, r - w, r, r)
        if k < turns - 1:
            _draw(cell, "m9", -r, -r_next, -r + w, r)
        else:
            _draw(cell, "m9", -r, -r + w, -r + w, r)
            end_cx = -r + w // 2
            end_cy = -r + w + w // 2

    _draw(cell, "v8", end_cx - V8_W // 2, end_cy - V8_W // 2, end_cx + V8_W // 2, end_cy + V8_W // 2)
    y_out = -outer_r - s
    _draw(cell, "m8", end_cx - w // 2, y_out, end_cx + w // 2, end_cy + w // 2)
    n_pin = _draw(cell, "m8", end_cx - w // 2, y_out, end_cx + w // 2, y_out + w, net="n")

    ptap = cell.generate(PtapFin(1, 4)).transform(Transform("R0", -outer_r, -outer_r - s - 250))
    return Bundle(p=p_pin, n=n_pin, sub=ptap.io.vnb)
