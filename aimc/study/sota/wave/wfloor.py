"""c01 with H segments of 64 rows summed in the analog domain before one conversion, measured by study/phase1/floor.py (imported, not edited).
floor.py takes a tile object (evaluate(tile_obj=...)); Tile below is a numpy re-statement of arch/c01_tall_seg.va for one block of 64 H rows x 4 columns:
every 64-row segment has its own line (unit mismatch, row-pair mismatch, line-capacitance error, kT/C), then
  v = sum_s (1 + g_s) v_s + off_s + noise_s      mode 'sum' (differential pair, two-pair comparator, or a chain of unity-gain stages)
  v = mean_s v_s                                 mode 'avg' (charge sharing = a taller column)
and ONE 8-bit conversion on the block's own range (floor.py's calibrate with NR = 64 H, rounded up to a power of two as c01 is run).
Keys beyond the view's own parameters: H, mode, dummy (1: a dummy line's kT/C is in the conversion, as in c01; 0: the reference is another signal line),
gsys (gain of segment s relative to the last, systematic: list), sg (sigma of a random gain error per segment and column), soff (V, sigma of an offset per segment and column),
sn (V rms added per segment by its summing stage), kcmp (comparator noise multiplier: sqrt 2 for two input pairs), att (every segment scaled: 0.5 = two 128-row lines),
ssmp (V rms, the kT/C that the opening samplers leave on the converter nodes: NOT in the view; from results/smpn.json),
rep (1: a layer with fewer rows than the block is written again into the idle segments, with its own mismatch, so its copies add: a mapping choice, 11 of the 13 layers have 64 rows),
gate (1: H = 4 two-pair converter runs on one core and two samplers when two segments are idle),
ktoff (1: no line kT/C), nl (1/V: capacitor voltage coefficient on each line's excursion).
seg (rows per line, default 64: the block of one conversion is H lines of seg rows; c_tp is recomputed for the shorter line on the command line).
Command line, kit-free sweeps: n=N (all white noise of one conversion, N product units = N x v_unit of a 64-row line; sets ktoff), osu=N (offset per conversion in the same units).
Command-line only: cmp=hn40|huge (c01's comparator and its simulated noise, c01_ref.json), nodes=N (sampled converter nodes: ssmp = sqrt(N) x the simulated value of one, scaled to the capacitor ch),
ch=F (CDAC per side instead of c01's 50 fF: its kT/C, and its load on the line through c_tp).
H = 1 with no extra key is c01; `check` compares it with the compiled view (the floor's own tile) on the same draws.
usage: wfloor.py TAG CORNER [NSEQ DRAWS] key=value ...   -> results/floor_<tag>_<corner>[_<nseq>x<draws>].json
       wfloor.py check CORNER [NSEQ]"""
import json, math, statistics as st, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "phase1"))
import floor as F
K = 1.380649e-23
VIEW = "c01_tall_seg"
BASE = json.load(open(HERE / "c01_ref.json"))             # copies of topology/results/c01/final_*: parameters and results of c01 per corner (hashes in the file)


