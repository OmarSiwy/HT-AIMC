"""6 bit, tile seeds 1 and 2, every process corner at 125 C / 1.62 V plus cold 1.62: is the corner with the largest sigma_cmp/LSB really the worst? nix develop -c python3 hot_corners.py"""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import eval_run as E
HERE = Path(__file__).resolve().parent
jobs = [(v, f"{c}/{T}/1.62") for v in ("c01_tall_seg", "c04_lora_border", "n07_cap_bp_pipe", "a05_cap_sram") for c in ("tt", "ss", "ff", "sf", "fs") for T in (125,)]
out = {}
with ThreadPoolExecutor(3) as ex:
    for (v, c), r in zip(jobs, ex.map(lambda a: E.job(*a, bits="6", tag="hot_" + a[1].replace("/", "_")), jobs)):
        b = json.loads((HERE / "results" / f"{v}.hot_{c.replace('/', '_')}.json").read_text())["bits"]["6"]["best"]
        out[f"{v} {c}"] = {k: b[k] for k in ("enc", "d_loss", "snr_min", "clip", "passes", "t_iss", "tops", "pass")}
        print(v, c, r[2], round(b["d_loss"], 4), round(b["snr_min"], 2), flush=True)
(HERE / "results" / "hot_corners.json").write_text(json.dumps(out, indent=1))
