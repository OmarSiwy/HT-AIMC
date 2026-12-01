"""Sensitivity to the silicon anchor: sigma_adc set to 0.98 LSB (Lee 2021 Fig. 5) at each view's t_iss-binding corner, 6 bit 'split', floor.evaluate at two tile seeds. -> results/noise_anchor.json"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase1"))
import floor as F
V, n, out = json.load(open(HERE / "params.json"))["views"], F.Net(1), {}
for view in V:
    q = V[view]["binding_t_iss"]
    for s in (0.5, 0.98):
        p = dict(V[view]["corners"][q]["params"], sigma_adc=s)
        ex = F.evaluate(n, view, None, 6, "split", 16, 48, 1, backend="exact")["loss"]
        r = [F.evaluate(n, view, p, 6, "split", 16, 48, k, temp=273.15 + float(q.split("/")[1])) for k in (1, 2)]
        out[f"{view} {q} sigma_adc {s}"] = dict(d=[x["loss"] - ex for x in r], snr_min=[x["snr_min"] for x in r])
        print(view, q, s, out[f"{view} {q} sigma_adc {s}"], flush=True)
json.dump(out, open(HERE / "results/noise_anchor.json", "w"), indent=1)
