"""Every floor run of results/: tag, corner, D mean (s.e.), worst layer, clip, rows (mean D <= 0.04, worst layer >= 26.1 dB, clip <= 0.016)."""
import json, glob
for f in sorted(glob.glob(__file__.rsplit("/", 1)[0] + "/results/floor_*.json")):
    r = json.load(open(f)); p = r["params"]
    print(f"{r['tag']:26s} {r['corner']:12s} {r['nseq']}x{r['draws']} D {r['mean']:+.4f} ({r['se']:.4f}) worst {r['snr_min']:.2f} dB clip {r['clip']:.5f} {'pass' if r['rows'] else 'FAIL'} | cmp {p['sigma_cmp']*1e6:.0f} uV x{p.get('kcmp',1):.2f} smp {p.get('ssmp',0)*1e6:.0f} uV os {p['sigma_osv']*1e6:.0f} uV")
