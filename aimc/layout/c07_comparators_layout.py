"""Matched Analog Comparator ASAP7 Physical Layouts (`SarMiyaharaCmp` & `SarFiaCmp`).

Implements DRC-clean (0 violations on `laurentc2/ASAP7_for_KLayout/drc/drc_ASAP7.lydrc`),
LVS-clean (0 shorts, 0 opens, exact schematic fin counts & MOM capacitance) Secular (`rla`)
generators matching:
  - `aimc/schemify/components/sar_miyahara_cmp.shcomp` -> `SarMiyaharaCmp`
  - `aimc/schemify/components/sar_fia_cmp.shcomp`      -> `SarFiaCmp`

Analog Layout Theory Applied (Hastings, *Art of Analog Layout*):
  1. Common-centroid ABBA interdigitation (1st- & 2nd-order gradient cancellation) for all
     differential input pairs (`M_INP`/`M_INN`, `M_RSTN`/`M_RSTP` in Miyahara; `M_FN1`/`M_FN2`,
     `M_FP1`/`M_FP2`, `M_LINP`/`M_LINN`, `M_LRSTN`/`M_LRSTP` in FIA), split into matched
     multi-finger tiles (`nfin <= 10` per ASAP7 ACTIVE.W.2) matching exact schematic fin counts.
  2. Tied-off dummy end fingers (NMOS tied to VSS, PMOS tied to VDD) flanking both ends of
     every matched array for identical STI / LOD / etch stress.
  3. Exact vertical-axis mirror symmetry (`MX` left half, `R180` = `MX+MY` right half) across
     the zero-crowbar Stage-2 dynamic latch (`M_P2N/P`, `M_LP1/2`, `M_LN1/2`, `M_S2RN/P`),
     matching parasitic C & R on `OUTP`/`OUTN` and `s2_p`/`s2_n` for zero systematic offset.
  4. Full-width P-tap (`VSS`) and N-tap (`VDD`) guard rails isolating sensitive Stage-1 analog
     integrating preamplifiers from rail-to-rail Stage-2 digital regeneration latches.
  5. Exact physical BEOL M3-M5 MOM capacitors (`Asap7MomCap` from `asap7_passives`) stacked
     mirror-symmetrically (`MY` left, `R0` right) directly over Stage-1 FEOL (`C_FN`/`C_FP`
     m=10 in Miyahara; `C_ON`/`C_OP` m=20 over FIA Stage 1 + centered `C_RES` m=40 in FIA).
  6. Balanced symmetric routing of differential nets (`INP`/`INN`, `fn`/`fp`, `von`/`vop`,
     `OUTP`/`OUTN`) on M2/M3 with mirror-identical lengths and via counts.
"""
from __future__ import annotations

import os
import sys
from collections import Counter

from rla import Bundle, Cell, In, InOut, Io, Library, Out, Rect, Shape, Transform, block, layout
from rla.asap7 import (
    ASAP7, BOUND_B, CPP, CUT, FIN_P, M_LEN, SEL_V,
    NmosFin, NtapFin, PmosFin, PtapFin, ViaStack,
)

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from asap7_passives import Asap7MomCap, M4_W, V3_H, V3_W, V_ENC_M4  # noqa: E402

# ------------------------------------------------------------------ Grid & DRC constants (nm)
W = 3 * CPP          # 162 nm: width of an nf = 1 MOS tile
PITCH = 2 * CUT      # 36 nm: M2 track pitch (18 nm W, 18 nm S -> M2.S.1)
REACH = M_LEN // 2   # 19 nm: metal extension past via center (V1.M2.EN.2 / V2.M3.EN.2)
M1_GAP = 34          # >= 31 nm (M1.S.4-5 tip-to-tip clearance between 18 nm M1 lines)
M3_PITCH = CPP       # 54 nm: M3 riser pitch (36 nm edge-to-edge -> passes V2.S.1-4 & M3.S.1-6)
WELL_EX_GATE = 60    # >= 51 + 7 = 58 nm: vertical nwell extension past reflected PMOS gate (WELL.GATE.EX.2)


def _abba_16(a: str, b: str) -> list[str]:
    """16-element mirror-symmetric, 1st- and 2nd-order gradient-cancelling ABBA sequence."""
    half = [a, b, b, a, b, a, a, b]
    return half + list(reversed(half))


def _abba_24(a: str, b: str) -> list[str]:
    """24-element mirror-symmetric common-centroid ABBA sequence (12 A + 12 B)."""
    half = [a, b, b, a, b, a, a, b, b, a, a, b]
    return half + list(reversed(half))


def _abba_8(a: str, b: str) -> list[str]:
    """8-element mirror-symmetric common-centroid ABBA sequence (4 A + 4 B)."""
    half = [a, b, b, a]
    return half + list(reversed(half))


def _place_momcap(cell: Cell, cap: Asap7MomCap, transform: Transform, tag: str):
    """Instantiate `Asap7MomCap` geometry cleanly without child literal 'p'/'n'/'sub' net labels
    so parent nets propagate cleanly through `extract_asap7` with 0 shorts and 0 opens."""
    src = Library(ASAP7).layout(cap)
    clean = Cell(f"momcap_{tag}_{cap.nf}_{cap.l_nm}_{cap.m}", ASAP7)
    for s in src.shapes:
        clean.draw(Shape(s.layer, s.bbox))
    clean.bundle = Bundle(
        p=Shape(src.bundle.p.layer, src.bundle.p.bbox),
        n=Shape(src.bundle.n.layer, src.bundle.n.bbox),
        sub=Shape(src.bundle.sub.layer, src.bundle.sub.bbox),
    )
    return cell.instance(clean).transform(transform)