class Tile:
    dflt = {}
    def __init__(self, nr, seg=64):
        self.NR, self.NC, self.stat, self.seg = nr, 4, np.zeros(4), seg                       # seg = rows per line (c01: 64); the block of nr rows is nr / seg lines on one converter
    def reset(self, seed, temp=300.15, ylsb=1.0, vdd=1.8, w=None, params=None):
        p = self.p = dict(sigma_cp=0.05, sigma_cd=0.002, dac_inl=0.002, nbit=8, H=1, mode="sum", dummy=1, gsys=None, sg=0.0, soff=0.0, sn=0.0, kcmp=1.0, att=1.0, ssmp=0.0, rep=0, gate=0, ktoff=0, nl=0.0)   # the view's typed defaults, then mine
        p.update(params or {})
        r = np.random.default_rng(seed)
        g = self.seg
        H = self.H = int(p["H"]); assert self.NR == g * H
        m = np.asarray(w).reshape(self.NR, self.NC)
        emp = [not np.any(m[g * s:g * s + g]) for s in range(H)]
        k = next((j for j in (1, 2) if j < H and H % j == 0 and all(emp[j:])), H) if p["rep"] else H      # rep: a layer narrower than the block is written again into the idle segments
        self.src, self.R = [s % k for s in range(H)], H // k
        m = np.concatenate([m[g * q:g * q + g] for q in self.src])
        self.idle = [not np.any(m[g * q:g * q + g]) for q in range(H)]
        self.kc, self.ss = p["kcmp"], p["ssmp"]
        if p["gate"] and H == 4 and all(emp[2:]) and self.R == 1:                                          # gate: two-pair converter with its second core and samplers off when two segments are idle
            self.kc, self.ss = 1.0, p["ssmp"] / math.sqrt(2)
        cw = np.abs(m) + p["sigma_cu"] * np.sqrt(np.abs(m)) * r.standard_normal(m.shape)
        cd = 1 + p["sigma_cd"] * r.standard_normal((self.NR, 1))
        self.P, self.Nn, self.cd = cw * (m > 0), cw * (m < 0), cd
        cl = self.cl = g * (7 * p["c_u"] + p["c_tp"])
        self.gl = p["v_ref"] * p["c_u"] / (cl + g * p["c_tp"] * p["sigma_cp"] * r.standard_normal((H, 1, self.NC)))       # volts per unit of q, per segment line
        self.os = p["sigma_osv"] * r.standard_normal((1, self.NC))
        gs = np.ones(H) if p["gsys"] is None else np.asarray(p["gsys"], float)
        self.g = gs[:, None, None] * (1 + p["sg"] * r.standard_normal((H, 1, self.NC)))
        self.so = p["soff"] * r.standard_normal((H, 1, self.NC))
        self.kt = 0.0 if p["ktoff"] else math.sqrt(K * temp / cl)
        self.vu = p["v_ref"] * p["c_u"] / (8 * cl) * (1.0 / H if p["mode"] == "avg" else p["att"]) * self.R
        self.yl, self.amax, self.stat = ylsb, 2 ** (int(p["nbit"]) - 1) - 1, np.zeros(4)
    def reseed(self, sd):
        self.r = np.random.default_rng(sd)
    def run(self, x, tbase=1e-9):
        p, r, H = self.p, self.r, self.H
        V = len(x); v = np.zeros((V, self.NC))
        g = self.seg
        xb = np.ascontiguousarray(np.asarray(x).reshape(V, H, g).transpose(1, 0, 2))      # one contiguous block per segment (a 256-column pass over the data was 4 x slower)
        for s in range(H):
            sl = slice(g * s, g * s + g)
            if self.idle[s]:                                                   # no weight in this segment: no charge, only its noise (same random draws as before)
                q = np.zeros((V, self.NC))
            else:
                xs = xb[self.src[s]] - 8
                f = np.abs(xs) / 8.0
                xm = f + 4 * p["dac_inl"] * f * (1 - f)
                ap, an = xm * (xs > 0), xm * (xs < 0)
                q = ap @ self.P[sl] - (ap * self.cd[sl].T) @ self.Nn[sl] - (an * self.cd[sl].T) @ self.P[sl] + an @ self.Nn[sl]
            vs = self.gl[s] * q + self.kt * r.standard_normal(q.shape)
            if p["nl"]:                                                        # capacitor voltage coefficient on the line's own excursion; a line that carries the negated sum bends the other way
                vs = vs * (1 + (-1 if (s % 2 and not p["dummy"]) else 1) * p["nl"] * vs)
            if p["mode"] == "avg":
                v += vs / H
            else:
                v += p["att"] * self.g[s] * vs + self.so[s] + p["sn"] * r.standard_normal(q.shape)
        vd = (self.kt / (math.sqrt(H) if p["mode"] == "avg" else 1.0)) * r.standard_normal(v.shape) * p["dummy"]
        u = (v - vd + self.os + math.hypot(self.kc * p["sigma_cmp"], self.ss) * r.standard_normal(v.shape)) / (self.vu * self.yl)
        code = np.clip(np.floor(u + 0.5), -self.amax - 1, self.amax).astype(np.int32)
        t = max(p["t_dac"] + p["t_sh"], p["nbit"] * p["t_bit"] / p["n_il"])
        self.stat[0] += V * t; self.stat[3] = max(self.stat[3], t)
        return code


BITS = [8]
def pow2(F_):
    orig = F_.Layer.calibrate
    def cal(self, xc):
        orig(self, xc)
        self.tiles = [2.0 ** np.ceil(np.log2(y * 2 ** (8 - BITS[0]))) for y in self.tiles]         # bits < 8: the same +-4 sigma range on fewer codes (as c01m.py does)
    F_.Layer.calibrate = cal


def run(prm, corner, nseq=192, draws=4, compiled=False):
    H, seg = int(prm.get("H", 1)), int(prm.get("seg", 64)); nr = seg * H
    n, d, clip, mins, yl = F.Net(1), [], [], [], []
    for k in range(draws):
        n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
        ex = F.evaluate(n, VIEW, None, 6, None, nr, nseq, 1, backend="exact")["loss"]
        r = F.evaluate(n, VIEW, prm, 6, None, nr, nseq, 1 + k, temp=273.15 + float(corner.split("/")[1]), tile_obj=None if compiled else Tile(nr, seg))
        d.append(r["loss"] - ex); clip.append(r["clip"]); mins.append(r["snr_min"]); yl.append(r["snr_layers"])
    se = st.stdev(d) / draws ** 0.5 if draws > 1 else None
    v = None if se is None else "PASS" if st.mean(d) + 2.353 * se <= 0.04 else "FAIL" if st.mean(d) - 2.353 * se > 0.04 else "UNRESOLVED"
    return dict(corner=corner, nseq=nseq, draws=draws, params=prm, d=d, mean=st.mean(d), se=se, snr_min_layers=mins, snr_min=min(mins), clip=st.mean(clip), verdict_004=v, snr_layers=yl,
                rows=bool(st.mean(d) <= 0.04 and st.mean(clip) <= 0.016 and min(mins) >= 26.1))


