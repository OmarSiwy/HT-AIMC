"""Writes record.md (tables read from params.json and results/; text typed). python3 mkrecord.py"""
import json, glob
from pathlib import Path
HERE = Path(__file__).resolve().parent
p = json.loads((HERE / "params.json").read_text())
V, VB = p["views"], p["views_B"]
res = lambda view, c, pre="": json.loads((HERE / "results" / f"{view}.{pre}{c.replace('/', '_')}.json").read_text())["bits"]
C = ("tt/27/1.8", "ss/-40/1.62", "sf/125/1.62")
def row(view, tag, c):
    d = VB if tag == "B" else V
    W = d[view]
    b = res(view, c, "B_" if tag == "B" else "")["6"]["best"]
    inc, bare = W["inclusive_area"]["total_mm2_256x256"], W["area_um2"]["tile_um2"] * W["area_um2"]["tiles_for_256x256"] / 1e6
    t4, t8 = (res(view, c, "B_" if tag == "B" else "")[k]["best"] for k in ("4", "8"))
    n = {"a05_cap_sram": "a05", "n07_cap_bp_pipe": "n07", "c01_tall_seg": "c01", "c04_lora_border": "c04"}[view]
    return (f"| {n} {tag} | {c} | {b['d_loss']:.4f} | {b['snr_min']:.1f} | {b['t_iss']*1e9:.2f} | {b['passes']} | {b['tops']:.2f} | {bare:.1f} | {b['tops']/bare:.2f} | {inc:.1f} | "
            f"{b['tops']/inc:.2f} | {100*b['tops']/inc:.0f} | {b['tops_w']:.1f} | {t4['d_loss']:.3f}/{t4['passes']} | {t8['d_loss']:.3f}/{t8['passes']} |")
tab = ["| design | corner | D 6b | worst SNR dB | t_iss ns | passes | A: TOPS at 256x256 | bare mm2 | TOPS/bare mm2 | incl. mm2 | TOPS/incl mm2 | B: TOPS in 100 mm2 | TOPS/W (no ref power) | D/passes 4 b | 8 b |",
       "|" + "---|" * 15]
for v, tag in (("a05_cap_sram", "A"), ("n07_cap_bp_pipe", "A"), ("c01_tall_seg", "A"), ("c04_lora_border", "A"), ("c01_tall_seg", "B"), ("c04_lora_border", "B")):
    tab += [row(v, tag, c) for c in C]
fin = []
for v, tag in (("c01_tall_seg", "A"), ("c04_lora_border", "A"), ("n07_cap_bp_pipe", "A"), ("a05_cap_sram", "A"), ("c01_tall_seg", "B"), ("c04_lora_border", "B")):
    f = json.loads((HERE / "results" / f"final_{v}.{'B_' if tag == 'B' else ''}sf_125_1.62.json").read_text())
    fin.append(f"{v[:3]} {tag}: D {f['mean']:+.4f} +- {f['se']:.4f} (bar 0.05 {f['verdict_bar_0p05']}, gate 0.04 {f['verdict_gate_0p04']}), lowest worst-layer SNR {min(f['snr_min_draws']):.1f} dB")
nr128 = json.loads((HERE / "results" / "final_c01_tall_seg.c01_nr128.sf_125_1.62.json").read_text())
fin.append(f"c01 nr128 (MIM, huge comparator): D {nr128['mean']:+.4f} +- {nr128['se']:.4f}, bar 0.05 {nr128['verdict_bar_0p05']}, gate 0.04 {nr128['verdict_gate_0p04']}, lowest worst-layer SNR {min(nr128['snr_min_draws']):.1f} dB")
v = json.loads((HERE / "results" / "variants.json").read_text())
vt = ["| variant (sf/125/1.62 and tt; 48 sequences, 2 tile seeds; t_iss at the worst corner; bare mm2 without inclusive overhead) | D sf125 | worst SNR dB | D tt | SNR tt | t_iss ns | bare mm2 |", "|---|---|---|---|---|---|---|"]
def enc(x): return x.get("split") or x.get("None")
for k, x in v.items():
    q, t = enc(x["floor"]["sf/125/1.62"]), enc(x["floor"]["tt/27/1.8"])
    vt.append(f"| {k} | {q['d_loss']:.4f} | {q['snr_min']:.1f} | {t['d_loss']:.4f} | {t['snr_min']:.1f} | {x['t_iss_worst_ns']:.2f} | {x['area_mm2']:.1f} |")
open("/dev/null").close()
txt = (HERE / "record_head.md").read_text()
txt = txt.replace("@@TABLE@@", "\n".join(tab)).replace("@@FINAL@@", "\n".join("- " + s for s in fin)).replace("@@VARS@@", "\n".join(vt))
(HERE / "record.md").write_text(txt)
print(len(txt.splitlines()), "lines")
