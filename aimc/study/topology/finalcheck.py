"""Copy of study/phase1/finalcheck.py (through charge_pipe/finalcheck.py): this directory's parameter set at one corner and mapping, the corner's temperature, and the lowest layer SNR of each draw.
usage: finalcheck.py SET CORNER ENC [NSEQ DRAWS]  -> results/final_<set>_<corner>_<enc>[_<nseq>x<draws>].json      (SET 'cp' = charge_pipe's reported parameters, scratch copy)
192 sequences and 4 draws (token seeds 11..14, tile seeds 1..4) is the deciding procedure; fewer is a screen and is named so in the file."""
import json, statistics as st, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase1"))
import floor as F
name, corner, enc = sys.argv[1:4]
nseq, draws = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (192, 4)
view = "n01_ascpa"
if name == "cp":
    prm = json.load(open("/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad/p2_topology/cp_copy/params.json"))["views"][view]["corners"][corner]["params"]
else:
    prm = json.load(open(HERE / "params.json"))["sets"][name]["corners"][corner][enc]["params"]
n, d, snr, clip, mins, ti, eo = F.Net(1), [], [], [], [], [], []
for k in range(draws):
    n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
    ex = F.evaluate(n, view, None, 6, enc, F.native_nr(view), nseq, 1, backend='exact')['loss']
    r = F.evaluate(n, view, prm, 6, enc, F.native_nr(view), nseq, 1 + k, temp=273.15 + float(corner.split("/")[1]))
    d.append(r['loss'] - ex); snr.append(r['snr_pool']); clip.append(r['clip']); mins.append(r['snr_min']); ti.append(r['t_iss_max']); eo.append(r['e_op_tile'])
se = st.stdev(d) / draws ** 0.5 if draws > 1 else None
v = lambda bar: None if se is None else 'PASS' if st.mean(d) + 2.353 * se <= bar else 'FAIL' if st.mean(d) - 2.353 * se > bar else 'UNRESOLVED'
res = dict(set=name, view=view, corner=corner, enc=enc, params=prm, nseq=nseq, draws=draws, d=d, mean=st.mean(d), se=se, snr_pool=st.mean(snr), snr_min_layers=mins, clip=st.mean(clip), t_iss=max(ti),
           e_op=st.mean(eo), verdict_005=v(0.05), verdict_004=v(0.04), **F.cost(max(ti), st.mean(eo), r['passes'], F.native_nr(view)), passes=r['passes'])
res["all_rows"] = bool(res["verdict_004"] == "PASS" and res["clip"] <= 0.016 and min(mins) >= 26.1) if draws == 4 and nseq == 192 else None
sfx = "" if (nseq, draws) == (192, 4) else f"_{nseq}x{draws}"
json.dump(res, open(HERE / f"results/final_{name}_{corner.replace('/', '_')}_{enc}{sfx}.json", "w"), indent=1)
print(f"{name:10s} {corner:12s} {enc:5s} {nseq}x{draws} D {res['mean']:+.4f} ({se if se is None else round(se, 4)}) worst layer {min(mins):.1f} dB clip {res['clip']:.4f} t_iss {res['t_iss'] * 1e12:.0f} ps TOPS {res['tops']:.1f} TOPS/W {res['tops_w']:.2f} rows {res['all_rows']}", flush=True)