if __name__ == "__main__":
    pow2(F)
    tag, corner = sys.argv[1:3]
    a = sys.argv[3:]
    nums = [x for x in a if "=" not in x]
    nseq, draws = (int(nums[0]), int(nums[1])) if len(nums) > 1 else (int(nums[0]), 1) if nums else (192, 4)
    kv = dict(x.split("=") for x in a if "=" in x)
    SMP0 = json.load(open(HERE / "results/smpn.json"))[0]
    base = dict(BASE["corners"][corner][kv.pop("cmp", "hn40")]["params"])
    if tag == "check":                                                        # H = 1, numpy against the compiled view, same draws
        for name, c in (("numpy", False), ("compiled", True)):
            p = {k: x for k, x in base.items() if c is False or k in ("c_u", "sigma_cu", "t_bit", "vdd_nom", "c_tp", "c_row", "v_ref", "sigma_cmp", "sigma_osv", "n_il", "t_dac", "t_sh", "t_add", "e_dac", "e_cmp")}
            r = run(p, corner, nseq, draws, compiled=c)
            print(f"check {corner} {nseq}x{draws} {name:8s} D {r['mean']:+.4f} worst layer {r['snr_min']:.2f} dB clip {r['clip']:.5f}", flush=True)
        sys.exit()
    seg = int(kv.get("seg", 64)); base["seg"] = seg
    if seg != 64:                                                             # shorter line: the fixed load (CDAC, comparator gate, eight sampler junctions, reset switch scaled with the line) is spread over fewer rows
        cjp = json.load(open(HERE.parents[2] / "flow/kit/sky130A/card.json"))["switch"]["pfet_01v8_hvt"]["caps"]["0"]["c_drain_fixed_w"]
        fixed = lambda g_: SMP0["c_hold_F"] + 8 * 5 * cjp + 160 * g_ / 64 * cjp
        base["c_tp"] = base["c_tp"] - fixed(64) / 64 + fixed(seg) / seg
    kv.pop("seg", None)
    if "n" in kv:                                                             # kit-free form: ALL white noise of one conversion as n product units (volts / v_unit of a 64-row line), no line kT/C, offset osu units
        vu0 = base["v_ref"] * base["c_u"] / (8 * seg * (7 * base["c_u"] + base["c_tp"]))
        base.update(sigma_cmp=float(kv.pop("n")) * vu0, sigma_osv=float(kv.pop("osu", 0)) * vu0, ktoff=1)
    nodes, ch = float(kv.pop("nodes", 0)), float(kv.pop("ch", 50e-15))
    if "nbit" in kv:
        BITS[0] = int(kv["nbit"])
    for k, val in kv.items():
        base[k] = val if k == "mode" else [float(y) for y in val.split(",")] if k == "gsys" else float(val)
    T = 273.15 + float(corner.split("/")[1])
    if ch != 50e-15:
        base["c_tp"] += (ch - 50e-15) / 64 / (2 if base.get("att", 1.0) == 0.5 else 1)       # the larger CDAC hangs on the line (a 128-row line carries it over twice the rows)
    if nodes:
        S = {r["corner"]: r for r in json.load(open(HERE / "results/smpn.json"))}[corner]
        cl = seg * (7 * base["c_u"] + base["c_tp"]) * (2 if base.get("att", 1.0) == 0.5 else 1)
        chn = ch + S["c_hold_F"] - 50e-15
        ana = lambda cL, c: math.sqrt(K * T * cL / (c * (cL + c)))
        base["ssmp"] = math.sqrt(nodes) * S["sigma_noise_V"] / S["analytic_V"] * ana(cl - chn, chn)
    r = run(base, corner, nseq, draws); r["tag"] = tag
    sfx = "" if (nseq, draws) == (192, 4) else f"_{nseq}x{draws}"
    json.dump(r, open(HERE / f"results/floor_{tag}_{corner.replace('/', '_')}{sfx}.json", "w"), indent=1)
    print(f"{tag:14s} {corner:12s} {nseq}x{draws} D {r['mean']:+.4f} ({'-' if r['se'] is None else round(r['se'], 4)}) worst layer {r['snr_min']:.2f} dB ({' '.join('%.1f' % x for x in r['snr_min_layers'])}) clip {r['clip']:.5f} rows {r['rows']}", flush=True)
