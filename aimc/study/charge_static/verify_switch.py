"""Simulate the switch settling at the widths and loads derive.py chose (not the W, C it scaled from) and compare. Writes results/verify_switch.json.
  SCRATCH_CMP=... nix develop -c python3 verify_switch.py"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]
sys.path.insert(0, str(HERE))
import cmp_deck as K
import derive as D
P = json.loads((HERE / "params.json").read_text())
out = {}
for view in ("c01_tall_seg", "c04_lora_border", "n07_cap_bp_pipe"):
    w = P["views"][view]["widths"]
    D.CHOICE.update(w)
    n = P["views"][view]["n_il"]
    per_row, c_row, c_line, fixed = D.line_caps(view, n)
    cu = D.unit_c(view)
    c_rw = D.ncol(view) * (c_row + 7 * cu) + 8 * D.CHOICE["w_dac"] * D.CJ
    c_cell = 4 * cu + 2 * D.CHOICE["w_cell"] * D.CJ
    for c, T, v in (("ss", -40, 1.62), ("fs", 125, 1.62), ("tt", 27, 1.8), ("sf", 125, 1.62)):
        for kind, W, C in (("row", D.CHOICE["w_dac"], c_rw), ("cell", D.CHOICE["w_cell"], c_cell)):
            pred = D.t_switch(kind, c, T, v, C, W)
            sim = K.settle(f"ver_{view}_{kind}_{c}_{T}_{v}", corner=c, temp=T, vdd=v, w=W, c=f"{C:.5g}", frac=D.CHOICE["frac_top"])
            out[f"{view}/{kind}/{c}/{T}/{v}"] = dict(W_um=W, C_F=C, pred_s=pred, sim_s=sim, err=pred / sim - 1 if sim else None)
            print(view, kind, c, T, v, f"W {W} C {C*1e15:.0f} fF pred {pred*1e12:.0f} sim {sim*1e12 if sim else None}", flush=True)
(HERE / "results" / "verify_switch.json").write_text(json.dumps(out, indent=1))
assert all(x["err"] > -0.05 for x in out.values()), "a prediction is more than 5 % faster than the simulation at the size used"
print("ok: worst", min(x["err"] for x in out.values()), "to", max(x["err"] for x in out.values()))
