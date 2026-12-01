"""sigma_adc x {1.5, 2} on n01 with the fixed LSB, at ss/125/1.62: 48 sequences, 2 tile seeds. usage: noise2.py NR FACTOR -> appended to results/noise2.jsonl"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase1"))
import floor as F
nr, k = int(sys.argv[1]), float(sys.argv[2])
P = dict(json.load(open(HERE / f"params{'' if nr == 16 else f'_nr{nr}'}_lsb4.json"))["views"]["n01_ascpa"]["corners"]["ss/125/1.62"]["params"])
P["sigma_adc"] *= k
o = F.Layer.calibrate
def cal(self, xc):
    o(self, xc); self.tiles = [np.full_like(np.asarray(t), 4.0) for t in self.tiles]
F.Layer.calibrate = cal
n = F.Net(1); ex = F.evaluate(n, "n01_ascpa", None, 6, "split", nr, 48, 1, backend="exact")["loss"]
r = [F.evaluate(n, "n01_ascpa", P, 6, "split", nr, 48, s, temp=398.15) for s in (1, 2)]
res = dict(nr=nr, factor=k, sigma_adc=P["sigma_adc"], d=[x["loss"] - ex for x in r], snr_min=[x["snr_min"] for x in r])
open(HERE / "results/noise2.jsonl", "a").write(json.dumps(res) + "\n"); print(res, flush=True)
