"""Which parameter of n01 costs what in the floor: one floor.evaluate per (variant, mapping), 6 bit, NSEQ sequences, tile seed 1.
usage: diag.py OUT.json NSEQ CORNER name=k:v+k:v ...   (variant 'base' = the corner's parameters of params.json; 'ideal' = --ideal build)
Parameters are read from the scratch COPY of charge_pipe/params.json (sha in record.md), never written."""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase1"))
import floor as F
CP = Path("/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad/p2_topology/cp_copy")
out, nseq, corner = sys.argv[1], int(sys.argv[2]), sys.argv[3]
base = json.load(open(CP / "params.json"))["views"]["n01_ascpa"]["corners"][corner]["params"]
temp = 273.15 + float(corner.split("/")[1])
n, res = F.Net(1), {}
ex = {e: F.evaluate(n, "n01_ascpa", None, 6, e, 16, nseq, 1, backend="exact")["loss"] for e in ("off", "split")}
for spec in sys.argv[4:]:
    name, _, kv = spec.partition("=")
    p = dict(base, **{k: float(v) for k, v in (x.split(":") for x in kv.split("+") if x)})
    for enc in ("off", "split"):
        t0 = time.time()
        r = F.evaluate(n, "n01_ascpa", None if name == "ideal" else p, 6, enc, 16, nseq, 1, ideal=name == "ideal", temp=temp)
        res[f"{name}|{enc}"] = dict(d=r["loss"] - ex[enc], snr_min=r["snr_min"], snr_pool=r["snr_pool"], clip=r["clip"], snr_layers=r["snr_layers"], passes=r["passes"], t_iss=r["t_iss_max"], e_op=r["e_op_tile"], params=None if name == "ideal" else p)
        print(f"{name:28s} {enc:5s} D {r['loss'] - ex[enc]:+.4f} worst layer {r['snr_min']:5.1f} dB pool {r['snr_pool']:5.1f} clip {r['clip']:.4f} t_iss {r['t_iss_max'] * 1e12:.0f} ps  ({time.time() - t0:.0f} s)", flush=True)
        json.dump(res, open(out, "w"), indent=1)
