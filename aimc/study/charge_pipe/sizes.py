"""Device size set of the hop, applied to geom.DES without touching geom.py: GEOM_SIZE = 1 (the delivered sizes) or 2 (in-cell drivers, line reset and sample switch x2)."""
import os
import geom as G
K = int(os.environ.get("GEOM_SIZE", 1))
if K != 1:
    for d in G.DES.values():
        for w in ("wn", "wp", "w_rst", "w_sw"):
            d[w] *= K
    G.SFX += f"_x{K}"
