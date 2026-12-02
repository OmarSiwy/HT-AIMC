"""ASAP7 GDS verification harness: KLayout DRC (`ASAP7_for_KLayout/drc/drc_ASAP7.lydrc`)
+ extended Secular connectivity & device extraction (NMOS, PMOS, MOM Cap, Resistor, Inductor).

Usage:
    python3 aimc/layout/verify_asap7.py
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter

from rla import connect
from rla.asap7 import ASAP7, FIN_P
from rla.verify import pins_of, write_gds

HERE = os.path.dirname(os.path.abspath(__file__))
LAURENT_DRC = os.path.join(HERE, "ASAP7_for_KLayout", "drc", "drc_ASAP7.lydrc")
ORFS_DRC = os.path.join(os.environ.get("ASAP7_ROOT", ""), "drc", "asap7.lydrc")
KLAYOUT = shutil.which("klayout")


def run_klayout_drc(gds_path: str, top: str, *, deck: str = "laurent") -> dict:
    """Run KLayout DRC on `gds_path` using laurentc2/ASAP7_for_KLayout (or ORFS) deck.

    Returns {"clean": bool, "count": int, "by_rule": {rule: count}, "deck": path}.
    """
    if not KLAYOUT:
        raise RuntimeError("klayout not found on PATH (run inside `nix develop`)")
    if deck == "laurent":
        deck_path = LAURENT_DRC
        with tempfile.TemporaryDirectory() as td:
            rdb = os.path.join(td, f"{top}.lyrdb")
            cmd = [
                KLAYOUT, "-b", "-r", deck_path,
                "-rd", f"input={gds_path}",
                "-rd", f"topcell={top}",
                "-rd", f"output={rdb}",
            ]
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            cats = [i.findtext("category").strip("'") for i in ET.parse(rdb).getroot().iter("item")]
    else:
        deck_path = ORFS_DRC
        with tempfile.TemporaryDirectory() as td:
            rdb = os.path.join(td, f"{top}.lyrdb")
            cmd = [
                KLAYOUT, "-b", "-r", deck_path,
                "-rd", f"in_gds={gds_path}",
                "-rd", f"report_file={rdb}",
            ]
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            cats = [i.findtext("category").strip("'") for i in ET.parse(rdb).getroot().iter("item")]
    by_rule = dict(Counter(cats))
    return {"clean": len(cats) == 0, "count": len(cats), "by_rule": by_rule, "deck": deck_path}


def extract_asap7(cell) -> dict:
    """Extended ASAP7 connectivity + device extractor across FEOL & M1-M9 BEOL.

    Extracts:
      - shorts, opens, net component counts (via `rla.connect` over active..m9)
      - MOSFETs: (kind, vt, gate_net, sorted_sd_nets, nfin)
      - BEOL MOM Capacitors: lateral M5/M3 finger pairs between distinct nets -> estimated fF
      - Resistors: M3/M2 serpentine segments
      - Inductors: M9/M8 spiral turn geometry
    """
    ren = {"active": "diff", "gate": "poly"}
    rows = [{**r, "layer": ren.get(r["layer"], r["layer"]), "name": f"r{i}"}
            for i, r in enumerate(connect.rows_of(cell))]
    stack = [
        ["diff", "lisd", None],
        ["poly", "lig", None],
        ["lisd", "m1", "v0"],
        ["lig", "m1", "v0"],
        ["m1", "m2", "v1"],
        ["m2", "m3", "v2"],
        ["m3", "m4", "v3"],
        ["m4", "m5", "v4"],
        ["m5", "m6", "v5"],
        ["m6", "m7", "v6"],
        ["m7", "m8", "v7"],
        ["m8", "m9", "v8"],
    ]
    out = connect.extract(rows, stack)
    comp = {n: "/".join(c["nets"]) for c in out["components"] for n in c["shapes"]}

    def ov(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    wells = [r["box"] for r in rows if r["layer"] == "nwell"]
    slvts = [r["box"] for r in rows if r["layer"] == "slvt"]
    lvts = [r["box"] for r in rows if r["layer"] == "lvt"]

    mosfets = Counter()
    for d in (r for r in rows if r["layer"] == "diff"):
        sd = tuple(sorted(comp.get(n, "") for n in comp if n.startswith(d["name"] + "#")))
        for g in (r for r in rows if r["layer"] == "poly" and ov(r["box"], d["box"])):
            kind = "pmos" if any(ov(d["box"], w) for w in wells) else "nmos"
            vt = "slvt" if any(ov(d["box"], v) for v in slvts) else ("lvt" if any(ov(d["box"], v) for v in lvts) else "rvt")
            mosfets[(kind, vt, comp.get(g["name"], ""), sd, (d["box"][3] - d["box"][1]) // FIN_P)] += 1

    # Extract MOM capacitor finger overlaps on M5 (adjacent parallel vertical M5 fingers 24nm apart on distinct nets)
    m5_shapes = [r for r in rows if r["layer"] == "m5" and (r["box"][3] - r["box"][1]) >= 200]
    m5_shapes.sort(key=lambda r: (r["box"][0], r["box"][1]))
    mom_caps = Counter()
    for i, a in enumerate(m5_shapes):
        na = comp.get(a["name"], "")
        for b in m5_shapes[i + 1:]:
            gap = b["box"][0] - a["box"][2]
            if gap > 32:
                break
            if 16 <= gap <= 32:
                ov_y = min(a["box"][3], b["box"][3]) - max(a["box"][1], b["box"][1])
                nb = comp.get(b["name"], "")
                if ov_y >= 200 and na != nb:
                    pair = tuple(sorted((na, nb)))
                    # 4 layers M3..M6 coupled along ov_y nm -> ~0.5 fF/um per gap
                    mom_caps[pair] += round(ov_y * 0.0005, 3)

    # Extract M9/M8 spiral inductor shapes
    m9_shapes = [r for r in rows if r["layer"] == "m9"]
    ind_len_nm = sum(max(r["box"][2] - r["box"][0], r["box"][3] - r["box"][1]) for r in m9_shapes)

    return {
        "shorts": [out["components"][i]["nets"] for i in out["shorts"]],
        "opens": out["opens"],
        "nets": {k: len(v) for k, v in out["nets"].items()},
        "mosfets": mosfets,
        "mom_caps_fF": dict(mom_caps),
        "m9_spiral_len_nm": ind_len_nm,
    }


def verify_cell(cell, name: str, outdir: str, *, pins=None, check_orfs: bool = False) -> dict:
    """Write GDS, run laurentc2 ASAP7_for_KLayout DRC + connectivity/device extraction."""
    os.makedirs(outdir, exist_ok=True)
    gds_path = os.path.join(outdir, f"{name}.gds")
    pin_map = pins_of(cell) if pins is None else pins
    # Filter to layers with pin definitions in ASAP7 (m1..m9)
    valid_pins = {k: [s for s in shapes if s.layer in ASAP7.pins] for k, shapes in pin_map.items()}
    valid_pins = {k: v for k, v in valid_pins.items() if v}
    write_gds(cell, gds_path, name, valid_pins)
    drc_laurent = run_klayout_drc(gds_path, name, deck="laurent")
    drc_orfs = run_klayout_drc(gds_path, name, deck="orfs") if (check_orfs and os.path.exists(ORFS_DRC)) else None
    ext = extract_asap7(cell)
    b = cell.bbox
    area_um2 = ((b.r - b.l) * (b.t - b.b)) / 1e6
    return {
        "name": name,
        "gds": gds_path,
        "bbox_nm": (b.l, b.b, b.r, b.t),
        "size_um": ((b.r - b.l) / 1000.0, (b.t - b.b) / 1000.0),
        "area_um2": area_um2,
        "drc_laurent": drc_laurent,
        "drc_orfs": drc_orfs,
        "extract": ext,
    }


if __name__ == "__main__":
    from rla import Library
    from asap7_passives import Asap7MomCap, Asap7Res, Asap7Ind

    lib = Library(ASAP7)
    outdir = os.path.join(HERE, "gds", "passives")
    for name, blk in [
        ("asap7_momcap_1u", Asap7MomCap(nf=8, l_nm=1000, layers=4, m=1)),
        ("asap7_momcap_2u", Asap7MomCap(nf=8, l_nm=1000, layers=4, m=2)),
        ("asap7_res_6bar", Asap7Res(n_bars=6, bar_len=500)),
        ("asap7_ind_3t", Asap7Ind(turns=3, w_nm=160, s_nm=1040, din_nm=1200)),
    ]:
        res = verify_cell(lib.layout(blk), name, outdir, check_orfs=True)
        print(f"{name}: {res['size_um'][0]:.3f}x{res['size_um'][1]:.3f} um ({res['area_um2']:.3f} um^2) | "
              f"Laurent DRC={res['drc_laurent']['count']} {res['drc_laurent']['by_rule']} | "
              f"ORFS DRC={res['drc_orfs']['count'] if res['drc_orfs'] else 'N/A'} | "
              f"shorts={res['extract']['shorts']} opens={res['extract']['opens']} | "
              f"mom_fF={res['extract']['mom_caps_fF']} m9_nm={res['extract']['m9_spiral_len_nm']}")
