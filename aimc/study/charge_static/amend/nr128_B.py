import sys; sys.path.insert(0, "/home/omare/Documents/Projects/Research/HT-AIMC/aimc/study/charge_static")
sys.argv = ["x"]
import derive as D, json
res = {}
for cmp_ in ("huge", "big"):
    for nr in (64, 128, 32):
        for n in (8,):
            ov = dict(cmp={**D.CHOICE["cmp"], "c01_tall_seg": cmp_}, nr={**D.CHOICE["nr"], "c01_tall_seg": nr})
            V = D.build("c01_tall_seg", ov, n_force=n)
            t = V["corners"][V["binding_corner_t_iss"]]["info"]["t_iss_s"]
            tops = 65.536 / (t * 1e9)
            inc = V["inclusive_area"]["total_mm2_256x256"]
            res[f"{cmp_}/nr{nr}/n{n}"] = dict(t_iss_ns=t * 1e9, TOPS_A=tops, inclusive_mm2=inc, B_TOPS_in_100mm2=100 * tops / inc, bare_mm2=V["area_um2"]["tile_um2"] * V["area_um2"]["tiles_for_256x256"] / 1e6)
print(json.dumps(res, indent=1))
