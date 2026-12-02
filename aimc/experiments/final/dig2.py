"""Digital top bit, smaller/faster: digit-serial x (wx = 6, 3, 2 bits per cycle -> 1, 2, 3 cycles per vector), RVT / LVT / SLVT, TT and SS(0.63 V, 100 C) timing. Uses combos/digital_msb/dig.py unchanged; own functional check for wx < 6 (signed slice, the only one that differs in the tree). -> dig2.json
Area: cells + input registers; a digit-serial column needs one shift-accumulate per slice, one FA and two flops per output bit, [assumed] added as 14 x (FA 0.204 + 2 x 0.2916) um2 per column and copy, spread over the rows."""
import json, os, random, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'combos', 'digital_msb')); sys.argv = ['x']; import dig
D = '/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad/combo_digital_msb/lib'
def check(nt, outb, N, bits, W, wx, trials=4):
    """exact signed sum mod 2^W for a slice of wx bits read as a signed wx-bit number (the top slice of the word; lower, unsigned slices use the same tree with other constants)"""
    rng = random.Random(1); M = (1 << 64)-1; hr = 1 << (wx-1)
    for t in range(trials):
        xs = [[rng.choice((-hr, hr-1)) if t == 2 else rng.randint(-hr, hr-1) for _ in range(64)] for _ in range(N)]; m = [rng.choice((-7, 7)) if t == 2 else rng.randint(-7, 7) for _ in range(N)]; vec = {}; const = 0
        for r in range(N):
            for j in range(wx): vec[f'x{r}_{j}'] = sum(((xs[r][v] >> j) & 1) << v for v in range(64)); vec[f'xb{r}_{j}'] = ~vec[f'x{r}_{j}'] & M
            for k in bits:
                d = (abs(m[r]) >> k) & 1; vec[f'dp{r}_{k}'] = M*(d and m[r] > 0); vec[f'dn{r}_{k}'] = M*(d and m[r] < 0); const += (d and m[r] < 0)*2**k - hr*2**k
        o = dig.simulate(nt, outb, vec, N, bits, wx)
        for v in range(64):
            raw = sum(((o[j] >> v) & 1) << j for j in range(W) if o[j] is not None); ex = sum((xs[r][v] if m[r] > 0 else -xs[r][v])*(((abs(m[r]) >> k) & 1) << k) for r in range(N) for k in bits); assert (raw+const-ex) % (1 << W) == 0, (N, wx, t, v)
    return True
def one(a):
    N, wx, lv, seg = a; nt, o, W, rg = dig.build(N, (2,), lv, seg, wx); check(nt, o, N, (2,), W, wx); st = dig.stat(nt); L = dig.place(nt, dig.PITCH); Lr = dig.lib(D, 'TT', 'RVT'); cyc = {6: 1, 3: 2, 2: 3}[wx]
    um = sum(Lr.c[t]['area']*c for t, c in st.items())/N+2*0.05832+dig.EXTRA_UM2 + (14*(0.204+2*0.2916)/N if cyc > 1 else 0); out = []
    for f in ('RVT', 'LVT', 'SLVT'):
        per = {c: dig.sta(nt, dig.lib(D, c, f), L) for c in ('TT', 'SS')}; e, act = dig.energy_per_row(nt, N, (2,), lens=L)
        out.append(dict(N=N, wx=wx, cyc=cyc, lv=lv, seg=seg, flavour=f, nbits=1, period_ps=per['TT'], kss=per['SS']/per['TT'], t_vec_ps=cyc*per['TT'], um2_per_row=um, J_per_row=e*cyc, dff=st['DFFHQNx1']/N, fa=st['FAx1']/N))
    return out
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    J = [(N, wx, lv, seg) for N in (64, 128) for wx in (6, 3, 2) for lv in (1, 2, 3) for seg in (1, 2)]; R = []
    with ProcessPoolExecutor(8) as ex:
        for r in ex.map(one, J): R += r; print(r[0]['N'], 'wx', r[0]['wx'], 'lv', r[0]['lv'], 'seg', r[0]['seg'], 'um2/row %.2f dff %.1f fa %.1f' % (r[0]['um2_per_row'], r[0]['dff'], r[0]['fa']), {x['flavour']: (round(x['period_ps']), round(x['t_vec_ps']), round(x['kss'], 2)) for x in r}, flush=True)
    json.dump(R, open(os.path.join(H, 'dig2.json'), 'w'), indent=0)