class _AnalogBuilder:
    """Helper for DRC-clean, mirror-symmetric ASAP7 multi-row analog layout construction."""

    def __init__(self, cell: Cell, x_mid: int):
        self.cell = cell
        self.x_mid = x_mid
        self.vias: dict[str, list[int]] = {}      # track_key -> list of via x-coords
        self.tr_y: dict[str, int] = {}            # track_key -> y-coord
        self.tr_net: dict[str, str] = {}          # track_key -> electrical net name
        self.m3_segs: list[tuple[int, int, int, str]] = []  # (x, y0, y1, net)

    def m1(self, x: int, b: int, t: int, net: str | None = None) -> Shape:
        return self.cell.draw(Shape("m1", Rect(x - CUT // 2, b, x + CUT // 2, t), net=net))

    def m2(self, l: int, y: int, r: int, net: str | None = None) -> Shape:
        return self.cell.draw(Shape("m2", Rect(l, y - CUT // 2, r, y + CUT // 2), net=net))

    def m3(self, x: int, b: int, t: int, net: str | None = None) -> Shape:
        return self.cell.draw(Shape("m3", Rect(x - CUT // 2, b, x + CUT // 2, t), net=net))

    def m4(self, l: int, y: int, r: int, net: str | None = None) -> Shape:
        return self.cell.draw(Shape("m4", Rect(l, y - M4_W // 2, r, y + M4_W // 2), net=net))

    def v3(self, x: int, y: int, net: str | None = None) -> Shape:
        return self.cell.draw(Shape("v3", Rect(x - V3_W // 2, y - V3_H // 2, x + V3_W // 2, y + V3_H // 2), net=net))

    def reg_track(self, key: str, y: int, net: str):
        self.tr_y[key] = y
        self.tr_net[key] = net
        self.vias.setdefault(key, [])

    def via12(self, key: str, x: int):
        self.vias[key].append(x)
        self.cell.generate(ViaStack("m1", "m2")).transform(Transform("R0", x, self.tr_y[key]))

    def via23(self, key: str, x: int):
        self.vias[key].append(x)
        self.cell.generate(ViaStack("m2", "m3")).transform(Transform("R0", x, self.tr_y[key]))

    def place_row(
        self,
        devs: list[tuple[str, int, str, str]],
        y_row: int,
        mos_cls,
        gate_tr: dict[str, str],
        down_tr: dict[str, str | None],
        up_tr: dict[str, str | None],
        *,
        x_start: int | None = None,
        mirror_right: bool = True,
        rail_down_y: int | None = None,
        rail_up_y: int | None = None,
        dummy_rail_tr: str | None = None,
    ) -> tuple[int, int]:
        """Place a row of nf=1 MOS tiles centered on `x_mid` (or starting at `x_start`).

        Each element of `devs` is `(name, nfin, vt, kind)` where `kind` is:
          - `"act"` : active device using `gate_tr`, `down_tr`, `up_tr`
          - `"dum_n"` : NMOS dummy tied to `VSS` (`rail_down_y` + `dummy_rail_tr` for gate)
          - `"dum_p"` : PMOS dummy tied to `VDD` (`rail_up_y` + `dummy_rail_tr` for gate)
        When `mirror_right=True`, tiles strictly to the right of `x_mid` are placed with
        `Transform("R180", x0 + W, y_row)` (exact vertical-axis mirror of left-half `MX` tiles).
        Returns `(x_left, x_right)` of the row.
        """
        n = len(devs)
        if x_start is None:
            x_start = self.x_mid - (n * W) // 2
        for k, (dev, nfin, vt, kind) in enumerate(devs):
            x0 = x_start + k * W
            is_right = mirror_right and (x0 >= self.x_mid)
            if is_right:
                inst = self.cell.generate(mos_cls(nfin, 1, vt)).transform(Transform("R180", x0 + W, y_row))
            else:
                inst = self.cell.generate(mos_cls(nfin, 1, vt)).transform(Transform.reflect_vert()).transform(
                    Transform("R0", x0, y_row)
                )
            g, s0, s1 = inst.io.g.bbox, inst.io.sd[0].bbox, inst.io.sd[1].bbox
            # Gate stub x: left end of g pad for MX, right end of g pad for R180 (exact mirror!)
            sx = (g.r - CUT // 2) if is_right else (g.l + CUT // 2)
            # s0 is ALWAYS under the gate pad -> runs DOWN; s1 is clear of gate pad -> runs UP (or DOWN)
            x_dn = (s0.l + s0.r) // 2
            x_up = (s1.l + s1.r) // 2

            if kind in ("dum_n", "dum_p"):
                # Tie gate to dummy_rail_tr (VSS or VDD M2 track) and both s/d to the supply rail
                assert dummy_rail_tr is not None
                self.m1(sx, g.b, self.tr_y[dummy_rail_tr] + REACH)
                self.via12(dummy_rail_tr, sx)
                if kind == "dum_n":
                    if rail_down_y is not None:
                        self.m1(x_dn, rail_down_y, s0.t)
                        self.m1(x_up, rail_down_y, s1.t)
                    else:
                        # Tie via dummy_rail_tr on M2 (s1 goes UP to dummy_rail_tr; s0 goes DOWN to down_tr if set)
                        self.m1(x_up, s1.b, self.tr_y[dummy_rail_tr] + REACH)
                        self.via12(dummy_rail_tr, x_up)
                        d_key = down_tr.get(dev)
                        if d_key is not None:
                            self.m1(x_dn, self.tr_y[d_key] - REACH, s0.t)
                            self.via12(d_key, x_dn)
                else:  # dum_p
                    if rail_up_y is not None:
                        self.m1(x_up, s1.b, rail_up_y)
                        # Connect s0 down to down_tr if given, else tie s0 to rail_up_y? Wait: s0 is under g pad!
                        # So for dum_p without a lower VDD track, tie s0 to dummy_rail_tr ONLY if below,
                        # or route s0 down to a lower VDD track; if down_tr[dev] is set use it!
                        d_key = down_tr.get(dev)
                        if d_key is not None:
                            self.m1(x_dn, self.tr_y[d_key] - REACH, s0.t)
                            self.via12(d_key, x_dn)
                        else:
                            # Short s0 to s1 across the bottom of active on M2!
                            y_sh = s0.b + CUT // 2
                            self.cell.generate(ViaStack("m1", "m2")).transform(Transform("R0", x_dn, y_sh))
                            self.cell.generate(ViaStack("m1", "m2")).transform(Transform("R0", x_up, y_sh))
                            self.m2(min(x_dn, x_up) - REACH, y_sh, max(x_dn, x_up) + REACH)
                    else:
                        self.m1(x_up, s1.b, self.tr_y[dummy_rail_tr] + REACH)
                        self.via12(dummy_rail_tr, x_up)
                        d_key = down_tr.get(dev)
                        if d_key is not None:
                            self.m1(x_dn, self.tr_y[d_key] - REACH, s0.t)
                            self.via12(d_key, x_dn)
                        else:
                            y_sh = s0.b + CUT // 2
                            self.cell.generate(ViaStack("m1", "m2")).transform(Transform("R0", x_dn, y_sh))
                            self.cell.generate(ViaStack("m1", "m2")).transform(Transform("R0", x_up, y_sh))
                            self.m2(min(x_dn, x_up) - REACH, y_sh, max(x_dn, x_up) + REACH)
                continue

            # Active device
            gk = gate_tr[dev]
            self.m1(sx, g.b, self.tr_y[gk] + REACH)
            self.via12(gk, sx)

            dk = down_tr[dev]
            if dk is not None:
                self.m1(x_dn, self.tr_y[dk] - REACH, s0.t)
                self.via12(dk, x_dn)
            else:
                assert rail_down_y is not None, f"{dev}: down_tr is None without rail_down_y"
                self.m1(x_dn, rail_down_y, s0.t)

            uk = up_tr[dev]
            if uk is not None:
                self.m1(x_up, s1.b, self.tr_y[uk] + REACH)
                self.via12(uk, x_up)
            else:
                assert rail_up_y is not None, f"{dev}: up_tr is None without rail_up_y"
                self.m1(x_up, s1.b, rail_up_y)

        return x_start, x_start + n * W

    def tap_rail(self, tap_cls, n_tiles: int, y_tap: int, net: str, *, x_start: int | None = None,
                 via_xs: list[int] | None = None) -> Shape:
        """Place a full-width PtapFin or NtapFin rail and optionally drop M1-M2-M3 taps at `via_xs`."""
        if x_start is None:
            x_start = self.x_mid - (n_tiles * W) // 2
        tap = self.cell.generate(tap_cls(1, 3 * n_tiles - 2)).transform(Transform("R0", x_start, y_tap))
        rail = tap.io.vnb if tap_cls is PtapFin else tap.io.vpb
        rb = rail.bbox
        # Label rail cleanly
        out = self.cell.draw(Shape("m1", rb, net=net))
        if via_xs:
            yc = (rb.b + rb.t) // 2
            # Extend rail if needed and drop ViaStack("m1", "m3") clear of tap V0s
            # Note: tap V0s sit at x_start + CPP*(j+1) + CPP//2 = x_start + 81 + 54*j.
            # Wait: x_start + 54*k (multiples of CPP!) are ALWAYS exactly midway between tap V0s (gap 27nm -> 9nm edge-to-edge? No, 27-18=9nm!).
            # Better: tap V0s are strictly inside [x_start + 72, x_start + n_tiles*W - 72]!
            # So dropping V1/V2 outside [x_start - 36] or at a vertical M1 stub offset ABOVE/BELOW the rail by >= 45 nm
            # keeps V1 completely clear of V0!
            for vx in via_xs:
                # Offset M1 stub horizontally along rail if outside, or vertically if inside
                if vx < rb.l + 40 or vx > rb.r - 40:
                    l_ext = min(rb.l, vx - REACH)
                    r_ext = max(rb.r, vx + REACH)
                    self.cell.draw(Shape("m1", Rect(l_ext, rb.b, r_ext, rb.t), net=net))
                    self.cell.generate(ViaStack("m1", "m3")).transform(Transform("R0", vx, yc))
                else:
                    # Drop V1 directly on rail at vx (note: V1 does not have DRC spacing to V0!)
                    # Wait: check V1.M1.EN.1 -> ViaStack("m1","m3") adds vertical M1 pad [yc-19, yc+19]
                    # which encloses V1 by 10 nm top & bottom AND touches the horizontal rail!
                    self.cell.generate(ViaStack("m1", "m3")).transform(Transform("R0", vx, yc))
        return out

    def riser(self, x: int, track_keys: list[str], net: str, *, extra_y: list[int] | None = None) -> Shape:
        """Create a vertical M3 riser at `x` tying together `track_keys` (and optional `extra_y` endpoints)."""
        ys = []
        for tk in track_keys:
            self.via23(tk, x)
            ys.append(self.tr_y[tk])
        if extra_y:
            ys.extend(extra_y)
        y0, y1 = min(ys) - REACH, max(ys) + REACH
        return self.m3(x, y0, y1, net=net)

    def finish_tracks(self) -> dict[str, Shape]:
        """Draw all registered M2 tracks spanning their via x-coordinates."""
        drawn: dict[str, Shape] = {}
        for key, xs in self.vias.items():
            if not xs:
                continue
            y = self.tr_y[key]
            drawn[key] = self.m2(min(xs) - REACH, y, max(xs) + REACH, net=self.tr_net[key])
        return drawn


# ==============================================================================
# 1. SarMiyaharaCmp (Miyahara / van Elzakker 2-Stage Zero-Crowbar SLVT Comparator)
# ==============================================================================

@block(io=Io(INP=In, INN=In, CLK=In, OUTP=Out, OUTN=Out, VDD=InOut, VSS=InOut))
class SarMiyaharaCmp:
    """Miyahara / van Elzakker 2-stage decoupled SLVT dynamic comparator (`sar_miyahara_cmp.shcomp`).

    Exact schematic parameters:
      Stage 1: M_TAIL (160n), M_INP (80n), M_INN (80n), M_RSTN (32p), M_RSTP (32p),
               C_FN & C_FP (Asap7MomCap nf=8, l=1000nm, m=10 -> ~40fF each)
      Stage 2: M_P2N (32p), M_P2P (32p), M_LP1 (32p), M_LP2 (32p),
               M_LN1 (24n), M_LN2 (24n), M_S2RN (16n), M_S2RP (16n)
    """
    mom_m: int = 10   # exact schematic m=10 (~38.4 fF active + ~10.5 fF shield)


@layout(SarMiyaharaCmp, ASAP7)
def _sar_miyahara_layout(t: SarMiyaharaCmp, cell: Cell):
    # 18-tile-wide FEOL core: 18 * 162 = 2916 nm, exact vertical symmetry axis at X_MID = 1458 nm
    N_TILES = 18
    CORE_W = N_TILES * W      # 2916 nm
    X_MID = CORE_W // 2       # 1458 nm
    b = _AnalogBuilder(cell, X_MID)

    # Central M3 riser corridor inside [X_MID - 270, X_MID + 270] (54 nm pitch -> zero V2/M3 DRC!)
    # Exact mirror-symmetric pairs around X_MID:
    X_OUTN = X_MID - 54       # 1404 (Stage 2 only: OUTN cross-couple riser)
    X_OUTP = X_MID + 54       # 1512 (Stage 2 only: OUTP cross-couple riser)
    X_CLK_L = X_MID - 54      # 1404 (Stage 1 only: shares X with OUTN, disjoint in Y by > 500 nm!)
    X_CLK_R = X_MID + 54      # 1512 (Stage 1 only: dual symmetric CLK riser)
    X_FN = X_MID - 108        # 1350 (fn: Stage 1 + C_FN -> Stage 2)
    X_FP = X_MID + 108        # 1566 (fp: Stage 1 + C_FP -> Stage 2)
    X_VDD_L = X_MID - 162     # 1296 (VDD dual symmetric trunk)
    X_VDD_R = X_MID + 162     # 1620
    X_VSS_L = X_MID - 216     # 1242 (VSS dual symmetric trunk + C_FN/C_FP n/sub tie)
    X_VSS_R = X_MID + 216     # 1674

    # ------------------------------------------------------------ Vertical floorplan (bottom -> top)
    # Bottom P-tap (VSS) under Row 1 (M_TAIL, 10 fins)
    a_tail = 10 * FIN_P       # 270 nm
    y_r1 = 0
    y_ptap1 = -a_tail - SEL_V - (FIN_P + SEL_V)   # -351 nm

    # Channel 1 (between Row 1 M_TAIL and Row 2 M_INP/M_INN):
    #   gate tracks: CLK_r1 (2*P), VSS_d1 (3*P)  [dummy tie]
    #   spare gap track: 4*P
    #   s/d track: vtail (5*P)
    b.reg_track("CLK_r1", y_r1 + 2 * PITCH, "CLK")
    b.reg_track("VSS_d1", y_r1 + 3 * PITCH, "VSS")
    b.reg_track("vtail", y_r1 + 5 * PITCH, "vtail")

    # Row 2 (M_INP / M_INN, 10 fins, 16-tile 2nd-order common-centroid ABBA + 2 dummies)
    a_in = 10 * FIN_P         # 270 nm
    y_r2 = b.tr_y["vtail"] + REACH + M1_GAP + a_in
    b.reg_track("INP", y_r2 + 2 * PITCH, "INP")
    b.reg_track("INN", y_r2 + 3 * PITCH, "INN")
    b.reg_track("VSS_d2", y_r2 + 4 * PITCH, "VSS")
    # spare track at +5*PITCH
    b.reg_track("fn_s1", y_r2 + 6 * PITCH, "fn")
    b.reg_track("fp_s1", y_r2 + 7 * PITCH, "fp")

    # Row 3 (M_RSTN / M_RSTP, 4 fins, 16-tile common-centroid ABBA + 2 dummies)
    a_rst = 4 * FIN_P         # 108 nm
    y_r3 = b.tr_y["fp_s1"] + REACH + M1_GAP + a_rst
    b.reg_track("CLK_r3", y_r3 + 2 * PITCH, "CLK")
    b.reg_track("VDD_d3", y_r3 + 3 * PITCH, "VDD")

    # Stage-1 N-tap (VDD) above Row 3, + full-width Guard P-tap (VSS) isolating Stage 1 from Stage 2!
    y_ntap1 = b.tr_y["VDD_d3"] + REACH + M1_GAP - (FIN_P - CUT) // 2
    # Keep N-tap nwell >= 108 nm away from Guard P-tap active (ACTIVE.WELL.S.4 >= 27 nm; use 140 nm)
    y_ptap2 = y_ntap1 + FIN_P + SEL_V + 108 + SEL_V

    # Row 4 (Stage-2 NMOS: D + 4*M_S2RN(4f) + 4*M_LN1(6f) | 4*M_LN2(6f) + 4*M_S2RP(4f) + D)
    a_s2n = 6 * FIN_P         # 162 nm (max active height in Row 4)
    y_r4 = y_ptap2 + FIN_P + SEL_V + SEL_V + a_s2n
    # Gate tracks for Row 4:
    #   fn_s2n (left) and fp_s2n (right) share the EXACT SAME Y track (gap > 1400 nm)!
    #   OUTN_g4 (left) and OUTP_g4 (right) share the EXACT SAME Y track (gap > 180 nm)!
    b.reg_track("fn_s2n", y_r4 + 2 * PITCH, "fn")
    b.reg_track("fp_s2n", y_r4 + 2 * PITCH, "fp")
    b.reg_track("OUTN_g4", y_r4 + 3 * PITCH, "OUTN")
    b.reg_track("OUTP_g4", y_r4 + 3 * PITCH, "OUTP")
    b.reg_track("VSS_d4", y_r4 + 4 * PITCH, "VSS")
    # spare track at +5*PITCH
    # S/D tracks shared between Row 4 (sd[1] UP) and Row 5 (sd[0] DOWN):
    b.reg_track("OUTP_d", y_r4 + 6 * PITCH, "OUTP")
    b.reg_track("OUTN_d", y_r4 + 7 * PITCH, "OUTN")

    # Row 5 (Stage-2 PMOS Cross-Coupled Latch: D + 4*M_LP1(8f) | 4*M_LP2(8f) + D, centered)
    a_lp = 8 * FIN_P          # 216 nm
    y_r5 = b.tr_y["OUTN_d"] + REACH + M1_GAP + a_lp
    b.reg_track("OUTN_g5", y_r5 + 2 * PITCH, "OUTN")
    b.reg_track("OUTP_g5", y_r5 + 2 * PITCH, "OUTP")
    b.reg_track("VDD_d5", y_r5 + 3 * PITCH, "VDD")
    # spare track at +4*PITCH
    # s2_p (left) and s2_n (right) share the EXACT SAME Y track (mirror-symmetric split!)
    b.reg_track("s2_p", y_r5 + 5 * PITCH, "s2_p")
    b.reg_track("s2_n", y_r5 + 5 * PITCH, "s2_n")

    # Row 6 (Stage-2 PMOS Input/Enable: D + 4*M_P2N(8f) | 4*M_P2P(8f) + D, centered)
    a_p2 = 8 * FIN_P          # 216 nm
    y_r6 = b.tr_y["s2_p"] + REACH + M1_GAP + a_p2
    b.reg_track("fn_s2p", y_r6 + 2 * PITCH, "fn")
    b.reg_track("fp_s2p", y_r6 + 2 * PITCH, "fp")
    b.reg_track("VDD_d6", y_r6 + 3 * PITCH, "VDD")

    # Top N-tap (VDD) closing Stage-2 PMOS n-well
    y_ntap2 = b.tr_y["VDD_d6"] + REACH + M1_GAP - (FIN_P - CUT) // 2

    # ------------------------------------------------------------ Place Tap Guard Rails
    vss1 = b.tap_rail(PtapFin, N_TILES, y_ptap1, "VSS", via_xs=[X_VSS_L, X_VSS_R])
    vdd1 = b.tap_rail(NtapFin, N_TILES, y_ntap1, "VDD", via_xs=[X_VDD_L, X_VDD_R])
    vss2 = b.tap_rail(PtapFin, N_TILES, y_ptap2, "VSS", via_xs=[X_VSS_L, X_VSS_R])
    vdd2 = b.tap_rail(NtapFin, N_TILES, y_ntap2, "VDD", via_xs=[X_VDD_L, X_VDD_R])

    # ------------------------------------------------------------ Place Stage-1 Rows
    # Row 1: M_TAIL (160 fins = 16 x 10f) + 2 tied-off dummies
    r1_devs = [("D", 10, "slvt", "dum_n")] + [("M_TAIL", 10, "slvt", "act")] * 16 + [("D", 10, "slvt", "dum_n")]
    b.place_row(
        r1_devs, y_r1, NmosFin,
        gate_tr={"M_TAIL": "CLK_r1"},
        down_tr={"M_TAIL": None},
        up_tr={"M_TAIL": "vtail"},
        rail_down_y=vss1.bbox.b,
        dummy_rail_tr="VSS_d1",
    )

    # Row 2: M_INP / M_INN (80f each = 8 x 10f each, 2nd-order common-centroid ABBA) + 2 dummies
    r2_devs = (
        [("D", 10, "slvt", "dum_n")]
        + [(d, 10, "slvt", "act") for d in _abba_16("M_INP", "M_INN")]
        + [("D", 10, "slvt", "dum_n")]
    )
    b.place_row(
        r2_devs, y_r2, NmosFin,
        gate_tr={"M_INP": "INP", "M_INN": "INN"},
        down_tr={"M_INP": "vtail", "M_INN": "vtail", "D": None},
        up_tr={"M_INP": "fn_s1", "M_INN": "fp_s1"},
        dummy_rail_tr="VSS_d2",
    )
    # Tie Row 2 dummy s0 (down) to s1 (up -> VSS_d2) via local M2 bar across bottom of dummy active
    for k in (0, 17):
        x0 = k * W
        is_r = x0 >= X_MID
        x_dn = (x0 + 108) if is_r else (x0 + 54)
        x_up = (x0 + 54) if is_r else (x0 + 108)
        y_sh = y_r2 - a_in + CUT // 2
        cell.generate(ViaStack("m1", "m2")).transform(Transform("R0", x_dn, y_sh))
        cell.generate(ViaStack("m1", "m2")).transform(Transform("R0", x_up, y_sh))
        b.m2(min(x_dn, x_up) - REACH, y_sh, max(x_dn, x_up) + REACH, net="VSS")

    # Row 3: M_RSTN / M_RSTP (32f each = 8 x 4f each, common-centroid ABBA) + 2 dummies
    r3_devs = (
        [("D", 4, "slvt", "dum_p")]
        + [(d, 4, "slvt", "act") for d in _abba_16("M_RSTN", "M_RSTP")]
        + [("D", 4, "slvt", "dum_p")]
    )
    r3_l, r3_r = b.place_row(
        r3_devs, y_r3, PmosFin,
        gate_tr={"M_RSTN": "CLK_r3", "M_RSTP": "CLK_r3"},
        down_tr={"M_RSTN": "fn_s1", "M_RSTP": "fp_s1"},
        up_tr={"M_RSTN": None, "M_RSTP": None},
        rail_up_y=vdd1.bbox.t,
        dummy_rail_tr="VDD_d3",
    )
    # Continuous n-well from Row 3 up to Stage-1 N-tap (satisfies WELL.GATE.EX.2!)
    cell.draw(Shape("nwell", Rect(r3_l, y_r3 - BOUND_B, r3_r, y_ntap1 - SEL_V)))

    # ------------------------------------------------------------ Place Stage-2 Rows (Exact Mirror Symmetry!)
    # Row 4: D + 4*M_S2RN(4f) + 4*M_LN1(6f) | 4*M_LN2(6f) + 4*M_S2RP(4f) + D
    r4_devs = (
        [("D", 4, "slvt", "dum_n")]
        + [("M_S2RN", 4, "slvt", "act")] * 4
        + [("M_LN1", 6, "slvt", "act")] * 4
        + [("M_LN2", 6, "slvt", "act")] * 4
        + [("M_S2RP", 4, "slvt", "act")] * 4
        + [("D", 4, "slvt", "dum_n")]
    )
    b.place_row(
        r4_devs, y_r4, NmosFin,
        gate_tr={"M_S2RN": "fn_s2n", "M_LN1": "OUTN_g4", "M_LN2": "OUTP_g4", "M_S2RP": "fp_s2n"},
        down_tr={"M_S2RN": None, "M_LN1": None, "M_LN2": None, "M_S2RP": None},
        up_tr={"M_S2RN": "OUTP_d", "M_LN1": "OUTP_d", "M_LN2": "OUTN_d", "M_S2RP": "OUTN_d"},
        rail_down_y=vss2.bbox.b,
        dummy_rail_tr="VSS_d4",
    )

    # Row 5: D + 4*M_LP1(8f) | 4*M_LP2(8f) + D
    r5_devs = (
        [("D", 8, "slvt", "dum_p")]
        + [("M_LP1", 8, "slvt", "act")] * 4
        + [("M_LP2", 8, "slvt", "act")] * 4
        + [("D", 8, "slvt", "dum_p")]
    )
    r5_l, r5_r = b.place_row(
        r5_devs, y_r5, PmosFin,
        gate_tr={"M_LP1": "OUTN_g5", "M_LP2": "OUTP_g5"},
        down_tr={"M_LP1": "OUTP_d", "M_LP2": "OUTN_d"},
        up_tr={"M_LP1": "s2_p", "M_LP2": "s2_n"},
        dummy_rail_tr="VDD_d5",
    )

    # Row 6: D + 4*M_P2N(8f) | 4*M_P2P(8f) + D
    r6_devs = (
        [("D", 8, "slvt", "dum_p")]
        + [("M_P2N", 8, "slvt", "act")] * 4
        + [("M_P2P", 8, "slvt", "act")] * 4
        + [("D", 8, "slvt", "dum_p")]
    )
    r6_l, r6_r = b.place_row(
        r6_devs, y_r6, PmosFin,
        gate_tr={"M_P2N": "fn_s2p", "M_P2P": "fp_s2p"},
        down_tr={"M_P2N": "s2_p", "M_P2P": "s2_n"},
        up_tr={"M_P2N": None, "M_P2P": None},
        rail_up_y=vdd2.bbox.t,
        dummy_rail_tr="VDD_d6",
    )
    # Single continuous n-well enclosing Row 5 + Row 6 + Top N-tap (WELL.GATE.EX.2 + WELL.S.1 clean!)
    nw_l = min(r5_l, r6_l, 0)
    nw_r = max(r5_r, r6_r, CORE_W)
    cell.draw(Shape("nwell", Rect(nw_l, y_r5 - a_lp - SEL_V, nw_r, y_ntap2 - SEL_V)))

    # ------------------------------------------------------------ BEOL M3-M5 Matched MOM Caps (C_FN, C_FP)
    # Place C_FP (R0) on right of central M3 corridor, and C_FN (MY) exact mirror on left!
    # In Asap7MomCap(nf=8, l=1000, m=10), left trunk s_trunk is at ox - 144 (left edge ox - 156, M4 at ox - 168).
    # Keep >= 96 nm clearance from X_VSS_R = X_MID + 216 (right edge X_MID + 225):
    #   ox_fp - 168 >= X_MID + 320  =>  ox_fp = X_MID + 492
    #   ox_fn = 2*X_MID - ox_fp = X_MID - 492 (with MY -> exact geometric mirror!)
    cap_spec = Asap7MomCap(nf=8, l_nm=1000, layers=4, m=t.mom_m)
    ox_fp = X_MID + 492
    ox_fn = X_MID - 492
    oy_cap = y_r1 - 120   # spans vertically right over Stage 1!
    c_fp = _place_momcap(cell, cap_spec, Transform("R0", ox_fp, oy_cap), "fp")
    c_fn = _place_momcap(cell, cap_spec, Transform.reflect_horiz().then(Transform("R0", ox_fn, oy_cap)), "fn")

    # Tap C_FP and C_FN M4 buses cleanly into the central M3 risers (exact mirror symmetry!):
    y_cap_n = (c_fp.io.n.bbox.b + c_fp.io.n.bbox.t) // 2
    y_cap_p = (c_fp.io.p.bbox.b + c_fp.io.p.bbox.t) // 2
    y_cap_s = (c_fp.io.sub.bbox.b + c_fp.io.sub.bbox.t) // 2

    # fn (left) and fp (right) M4 stubs -> V3 on X_FN and X_FP (tip-to-tip gap across X_MID = 216 - 48 = 168 nm >> 40 nm!)
    b.m4(c_fn.io.p.bbox.r - 24, y_cap_p, X_FN + V3_W // 2 + V_ENC_M4, net="fn")
    b.v3(X_FN, y_cap_p, net="fn")
    b.m4(X_FP - V3_W // 2 - V_ENC_M4, y_cap_p, c_fp.io.p.bbox.l + 24, net="fp")
    b.v3(X_FP, y_cap_p, net="fp")

    # VSS: continuous symmetric M4 bridges across X_MID connecting C_FN.n <-> C_FP.n and C_FN.sub <-> C_FP.sub!
    b.m4(c_fn.io.n.bbox.r - 24, y_cap_n, c_fp.io.n.bbox.l + 24, net="VSS")
    b.v3(X_VSS_L, y_cap_n, net="VSS")
    b.v3(X_VSS_R, y_cap_n, net="VSS")
    b.m4(c_fn.io.sub.bbox.r - 24, y_cap_s, c_fp.io.sub.bbox.l + 24, net="VSS")
    b.v3(X_VSS_L, y_cap_s, net="VSS")
    b.v3(X_VSS_R, y_cap_s, net="VSS")

    # ------------------------------------------------------------ Central Symmetric M3 Risers
    # Stage-1 CLK dual symmetric risers (stop at Row 3, > 400 nm below Stage-2 OUTN/OUTP risers!)
    b.riser(X_CLK_L, ["CLK_r1", "CLK_r3"], "CLK")
    b.riser(X_CLK_R, ["CLK_r1", "CLK_r3"], "CLK")

    # Stage-1 -> Stage-2 differential integrating nodes (fn on left, fp on right; also hit C_FN/C_FP V3!)
    b.riser(X_FN, ["fn_s1", "fn_s2n", "fn_s2p"], "fn", extra_y=[y_cap_p - 6, y_cap_p + 6])
    b.riser(X_FP, ["fp_s1", "fp_s2n", "fp_s2p"], "fp", extra_y=[y_cap_p - 6, y_cap_p + 6])

    # Stage-2 cross-coupled latch outputs (exact mirror-symmetric M3 risers!)
    outp_m3 = b.riser(X_OUTP, ["OUTP_d", "OUTP_g4", "OUTP_g5"], "OUTP")
    outn_m3 = b.riser(X_OUTN, ["OUTN_d", "OUTN_g4", "OUTN_g5"], "OUTN")

    # Dual symmetric VDD & VSS power trunks (connecting all guard rails + dummy tie tracks + MOM cap VSS!)
    y_vdd1_c = (vdd1.bbox.b + vdd1.bbox.t) // 2
    y_vdd2_c = (vdd2.bbox.b + vdd2.bbox.t) // 2
    y_vss1_c = (vss1.bbox.b + vss1.bbox.t) // 2
    y_vss2_c = (vss2.bbox.b + vss2.bbox.t) // 2
    b.riser(X_VDD_L, ["VDD_d3", "VDD_d5", "VDD_d6"], "VDD", extra_y=[y_vdd1_c, y_vdd2_c])
    b.riser(X_VDD_R, ["VDD_d3", "VDD_d5", "VDD_d6"], "VDD", extra_y=[y_vdd1_c, y_vdd2_c])
    b.riser(X_VSS_L, ["VSS_d1", "VSS_d2", "VSS_d4"], "VSS", extra_y=[y_vss1_c, y_vss2_c, y_cap_n - 6, y_cap_s + 6])
    b.riser(X_VSS_R, ["VSS_d1", "VSS_d2", "VSS_d4"], "VSS", extra_y=[y_vss1_c, y_vss2_c, y_cap_n - 6, y_cap_s + 6])

    tracks = b.finish_tracks()
    return Bundle(
        INP=tracks["INP"],
        INN=tracks["INN"],
        CLK=tracks["CLK_r1"],
        OUTP=outp_m3,
        OUTN=outn_m3,
        VDD=vdd2,
        VSS=vss1,
    )


# ==============================================================================
# 2. SarFiaCmp (Floating Inverter Amplifier Fine Comparator)
# ==============================================================================

@block(io=Io(INP=In, INN=In, CLK=In, CLKB=In, OUTP=Out, OUTN=Out, VDD=InOut, VSS=InOut))
class SarFiaCmp:
    """Floating Inverter Amplifier (FIA) fine comparator (`sar_fia_cmp.shcomp`).

    Exact schematic parameters:
      Block A (RVT Reservoir): C_RES (nf=15, l=1500nm, m=40 -> 446.4 fF),
                               M_PRE_HI (60p), M_PRE_LO (60n), M_EN_HI (100p), M_EN_LO (100n)
      Block B (LVT FIA Core) : M_FP1 (120p), M_FP2 (120p), M_FN1 (120n), M_FN2 (120n),
                               M_EQ (32n slvt), C_ON & C_OP (nf=8, l=1000nm, m=20 -> 76.8 fF active each)
      Block C (Delay Chain)  : U_DLY1 (2p/2n slvt), U_DLY2 (2p/2n slvt)
      Block D (SLVT Stage 2) : M_LTAIL (48n), M_LINP (24n), M_LINN (24n), M_LRSTN (16p), M_LRSTP (16p),
                               M_P2N (24p), M_P2P (24p), M_LP1 (24p), M_LP2 (24p),
                               M_LN1 (18n), M_LN2 (18n), M_S2RN (12n), M_S2RP (12n)
    """
    cres_m: int = 40   # exact schematic m=40 (446.4 fF)
    cout_m: int = 20   # exact schematic m=20 (76.8 fF active + 21.0 fF shield)


@layout(SarFiaCmp, ASAP7)
def _sar_fia_layout(t: SarFiaCmp, cell: Cell):
    # 26-tile-wide FIA FEOL core: 26 * 162 = 4212 nm, exact vertical symmetry axis at X_MID = 2106 nm
    N_TILES = 26
    CORE_W = N_TILES * W      # 4212 nm
    X_MID = CORE_W // 2       # 2106 nm
    b = _AnalogBuilder(cell, X_MID)

    # Central symmetric M3 riser corridor: [X_MID - 432, X_MID + 432] (54 nm pitch!)
    # Mirror pairs around X_MID (8 left + 8 right):
    #   ±54 : Stage 1 = INP (L) / INN (R);       Stage 2 = OUTN (L) / OUTP (R)
    #   ±108: Stage 1 = von (L) / vop (R) -> continues to Stage-2 M_LINP/M_LINN!
    #   ±162: Stage 1 = CLK (L) / CLK (R) -> continues to U_DLY1 (L)!
    #   ±216: Stage 1 = CLKB (L) / CLKB (R);     Stage 2 = fn (L) / fp (R)
    #   ±270: Stage 1 = vres_n (L) / vres_p (R) -> drops straight into centered C_RES!
    #   ±324: VDD dual symmetric trunk (all stages)
    #   ±378: VSS dual symmetric trunk (all stages + C_ON/C_OP/C_RES)
    X_INP = X_MID - 54
    X_INN = X_MID + 54
    X_OUTN = X_MID - 54       # disjoint in Y from X_INP (> 900 nm gap!)
    X_OUTP = X_MID + 54       # disjoint in Y from X_INN
    X_VON = X_MID - 108
    X_VOP = X_MID + 108
    X_CLK_L = X_MID - 162
    X_CLK_R = X_MID + 162
    X_CLKB_L = X_MID - 216
    X_CLKB_R = X_MID + 216
    X_FN = X_MID - 216        # Stage 2 only (disjoint in Y from Stage-1 CLKB by > 600 nm!)
    X_FP = X_MID + 216        # Stage 2 only
    X_VRES_N = X_MID - 270
    X_VRES_P = X_MID + 270
    X_VDD_L = X_MID - 324
    X_VDD_R = X_MID + 324
    X_VSS_L = X_MID - 378
    X_VSS_R = X_MID + 378
    # Delay chain local M3 jumpers (in Stage 2 only, completely clear of Stage-1 C_ON/C_OP!)
    X_CLKDB = X_MID - 6 * W + 54    # aligned right next to U_DLY1/U_DLY2 on left of Stage 2
    X_CLKD = X_MID - 6 * W + 108

    # ------------------------------------------------------------ Vertical floorplan (bottom -> top)
    # === BLOCK A + B: FIA Stage 1 ===
    a10 = 10 * FIN_P          # 270 nm
    a8 = 8 * FIN_P            # 216 nm
    a6 = 6 * FIN_P            # 162 nm
    a4 = 4 * FIN_P            # 108 nm

    # Row 1a: M_PRE_LO (60n = 6 x 10f, rvt) + 2 dummies = 8 tiles
    y_r1a = 0
    y_ptap1 = -a10 - SEL_V - (FIN_P + SEL_V)
    b.reg_track("CLKB_r1a", y_r1a + 2 * PITCH, "CLKB")
    b.reg_track("VSS_d1a", y_r1a + 3 * PITCH, "VSS")
    # spare +4*P
    b.reg_track("vres_n", y_r1a + 5 * PITCH, "vres_n")

    # Row 1b: M_EN_LO (100n = 10 x 10f, rvt) + 2 dummies = 12 tiles
    y_r1b = b.tr_y["vres_n"] + REACH + M1_GAP + a10
    b.reg_track("CLK_r1b", y_r1b + 2 * PITCH, "CLK")
    b.reg_track("VSS_d1b", y_r1b + 3 * PITCH, "VSS")
    # spare +4*P
    b.reg_track("vss_f", y_r1b + 5 * PITCH, "vss_f")

    # Row 2: M_FN1 / M_FN2 (120n each = 12 x 10f each, lvt, 24-tile common-centroid ABBA + 2 dummies = 26 tiles)
    y_r2 = b.tr_y["vss_f"] + REACH + M1_GAP + a10
    b.reg_track("INP_n", y_r2 + 2 * PITCH, "INP")
    b.reg_track("INN_n", y_r2 + 3 * PITCH, "INN")
    b.reg_track("VSS_d2", y_r2 + 4 * PITCH, "VSS")
    # spare +5*P
    b.reg_track("von_bot", y_r2 + 6 * PITCH, "von")
    b.reg_track("vop_bot", y_r2 + 7 * PITCH, "vop")

    # Row 3: M_EQ (32n = 4 x 8f, slvt) + 2 dummies = 6 tiles (cleanly separated from LVT Rows 2 & 4!)
    y_r3 = b.tr_y["vop_bot"] + REACH + M1_GAP + a8
    b.reg_track("CLKB_r3", y_r3 + 2 * PITCH, "CLKB")
    b.reg_track("VSS_d3", y_r3 + 3 * PITCH, "VSS")
    # spare +4*P
    b.reg_track("von_top", y_r3 + 5 * PITCH, "von")
    b.reg_track("vop_top", y_r3 + 6 * PITCH, "vop")

    # Row 4: M_FP1 / M_FP2 (120p each = 12 x 10f each, lvt, 24-tile common-centroid ABBA + 2 dummies = 26 tiles)
    y_r4 = b.tr_y["vop_top"] + REACH + M1_GAP + a10
    b.reg_track("INP_p", y_r4 + 2 * PITCH, "INP")
    b.reg_track("INN_p", y_r4 + 3 * PITCH, "INN")
    b.reg_track("VDD_d4", y_r4 + 4 * PITCH, "VDD")
    # spare +5*P
    b.reg_track("vdd_f", y_r4 + 6 * PITCH, "vdd_f")

    # Row 5a: M_EN_HI (100p = 10 x 10f, rvt) + 2 dummies = 12 tiles
    y_r5a = b.tr_y["vdd_f"] + REACH + M1_GAP + a10
    b.reg_track("CLKB_r5a", y_r5a + 2 * PITCH, "CLKB")
    b.reg_track("VDD_d5a", y_r5a + 3 * PITCH, "VDD")
    # spare +4*P
    b.reg_track("vres_p", y_r5a + 5 * PITCH, "vres_p")

    # Row 5b: M_PRE_HI (60p = 6 x 10f, rvt) + 2 dummies = 8 tiles
    y_r5b = b.tr_y["vres_p"] + REACH + M1_GAP + a10
    b.reg_track("CLK_r5b", y_r5b + 2 * PITCH, "CLK")
    b.reg_track("VDD_d5b", y_r5b + 3 * PITCH, "VDD")

    # Stage-1 / Stage-2 Isolation Guard Ring (N-tap VDD + P-tap VSS)
    y_ntap1 = b.tr_y["VDD_d5b"] + REACH + M1_GAP - (FIN_P - CUT) // 2
    y_ptap2 = y_ntap1 + FIN_P + SEL_V + 108 + SEL_V

    # === BLOCK C + D: Delay Chain + Lightweight Stage-2 Preamp (all SLVT) ===
    # Row 6: U_DLY1.N (2f) + U_DLY2.N (2f) [left] + D + 8*M_LTAIL(6f) + D [center] + 2 dummies [right] = 14 tiles
    y_r6 = y_ptap2 + FIN_P + SEL_V + SEL_V + a6
    b.reg_track("CLK_dly", y_r6 + 2 * PITCH, "CLK")
    b.reg_track("clkdb_g6", y_r6 + 3 * PITCH, "clkd_b")
    b.reg_track("clkd_g6", y_r6 + 4 * PITCH, "clk_d")
    b.reg_track("VSS_d6", y_r6 + 5 * PITCH, "VSS")
    # spare +6*P
    b.reg_track("ltail", y_r6 + 7 * PITCH, "ltail")
    b.reg_track("clkdb_d6", y_r6 + 8 * PITCH, "clkd_b")
    b.reg_track("clkd_d6", y_r6 + 9 * PITCH, "clk_d")

    # Row 7: M_LINP / M_LINN (24n each = 4 x 6f each, slvt, 8-tile common-centroid ABBA + 2 dummies = 10 tiles)
    y_r7 = b.tr_y["clkd_d6"] + REACH + M1_GAP + a6
    b.reg_track("vop_s2", y_r7 + 2 * PITCH, "vop")
    b.reg_track("von_s2", y_r7 + 3 * PITCH, "von")
    b.reg_track("VSS_d7", y_r7 + 4 * PITCH, "VSS")
    # spare +5*P
    b.reg_track("fn_s2", y_r7 + 6 * PITCH, "fn")
    b.reg_track("fp_s2", y_r7 + 7 * PITCH, "fp")

    # Row 8: U_DLY1.P (2f) + U_DLY2.P (2f) [left] + D + 8-tile ABBA M_LRSTN/P (4f) + D [center] + 2 dummies [right]
    y_r8 = b.tr_y["fp_s2"] + REACH + M1_GAP + a4
    b.reg_track("CLK_dlyp", y_r8 + 2 * PITCH, "CLK")
    b.reg_track("clkdb_g8", y_r8 + 3 * PITCH, "clkd_b")
    b.reg_track("clkd_g8", y_r8 + 4 * PITCH, "clk_d")
    b.reg_track("VDD_d8", y_r8 + 5 * PITCH, "VDD")
    # Note: U_DLY1.P / U_DLY2.P s0 (DOWN) go to dedicated tracks below Row 8 (clear of fn_s2/fp_s2 on center!)
    # Check: U_DLY1.P/U_DLY2.P sit at x < X_MID - 5*W, while fn_s2/fp_s2 are strictly inside [X_MID - 4*W, X_MID + 4*W]!
    # So clkdb_d8 and clkd_d8 can safely share the EXACT same Y as fn_s2 and fp_s2 (gap > 200 nm horizontally)!
    b.reg_track("clkdb_d8", b.tr_y["fn_s2"], "clkd_b")
    b.reg_track("clkd_d8", b.tr_y["fp_s2"], "clk_d")

    # Stage-2 Preamp / Latch Guard Ring (N-tap VDD + P-tap VSS)
    y_ntap2 = b.tr_y["VDD_d8"] + REACH + M1_GAP - (FIN_P - CUT) // 2
    y_ptap3 = y_ntap2 + FIN_P + SEL_V + 108 + SEL_V

    # === BLOCK D: Zero-Crowbar Stage-2 Output Latch (Exact Vertical-Axis Mirror Symmetry!) ===
    # Row 9: D + 2*M_S2RN(6f) + 3*M_LN1(6f) | 3*M_LN2(6f) + 2*M_S2RP(6f) + D = 12 tiles
    y_r9 = y_ptap3 + FIN_P + SEL_V + SEL_V + a6
    b.reg_track("fn_s2n", y_r9 + 2 * PITCH, "fn")
    b.reg_track("fp_s2n", y_r9 + 2 * PITCH, "fp")
    b.reg_track("OUTN_g9", y_r9 + 3 * PITCH, "OUTN")
    b.reg_track("OUTP_g9", y_r9 + 3 * PITCH, "OUTP")
    b.reg_track("VSS_d9", y_r9 + 4 * PITCH, "VSS")
    # spare +5*P
    b.reg_track("OUTP_d", y_r9 + 6 * PITCH, "OUTP")
    b.reg_track("OUTN_d", y_r9 + 7 * PITCH, "OUTN")

    # Row 10: D + 4*M_LP1(6f) | 4*M_LP2(6f) + D = 10 tiles
    y_r10 = b.tr_y["OUTN_d"] + REACH + M1_GAP + a6
    b.reg_track("OUTN_g10", y_r10 + 2 * PITCH, "OUTN")
    b.reg_track("OUTP_g10", y_r10 + 2 * PITCH, "OUTP")
    b.reg_track("VDD_d10", y_r10 + 3 * PITCH, "VDD")
    # spare +4*P
    b.reg_track("s2_p", y_r10 + 5 * PITCH, "s2_p")
    b.reg_track("s2_n", y_r10 + 5 * PITCH, "s2_n")

    # Row 11: D + 4*M_P2N(6f) | 4*M_P2P(6f) + D = 10 tiles
    y_r11 = b.tr_y["s2_p"] + REACH + M1_GAP + a6
    b.reg_track("fn_s2p", y_r11 + 2 * PITCH, "fn")
    b.reg_track("fp_s2p", y_r11 + 2 * PITCH, "fp")
    b.reg_track("VDD_d11", y_r11 + 3 * PITCH, "VDD")

    # Top N-tap (VDD) closing Stage-2 Latch PMOS n-well
    y_ntap3 = b.tr_y["VDD_d11"] + REACH + M1_GAP - (FIN_P - CUT) // 2

    # ------------------------------------------------------------ Place Tap Guard Rails
    vss1 = b.tap_rail(PtapFin, N_TILES, y_ptap1, "VSS", via_xs=[X_VSS_L, X_VSS_R])
    vdd1 = b.tap_rail(NtapFin, N_TILES, y_ntap1, "VDD", via_xs=[X_VDD_L, X_VDD_R])
    vss2 = b.tap_rail(PtapFin, N_TILES, y_ptap2, "VSS", via_xs=[X_VSS_L, X_VSS_R])
    vdd2 = b.tap_rail(NtapFin, N_TILES, y_ntap2, "VDD", via_xs=[X_VDD_L, X_VDD_R])
    vss3 = b.tap_rail(PtapFin, N_TILES, y_ptap3, "VSS", via_xs=[X_VSS_L, X_VSS_R])
    vdd3 = b.tap_rail(NtapFin, N_TILES, y_ntap3, "VDD", via_xs=[X_VDD_L, X_VDD_R])

    def _tie_floating_n_dummies(x_row_l: int, n_row: int, y_row: int, a_row: int):
        """For NMOS rows not directly over a P-tap, short dummy s0 to dummy s1 (which ties to VSS M2)."""
        for k in (0, n_row - 1):
            x0 = x_row_l + k * W
            is_r = x0 >= X_MID
            x_dn = (x0 + 108) if is_r else (x0 + 54)
            x_up = (x0 + 54) if is_r else (x0 + 108)
            y_sh = y_row - a_row + CUT // 2
            cell.generate(ViaStack("m1", "m2")).transform(Transform("R0", x_dn, y_sh))
            cell.generate(ViaStack("m1", "m2")).transform(Transform("R0", x_up, y_sh))
            b.m2(min(x_dn, x_up) - REACH, y_sh, max(x_dn, x_up) + REACH, net="VSS")

    # ------------------------------------------------------------ Place FIA Stage-1 Rows
    # Row 1a: M_PRE_LO (60n = 6 x 10f, rvt)
    r1a_devs = [("D", 10, "rvt", "dum_n")] + [("M_PRE_LO", 10, "rvt", "act")] * 6 + [("D", 10, "rvt", "dum_n")]
    b.place_row(
        r1a_devs, y_r1a, NmosFin,
        gate_tr={"M_PRE_LO": "CLKB_r1a"},
        down_tr={"M_PRE_LO": None},
        up_tr={"M_PRE_LO": "vres_n"},
        rail_down_y=vss1.bbox.b,
        dummy_rail_tr="VSS_d1a",
    )

    # Row 1b: M_EN_LO (100n = 10 x 10f, rvt)
    r1b_devs = [("D", 10, "rvt", "dum_n")] + [("M_EN_LO", 10, "rvt", "act")] * 10 + [("D", 10, "rvt", "dum_n")]
    r1b_l, _ = b.place_row(
        r1b_devs, y_r1b, NmosFin,
        gate_tr={"M_EN_LO": "CLK_r1b"},
        down_tr={"M_EN_LO": "vres_n"},
        up_tr={"M_EN_LO": "vss_f"},
        dummy_rail_tr="VSS_d1b",
    )
    _tie_floating_n_dummies(r1b_l, len(r1b_devs), y_r1b, a10)

    # Row 2: M_FN1 / M_FN2 (120n each = 12 x 10f each, lvt, common-centroid ABBA)
    r2_devs = (
        [("D", 10, "lvt", "dum_n")]
        + [(d, 10, "lvt", "act") for d in _abba_24("M_FN1", "M_FN2")]
        + [("D", 10, "lvt", "dum_n")]
    )
    r2_l, _ = b.place_row(
        r2_devs, y_r2, NmosFin,
        gate_tr={"M_FN1": "INP_n", "M_FN2": "INN_n"},
        down_tr={"M_FN1": "vss_f", "M_FN2": "vss_f"},
        up_tr={"M_FN1": "von_bot", "M_FN2": "vop_bot"},
        dummy_rail_tr="VSS_d2",
    )
    _tie_floating_n_dummies(r2_l, len(r2_devs), y_r2, a10)

    # Row 3: M_EQ (32n = 4 x 8f, slvt): mirror-symmetric von<->vop equalization!
    r3_devs = (
        [("D", 8, "slvt", "dum_n")]
        + [("M_EQ_L", 8, "slvt", "act")] * 2
        + [("M_EQ_R", 8, "slvt", "act")] * 2
        + [("D", 8, "slvt", "dum_n")]
    )
    r3_l, _ = b.place_row(
        r3_devs, y_r3, NmosFin,
        gate_tr={"M_EQ_L": "CLKB_r3", "M_EQ_R": "CLKB_r3"},
        down_tr={"M_EQ_L": "von_bot", "M_EQ_R": "vop_bot"},
        up_tr={"M_EQ_L": "vop_top", "M_EQ_R": "von_top"},
        dummy_rail_tr="VSS_d3",
    )
    _tie_floating_n_dummies(r3_l, len(r3_devs), y_r3, a8)

    # Row 4: M_FP1 / M_FP2 (120p each = 12 x 10f each, lvt, common-centroid ABBA)
    r4_devs = (
        [("D", 10, "lvt", "dum_p")]
        + [(d, 10, "lvt", "act") for d in _abba_24("M_FP1", "M_FP2")]
        + [("D", 10, "lvt", "dum_p")]
    )
    r4_l, r4_r = b.place_row(
        r4_devs, y_r4, PmosFin,
        gate_tr={"M_FP1": "INP_p", "M_FP2": "INN_p"},
        down_tr={"M_FP1": "von_top", "M_FP2": "vop_top"},
        up_tr={"M_FP1": "vdd_f", "M_FP2": "vdd_f"},
        dummy_rail_tr="VDD_d4",
    )

    # Row 5a: M_EN_HI (100p = 10 x 10f, rvt)
    r5a_devs = [("D", 10, "rvt", "dum_p")] + [("M_EN_HI", 10, "rvt", "act")] * 10 + [("D", 10, "rvt", "dum_p")]
    b.place_row(
        r5a_devs, y_r5a, PmosFin,
        gate_tr={"M_EN_HI": "CLKB_r5a"},
        down_tr={"M_EN_HI": "vdd_f"},
        up_tr={"M_EN_HI": "vres_p"},
        dummy_rail_tr="VDD_d5a",
    )

    # Row 5b: M_PRE_HI (60p = 6 x 10f, rvt)
    r5b_devs = [("D", 10, "rvt", "dum_p")] + [("M_PRE_HI", 10, "rvt", "act")] * 6 + [("D", 10, "rvt", "dum_p")]
    b.place_row(
        r5b_devs, y_r5b, PmosFin,
        gate_tr={"M_PRE_HI": "CLK_r5b"},
        down_tr={"M_PRE_HI": "vres_p"},
        up_tr={"M_PRE_HI": None},
        rail_up_y=vdd1.bbox.t,
        dummy_rail_tr="VDD_d5b",
    )
    # Continuous Stage-1 PMOS n-well covering Row 4 + Row 5a + Row 5b + Stage-1 N-tap (WELL.GATE.EX.2 clean!)
    cell.draw(Shape("nwell", Rect(r4_l, y_r4 - a10 - SEL_V, r4_r, y_ntap1 - SEL_V)))

    # ------------------------------------------------------------ Place Stage-2 Preamp & Delay Chain
    # Row 6: U_DLY1.N (2f) + U_DLY2.N (2f) [left] + D + 8*M_LTAIL(6f) + D [center] + 2 dummies [right]
    r6_devs = (
        [("U_DLY1N", 2, "slvt", "act"), ("U_DLY2N", 2, "slvt", "act")]
        + [("D", 6, "slvt", "dum_n")]
        + [("M_LTAIL", 6, "slvt", "act")] * 8
        + [("D", 6, "slvt", "dum_n")]
        + [("D", 2, "slvt", "dum_n"), ("D", 2, "slvt", "dum_n")]
    )
    b.place_row(
        r6_devs, y_r6, NmosFin,
        gate_tr={"U_DLY1N": "CLK_dly", "U_DLY2N": "clkdb_g6", "M_LTAIL": "clkd_g6"},
        down_tr={"U_DLY1N": None, "U_DLY2N": None, "M_LTAIL": None},
        up_tr={"U_DLY1N": "clkdb_d6", "U_DLY2N": "clkd_d6", "M_LTAIL": "ltail"},
        rail_down_y=vss2.bbox.b,
        dummy_rail_tr="VSS_d6",
    )

    # Row 7: M_LINP / M_LINN (24n each = 4 x 6f each, slvt, common-centroid ABBA)
    r7_devs = (
        [("D", 6, "slvt", "dum_n")]
        + [(d, 6, "slvt", "act") for d in _abba_8("M_LINP", "M_LINN")]
        + [("D", 6, "slvt", "dum_n")]
    )
    r7_l, _ = b.place_row(
        r7_devs, y_r7, NmosFin,
        gate_tr={"M_LINP": "vop_s2", "M_LINN": "von_s2"},
        down_tr={"M_LINP": "ltail", "M_LINN": "ltail"},
        up_tr={"M_LINP": "fn_s2", "M_LINN": "fp_s2"},
        dummy_rail_tr="VSS_d7",
    )
    _tie_floating_n_dummies(r7_l, len(r7_devs), y_r7, a6)

    # Row 8: U_DLY1.P (2f) + U_DLY2.P (2f) [left] + D + 8-tile ABBA M_LRSTN/P (4f) + D + 2 dummies [right]
    r8_devs = (
        [("U_DLY1P", 2, "slvt", "act"), ("U_DLY2P", 2, "slvt", "act")]
        + [("D", 4, "slvt", "dum_p")]
        + [(d, 4, "slvt", "act") for d in _abba_8("M_LRSTN", "M_LRSTP")]
        + [("D", 4, "slvt", "dum_p")]
        + [("D", 2, "slvt", "dum_p"), ("D", 2, "slvt", "dum_p")]
    )
    r8_l, r8_r = b.place_row(
        r8_devs, y_r8, PmosFin,
        gate_tr={"U_DLY1P": "CLK_dlyp", "U_DLY2P": "clkdb_g8", "M_LRSTN": "clkd_g8", "M_LRSTP": "clkd_g8"},
        down_tr={"U_DLY1P": "clkdb_d8", "U_DLY2P": "clkd_d8", "M_LRSTN": "fn_s2", "M_LRSTP": "fp_s2"},
        up_tr={"U_DLY1P": None, "U_DLY2P": None, "M_LRSTN": None, "M_LRSTP": None},
        rail_up_y=vdd2.bbox.t,
        dummy_rail_tr="VDD_d8",
    )
    cell.draw(Shape("nwell", Rect(0, y_r8 - a4 - SEL_V, CORE_W, y_ntap2 - SEL_V)))

    # ------------------------------------------------------------ Place Stage-2 Zero-Crowbar Latch
    # Row 9: D + 2*M_S2RN(6f) + 3*M_LN1(6f) | 3*M_LN2(6f) + 2*M_S2RP(6f) + D
    r9_devs = (
        [("D", 6, "slvt", "dum_n")]
        + [("M_S2RN", 6, "slvt", "act")] * 2
        + [("M_LN1", 6, "slvt", "act")] * 3
        + [("M_LN2", 6, "slvt", "act")] * 3
        + [("M_S2RP", 6, "slvt", "act")] * 2
        + [("D", 6, "slvt", "dum_n")]
    )
    b.place_row(
        r9_devs, y_r9, NmosFin,
        gate_tr={"M_S2RN": "fn_s2n", "M_LN1": "OUTN_g9", "M_LN2": "OUTP_g9", "M_S2RP": "fp_s2n"},
        down_tr={"M_S2RN": None, "M_LN1": None, "M_LN2": None, "M_S2RP": None},
        up_tr={"M_S2RN": "OUTP_d", "M_LN1": "OUTP_d", "M_LN2": "OUTN_d", "M_S2RP": "OUTN_d"},
        rail_down_y=vss3.bbox.b,
        dummy_rail_tr="VSS_d9",
    )

    # Row 10: D + 4*M_LP1(6f) | 4*M_LP2(6f) + D
    r10_devs = (
        [("D", 6, "slvt", "dum_p")]
        + [("M_LP1", 6, "slvt", "act")] * 4
        + [("M_LP2", 6, "slvt", "act")] * 4
        + [("D", 6, "slvt", "dum_p")]
    )
    b.place_row(
        r10_devs, y_r10, PmosFin,
        gate_tr={"M_LP1": "OUTN_g10", "M_LP2": "OUTP_g10"},
        down_tr={"M_LP1": "OUTP_d", "M_LP2": "OUTN_d"},
        up_tr={"M_LP1": "s2_p", "M_LP2": "s2_n"},
        dummy_rail_tr="VDD_d10",
    )

    # Row 11: D + 4*M_P2N(6f) | 4*M_P2P(6f) + D
    r11_devs = (
        [("D", 6, "slvt", "dum_p")]
        + [("M_P2N", 6, "slvt", "act")] * 4
        + [("M_P2P", 6, "slvt", "act")] * 4
        + [("D", 6, "slvt", "dum_p")]
    )
    b.place_row(
        r11_devs, y_r11, PmosFin,
        gate_tr={"M_P2N": "fn_s2p", "M_P2P": "fp_s2p"},
        down_tr={"M_P2N": "s2_p", "M_P2P": "s2_n"},
        up_tr={"M_P2N": None, "M_P2P": None},
        rail_up_y=vdd3.bbox.t,
        dummy_rail_tr="VDD_d11",
    )
    cell.draw(Shape("nwell", Rect(0, y_r10 - a6 - SEL_V, CORE_W, y_ntap3 - SEL_V)))

    # ------------------------------------------------------------ BEOL M3-M5 MOM Capacitors
    # 1) C_ON (left, MY) & C_OP (right, R0): m=20 (76.8 fF active each), stacked mirror-symmetrically over Stage 1!
    #    Keep inner edge clear of X_VSS_R = X_MID + 378 -> ox_cop = X_MID + 660 (left M4 trunk at ox - 168 = X_MID + 492)
    cout_spec = Asap7MomCap(nf=8, l_nm=1000, layers=4, m=t.cout_m)
    ox_cop = X_MID + 660
    ox_con = X_MID - 660
    oy_cout = y_r1a + 120    # sits strictly inside Stage 1 Y-span (clear of Stage 2!)
    c_op = _place_momcap(cell, cout_spec, Transform("R0", ox_cop, oy_cout), "vop")
    c_on = _place_momcap(cell, cout_spec, Transform.reflect_horiz().then(Transform("R0", ox_con, oy_cout)), "von")

    y_co_n = (c_op.io.n.bbox.b + c_op.io.n.bbox.t) // 2
    y_co_p = (c_op.io.p.bbox.b + c_op.io.p.bbox.t) // 2
    y_co_s = (c_op.io.sub.bbox.b + c_op.io.sub.bbox.t) // 2

    # von (left) & vop (right) M4 taps -> V3 on X_VON and X_VOP (exact mirror symmetry!)
    b.m4(c_on.io.p.bbox.r - 24, y_co_p, X_VON + V3_W // 2 + V_ENC_M4, net="von")
    b.v3(X_VON, y_co_p, net="von")
    b.m4(X_VOP - V3_W // 2 - V_ENC_M4, y_co_p, c_op.io.p.bbox.l + 24, net="vop")
    b.v3(X_VOP, y_co_p, net="vop")

    # VSS bridges across X_MID connecting C_ON & C_OP bottom/shield plates to dual VSS trunks
    b.m4(c_on.io.n.bbox.r - 24, y_co_n, c_op.io.n.bbox.l + 24, net="VSS")
    b.v3(X_VSS_L, y_co_n, net="VSS")
    b.v3(X_VSS_R, y_co_n, net="VSS")
    b.m4(c_on.io.sub.bbox.r - 24, y_co_s, c_op.io.sub.bbox.l + 24, net="VSS")
    b.v3(X_VSS_L, y_co_s, net="VSS")
    b.v3(X_VSS_R, y_co_s, net="VSS")

    # 2) C_RES (446.4 fF, nf=15, l=1500nm, m=40): centered directly on X_MID below Bottom P-tap!
    cres_spec = Asap7MomCap(nf=15, l_nm=1500, layers=4, m=t.cres_m)
    cres_probe = Library(ASAP7).layout(cres_spec)
    cb = cres_probe.bbox
    cres_dx = X_MID - (cb.l + cb.r) // 2
    # Place C_RES cleanly below Bottom P-tap (gap >= 360 nm for M4 interface tracks)
    cres_dy = y_ptap1 - SEL_V - 360 - cb.t
    c_res = _place_momcap(cell, cres_spec, Transform("R0", cres_dx, cres_dy), "cres")

    # Route C_RES p (vres_p), n (vres_n), sub (VSS) from top row of C_RES up to M3 risers via clean M4/V4/M5 taps!
    # Look at Asap7MomCap geometry:
    #   - p_trunk (M5) is at cres_dx - 72, running up to top_row + y_top_bus + 24
    #   - s_trunk (M5) is at cres_dx - 144, running up to top_row + y_sub_bus + 24
    #   - n_trunk (M5) is at cres_dx + total_w + 96, running up to top_row + y_bot_bus + 24
    # Let's extend those 3 M5 trunks up into the 360 nm interface band above C_RES, then turn onto
    # 3 strictly horizontal M4 buses (spaced by 72 nm >= 24 nm) right to X_VRES_P, X_VRES_N, and X_VSS_L!
    # Let's compute exact trunk x-coordinates from c_res geometry:
    c_res_top = c_res.bbox.t
    y_m4_vn = c_res_top + 60      # horizontal M4 bus for vres_n
    y_m4_vp = c_res_top + 132     # horizontal M4 bus for vres_p
    y_m4_vs = c_res_top + 204     # horizontal M4 bus for C_RES sub -> VSS

    # Find exact top M5 trunks of C_RES by inspecting c_res.io / cell geometry:
    # In Asap7MomCap(nf=15, l=1500, m=40): cols=8, rows=5, n_total=18, fx_pitch=48, unit_w=18*48+96=960,
    # total_w = 8*960 - 96 = 7584.
    #   xp = cres_dx - 72  (p_trunk -> vres_p)
    #   xs = cres_dx - 144 (s_trunk -> VSS)
    #   xn = cres_dx + 7584 + 96 = cres_dx + 7680 (n_trunk -> vres_n)
    cres_xp = cres_dx - 72
    cres_xs = cres_dx - 144
    cres_xn = cres_dx + (8 * (18 * 48 + 96) - 96) + 96

    # Extend each M5 trunk vertically up to its M4 bus, drop V4 (24x24), run horizontal M4 to central M3 riser, drop V3!
    # 1) vres_p (p_trunk at cres_xp -> X_VRES_P)
    cell.draw(Shape("m5", Rect(cres_xp - 12, c_res.io.p.bbox.b, cres_xp + 12, y_m4_vp + 24), net="vres_p"))
    cell.draw(Shape("v4", Rect(cres_xp - 12, y_m4_vp - 12, cres_xp + 12, y_m4_vp + 12), net="vres_p"))
    b.m4(min(cres_xp, X_VRES_P) - 24, y_m4_vp, max(cres_xp, X_VRES_P) + 24, net="vres_p")
    b.v3(X_VRES_P, y_m4_vp, net="vres_p")

    # 2) vres_n (n_trunk at cres_xn -> X_VRES_N)
    cell.draw(Shape("m5", Rect(cres_xn - 12, c_res.io.n.bbox.b, cres_xn + 12, y_m4_vn + 24), net="vres_n"))
    cell.draw(Shape("v4", Rect(cres_xn - 12, y_m4_vn - 12, cres_xn + 12, y_m4_vn + 12), net="vres_n"))
    b.m4(min(cres_xn, X_VRES_N) - 24, y_m4_vn, max(cres_xn, X_VRES_N) + 24, net="vres_n")
    b.v3(X_VRES_N, y_m4_vn, net="vres_n")

    # 3) sub shield (s_trunk at cres_xs -> X_VSS_L & X_VSS_R)
    cell.draw(Shape("m5", Rect(cres_xs - 12, c_res.io.sub.bbox.b, cres_xs + 12, y_m4_vs + 24), net="VSS"))
    cell.draw(Shape("v4", Rect(cres_xs - 12, y_m4_vs - 12, cres_xs + 12, y_m4_vs + 12), net="VSS"))
    b.m4(min(cres_xs, X_VSS_L) - 24, y_m4_vs, max(cres_xs, X_VSS_R) + 24, net="VSS")
    b.v3(X_VSS_L, y_m4_vs, net="VSS")
    b.v3(X_VSS_R, y_m4_vs, net="VSS")

    # ------------------------------------------------------------ Central Symmetric M3 Risers
    # Differential inputs INP / INN (Row 2 NMOS <-> Row 4 PMOS)
    inp_m3 = b.riser(X_INP, ["INP_n", "INP_p"], "INP")
    inn_m3 = b.riser(X_INN, ["INN_n", "INN_p"], "INN")

    # Differential FIA outputs von / vop (Row 2 <-> Row 3 <-> Row 4 <-> C_ON/C_OP <-> Row 7 Stage-2 preamp!)
    b.riser(X_VON, ["von_bot", "von_top", "von_s2"], "von", extra_y=[y_co_p - 6, y_co_p + 6])
    b.riser(X_VOP, ["vop_bot", "vop_top", "vop_s2"], "vop", extra_y=[y_co_p - 6, y_co_p + 6])

    # Clocks CLK & CLKB (dual symmetric risers in Stage 1; CLK_L also continues up to U_DLY1 in Stage 2!)
    clk_m3 = b.riser(X_CLK_L, ["CLK_r1b", "CLK_r5b", "CLK_dly", "CLK_dlyp"], "CLK")
    b.riser(X_CLK_R, ["CLK_r1b", "CLK_r5b"], "CLK")
    clkb_m3 = b.riser(X_CLKB_L, ["CLKB_r1a", "CLKB_r3", "CLKB_r5a"], "CLKB")
    b.riser(X_CLKB_R, ["CLKB_r1a", "CLKB_r3", "CLKB_r5a"], "CLKB")

    # Reservoir cap risers vres_n & vres_p (C_RES -> Row 1a/1b & Row 5a/5b)
    b.riser(X_VRES_N, ["vres_n"], "vres_n", extra_y=[y_m4_vn - 6, y_m4_vn + 6])
    b.riser(X_VRES_P, ["vres_p"], "vres_p", extra_y=[y_m4_vp - 6, y_m4_vp + 6])

    # Delay chain internal risers clkd_b and clk_d (strictly inside Stage 2, clear of C_ON/C_OP!)
    b.riser(X_CLKDB, ["clkdb_g6", "clkdb_d6", "clkdb_d8", "clkdb_g8"], "clkd_b")
    b.riser(X_CLKD, ["clkd_g6", "clkd_d6", "clkd_d8", "clkd_g8"], "clk_d")

    # Stage-2 integrating nodes fn / fp (Row 7/8 -> Row 9 -> Row 11; shares X with Stage-1 CLKB, disjoint in Y!)
    b.riser(X_FN, ["fn_s2", "fn_s2n", "fn_s2p"], "fn")
    b.riser(X_FP, ["fp_s2", "fp_s2n", "fp_s2p"], "fp")

    # Stage-2 latch cross-coupled outputs OUTP / OUTN (exact mirror-symmetric M3 risers!)
    outp_m3 = b.riser(X_OUTP, ["OUTP_d", "OUTP_g9", "OUTP_g10"], "OUTP")
    outn_m3 = b.riser(X_OUTN, ["OUTN_d", "OUTN_g9", "OUTN_g10"], "OUTN")

    # Dual symmetric VDD & VSS power trunks (connecting all guard rails + dummy tie tracks + all 3 MOM caps!)
    vdd_ys = [(s.bbox.b + s.bbox.t) // 2 for s in (vdd1, vdd2, vdd3)]
    vss_ys = [(s.bbox.b + s.bbox.t) // 2 for s in (vss1, vss2, vss3)]
    vdd_tracks = ["VDD_d4", "VDD_d5a", "VDD_d5b", "VDD_d8", "VDD_d10", "VDD_d11"]
    vss_tracks = ["VSS_d1a", "VSS_d1b", "VSS_d2", "VSS_d3", "VSS_d6", "VSS_d7", "VSS_d9"]
    b.riser(X_VDD_L, vdd_tracks, "VDD", extra_y=vdd_ys)
    b.riser(X_VDD_R, vdd_tracks, "VDD", extra_y=vdd_ys)
    b.riser(X_VSS_L, vss_tracks, "VSS", extra_y=vss_ys + [y_co_n - 6, y_co_s + 6, y_m4_vs - 6])
    b.riser(X_VSS_R, vss_tracks, "VSS", extra_y=vss_ys + [y_co_n - 6, y_co_s + 6, y_m4_vs - 6])

    b.finish_tracks()
    return Bundle(
        INP=inp_m3,
        INN=inn_m3,
        CLK=clk_m3,
        CLKB=clkb_m3,
        OUTP=outp_m3,
        OUTN=outn_m3,
        VDD=vdd3,
        VSS=vss1,
    )


# ==============================================================================
# Verification Entrypoint
# ==============================================================================

def _summarize_mosfets(mosfets: Counter) -> dict:
    """Split extracted MOSFET tiles into active devices (by net tuple) and tied-off dummies."""
    active_devs: Counter = Counter()
    dummy_tiles = 0
    active_fins = 0
    dummy_fins = 0
    for (kind, vt, g, sd, nfin), cnt in mosfets.items():
        if (kind == "nmos" and g == "VSS" and sd == ("VSS", "VSS")) or (
            kind == "pmos" and g == "VDD" and sd == ("VDD", "VDD")
        ):
            dummy_tiles += cnt
            dummy_fins += cnt * nfin
        else:
            active_devs[(kind, vt, g, sd)] += cnt * nfin
            active_fins += cnt * nfin
    return {
        "active_devices": len(active_devs),
        "active_fins": active_fins,
        "dummy_tiles": dummy_tiles,
        "dummy_fins": dummy_fins,
        "total_tiles": sum(mosfets.values()),
        "by_device": dict(sorted(active_devs.items())),
    }


if __name__ == "__main__":
    from verify_asap7 import verify_cell

    lib = Library(ASAP7)
    outdir = os.path.join(HERE, "gds", "comparators")
    for name, blk in [
        ("sar_miyahara_cmp", SarMiyaharaCmp()),
        ("sar_fia_cmp", SarFiaCmp()),
    ]:
        cell = lib.layout(blk)
        res = verify_cell(cell, name, outdir)
        ext = res["extract"]
        ms = _summarize_mosfets(ext["mosfets"])
        print("=" * 80)
        print(f"{name}: {res['size_um'][0]:.3f} x {res['size_um'][1]:.3f} um ({res['area_um2']:.3f} um^2)")
        print(f"  GDS         : {res['gds']}")
        print(f"  Laurent DRC : {res['drc_laurent']['count']} {res['drc_laurent']['by_rule']}")
        print(f"  Shorts/Opens: shorts={ext['shorts']} opens={ext['opens']}")
        print(f"  MOSFETs     : {ms['active_devices']} active devices ({ms['active_fins']} fins) + "
              f"{ms['dummy_tiles']} dummy tiles ({ms['dummy_fins']} fins) = {ms['total_tiles']} total tiles")
        print(f"  MOM Caps fF : {ext['mom_caps_fF']}")
        for k, fins in ms["by_device"].items():
            print(f"    {k}: {fins} fins")
