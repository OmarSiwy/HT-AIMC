"""Interdigitated metal capacitor per layer from the ASAP7 stack, 2-D field solution of one layer's comb (alternating +/- lines at minimum pitch), conducting planes of the two neighbouring layers at their mean potential (crossing combs). -> metal.json
Geometry: width = space = half the pitch (DRM rev. 1p7 of 2020-12-07: M1-M3 18/18 Table 3.12.1, M4-M5 24/24 Table 3.14.1, M6-M7 32/32 Table 3.16.1, M8-M9 40/40 Table 3.18.1; pitches 36/48/64/80 nm also in Clark 2016 Table 1). Metal and via height 2 x width (Clark 2016 sec. 4.4, aspect ratio 2:1).
ASSUMED: relative permittivity 2.7 between and above lines (the kit gives none; the paper says only that the extraction models account for it; sweep 2.4 to 3.3), no cap layer, 85 % usable area (line ends, vias, density breaks). Only intra-layer + to-neighbour charge is counted."""
import json, os, numpy as np
from scipy.sparse import lil_matrix; from scipy.sparse.linalg import spsolve
E0 = 8.854187817e-12
def comb(w_nm, k, h=1.0):
    """differential capacitance of one layer, F per m2 of plan area. Cell: half line + space + half line (one half pitch each side), mirror planes at x = 0 and x = p. via gap above and below 2w, neighbours at 0 V; lines at +1 and -1."""
    p, t, gap = 2*w_nm, 2*w_nm, 2*w_nm; nx, ny = int(p/h)+1, int((t+2*gap)/h)+1; X, Y = np.arange(nx)*h, np.arange(ny)*h-gap
    V = np.full((ny, nx), np.nan); V[0] = V[-1] = 0.0; L = (Y >= 0) & (Y <= t)
    V[np.ix_(L, X <= w_nm/2)] = 1.0; V[np.ix_(L, X >= p-w_nm/2)] = -1.0
    idx = np.full(V.shape, -1); fr = np.isnan(V); idx[fr] = np.arange(fr.sum()); n = fr.sum(); A = lil_matrix((n, n)); b = np.zeros(n)
    for j, i in zip(*np.where(fr)):
        r = idx[j, i]; A[r, r] = 4
        for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            jj, ii = j+dj, i+di; ii = -ii if ii < 0 else (2*(nx-1)-ii if ii > nx-1 else ii)
            if fr[jj, ii]: A[r, idx[jj, ii]] -= 1
            else: b[r] += V[jj, ii]
    V[fr] = spsolve(A.tocsr(), b)
    ex = np.diff(V, axis=1); ey = np.diff(V, axis=0); wx = np.ones(ny); wx[[0, -1]] = .5; wy = np.ones(nx); wy[[0, -1]] = .5
    tot = float((ex**2*wx[:, None]).sum()+(ey**2*wy[None, :]).sum())                  # integral of |grad V|^2 over one period/2 in nm units
    U = 0.5*E0*k*tot                                                                 # J per m of line length for half a period
    C = 2*U/2.0**2                                                                   # energy of +-1 V = C (2 V)^2 / 2, per half period per metre
    return C/(p*1e-9)
if __name__ == '__main__':
    R = {}
    for nm, w in (('M1-M3', 18), ('M4-M5', 24), ('M6-M7', 32), ('M8-M9', 40)):
        a = comb(w, 2.7)*1e3; a2 = comb(w, 2.7, 0.5)*1e3 if w == 18 else None; plate = E0*2.7*(2*w)/w/(2*w*1e-9)*1e3; R[nm] = dict(width_nm=w, fF_um2=a, half_grid_check=a2, lateral_only=plate, k_lo=a*2.4/2.7, k_hi=a*3.3/2.7); print(nm, {k: v if v is None else round(v, 3) for k, v in R[nm].items()})
    json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'metal.json'), 'w'), indent=1)
    assert abs(R['M1-M3']['half_grid_check']/R['M1-M3']['fF_um2']-1) < .05
