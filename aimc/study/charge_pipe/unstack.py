"""TOPS/mm2 at tt of the chosen n01 points if the MIM plates could not lie over the logic (cell and converter): logic area added beside the plates. usage: GEOM_NR=.. N01_LSB=4 python3 unstack.py"""
import json, derive as D, geom as G, area2 as A
n, k = (6, 3) if G.NR == 32 else (6, 4)
r = D.design("n01_ascpa")["R"][D.TT0]
it = A.items("n01_ascpa", n, r["t_bit"], k)
base = sum(v for _, v in it.values())
L = D.LIBA; W = G.DES["n01"]["wbits"]
logic = (4 * L["dlxtp_1"] + 8 * len(W) * L["nand2_1"] + 4 * len(W) * L["nand2_1"] + 2 * G.drv_width("n01") * L["inv_16"] / G.INV16_W) / 0.70
act = (8 * (2 * L["dfxtp_1"] + 2 * L["nand2_1"] + 2 * L["inv_1"]) + 6 * L["dlxtp_1"]) / 0.70
ad = 1.15 * 1.03 * (G.NR * 4 * logic + 4 * n * act)
ninst = 1024 * 16 // G.NR
t = max(r["t_hop"], r["t_ch"] / n, A.cc_stage("NB%d_SH0" % (256 // G.NR), D.TT0) / k)
f = lambda a: 131.072 / (4 * t * 1e9) / (a * ninst / 1e6)
print("NR", G.NR, "t_iss %.3f ns, tile %.0f -> %.0f um2 unstacked; TOPS/mm2 tt %.3f -> %.3f; %.0f mm2" % (t * 1e9, base, base + ad, f(base), f(base + ad), (base + ad) * ninst / 1e6))
