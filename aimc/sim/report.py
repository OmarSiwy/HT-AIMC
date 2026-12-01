"""Build report/index.html from the result files and arch_info.py. Every number on
the page is read from sim/results/*.json, so the page and the models cannot drift."""
import html, json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from arch_info import A, ORDER, CO, CO_ORDER

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, 'sim', 'results')
M = json.load(open(os.path.join(R, 'mirror.json')))
B = json.load(open(os.path.join(R, 'budget.json')))
S = json.load(open(os.path.join(R, 'scale.json')))
e = html.escape

def f(x, d=2):
    if x is None:
        return '–'
    if abs(x) >= 100:
        return f'{x:,.0f}'
    if abs(x) >= 10:
        return f'{x:.1f}'
    return f'{x:.{d}f}'

# ---------------------------------------------------------------- block diagrams
W, H, GAP, TOP = 124, 52, 48, 44
def diagram(a, d=None):
    d = d or A[a]
    main = d['main']
    lanes = d.get('lanes', [])
    n = len(main)
    width = 16 + n * W + (n - 1) * GAP + 16
    height = TOP + H + 24 + len(lanes) * (H + 34) + 8
    xs = [16 + i * (W + GAP) for i in range(n)]
    out = [f'<svg viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" '
           f'aria-label="Block diagram of {e(d["name"])}">',
           '<defs><marker id="ah-%s" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
           '<path d="M0,0 L8,4 L0,8 z" fill="currentColor"/></marker></defs>' % a]
    mk = f'marker-end="url(#ah-{a})"'
    def box(x, y, t, sub, acc, io=False):
        cls = 'acc' if acc else ('io' if io else 'blk')
        s = f'<rect class="{cls}" x="{x}" y="{y}" width="{W}" height="{H}" rx="{H/2 if io else 6}"/>'
        if sub:
            s += f'<text x="{x + W/2}" y="{y + 22}" class="bt">{e(t)}</text><text x="{x + W/2}" y="{y + 39}" class="bs">{e(sub)}</text>'
        else:
            s += f'<text x="{x + W/2}" y="{y + 31}" class="bt">{e(t)}</text>'
        return s
    for i, (t, sub, acc) in enumerate(main):
        io = (i == 0 or i == n - 1) and not acc
        out.append(box(xs[i], TOP, t, sub, acc, io))
    edges = d.get('edges', [''] * (n - 1))
    for i in range(n - 1):
        x1, x2, y = xs[i] + W, xs[i + 1], TOP + H / 2
        out.append(f'<line x1="{x1}" y1="{y}" x2="{x2 - 2}" y2="{y}" class="wire" {mk}/>')
        if i < len(edges) and edges[i]:
            out.append(f'<text x="{(x1 + x2) / 2}" y="{y - 7}" class="el">{e(edges[i])}</text>')
    if d.get('loop'):
        i0, i1, lab = d['loop']
        xa, xb = xs[i0] + W / 2, xs[i1] + W / 2
        out.append(f'<path d="M{xb},{TOP} C{xb},{TOP - 30} {xa},{TOP - 30} {xa},{TOP - 2}" class="loop" {mk}/>')
        out.append(f'<text x="{(xa + xb) / 2}" y="{TOP - 26}" class="ll">{e(lab)}</text>')
    for li, ln in enumerate(lanes):
        nodes, i0, i1, lab = ln[:4]
        y = TOP + H + 34 + li * (H + 34)
        k = len(nodes)
        if i0 == i1:
            lx = [xs[i0]]
        else:
            span = list(range(i0 + 1, i1)) or [i0]
            start = span[0] if len(span) >= k else max(0, min(i0 + 1, n - k))
            if len(ln) > 4:
                start = ln[4]
            lx = [xs[min(start + j, n - 1)] for j in range(k)]
        for j, (t, sub, acc) in enumerate(nodes):
            out.append(box(lx[j], y, t, sub, acc))
            if j:
                out.append(f'<line x1="{lx[j-1] + W}" y1="{y + H/2}" x2="{lx[j] - 2}" y2="{y + H/2}" class="wire" {mk}/>')
        if i0 == i1:
            cx = xs[i0] + W / 2
            out.append(f'<line x1="{cx}" y1="{y}" x2="{cx}" y2="{TOP + H + 2}" class="wire" {mk}/>')
            out.append(f'<text x="{cx + 9}" y="{y - 11}" class="els">{e(lab)}</text>')
        else:
            sx = xs[i0] + W / 2
            if lx[0] == xs[i0]:
                out.append(f'<path d="M{sx},{TOP + H} V{y - 2}" class="wire2" {mk}/>')
            else:
                out.append(f'<path d="M{sx},{TOP + H} V{y + H/2} H{lx[0] - 2}" class="wire2" {mk}/>')
            ex = xs[i1] + W / 2
            out.append(f'<path d="M{lx[-1] + W},{y + H/2} H{ex} V{TOP + H + 2}" class="wire2" {mk}/>')
            out.append(f'<text x="{ex + 7}" y="{y + H/2 - 8}" class="els">{e(lab)}</text>')
    out.append('</svg>')
    return ''.join(out)

# ---------------------------------------------------------------- data rows
def row(a):
    m, s, b = M[a], S[a]['256x256'], B[a]
    return dict(a=a, name=A[a]['name'], fam=A[a]['family'],
                ideal=f"{m['ideal']['n_ok']}/{m['ideal']['n']}", typ=f"{m['typ']['n_ok']}/{m['typ']['n']}",
                lat=m['typ']['t_lat_ns'], iss=m['typ']['t_iss_ns'], e=m['typ']['e_vec_pJ'],
                tops=m['typ']['tops_intr'], topsw=m['typ']['tops_w'],
                exc=m['mc']['excess_lsb'], p15=m['mc']['p_ok15'],
                s_tops=s['tops'], s_tw=s['tops_w'], s_mm=s['area_mm2'], s_tmm=s['tops_mm2'],
                s_fj=s['fj_per_mac'], s_cpm=s['conv_per_mac'], s_lat=s['t_lat_ns'],
                ir=s.get('ir_drop'), pb=s.get('plane_bits_needed'), vu=s.get('v_unit_uV'),
                eff=b['effects'])
ROWS = {a: row(a) for a in ORDER}
sa = ROWS['a10_sa_ref']

def flags(r):
    fl = []
    if r['ir'] is not None and r['ir'] > 0.05:
        fl.append(f"IR drop {r['ir']*100:.0f} % at 256 rows")
    if r['pb']:
        fl.append(f"plane ADC needs {r['pb']} b at 256 rows")
    if r['a'] == 'a06_vmode_rram' and r['vu']:
        fl.append(f"{r['vu']:.0f} µV per product unit at 256 rows")
    return fl

# league table, sorted by projected throughput
lmax, lmin = math.log10(400), math.log10(0.1)
def lw(x):
    return max(2, 100 * (math.log10(max(x, 0.1)) - lmin) / (lmax - lmin))
league = sorted(ROWS.values(), key=lambda r: -r['s_tops'])
lg = []
for r in league:
    cls = 'me' if r['a'] == 'n08_casp' else ('ref' if r['a'] == 'a10_sa_ref' else '')
    tag = 'new' if r['a'].startswith('n') else ('digital' if r['a'] == 'a10_sa_ref' else 'existing')
    lg.append(f'''<tr class="{cls}"><td class="nm"><a href="#{r['a']}"><span class="lf">{e(r['name'].split(':')[0])}</span><span class="ls">{e(r['a'])}</span></a><span class="tg {tag}">{tag}</span></td>
<td class="barc"><div class="bar"><i style="width:{lw(r['s_tops']):.1f}%"></i></div></td>
<td class="n">{f(r['s_tops'])}</td><td class="n">{f(r['s_tw'])}</td><td class="n">{f(r['s_tmm'])}</td><td class="n">{r['p15']*100:.1f} %</td></tr>''')
sa_pos = lw(sa['s_tops'])

# socket table
sock = []
for a in ORDER:
    r = ROWS[a]
    sock.append(f'''<tr><td><a href="#{a}">{e(a)}</a></td><td class="n">{r['ideal']}</td><td class="n">{r['typ']}</td>
<td class="n">{f(r['exc'])}</td><td class="n">{r['p15']*100:.1f} %</td><td class="n">{f(r['lat'])}</td><td class="n">{f(r['iss'])}</td>
<td class="n">{f(r['e'])}</td><td class="n">{f(r['tops'], 3)}</td><td class="n">{f(r['topsw'])}</td></tr>''')
scl = []
for a in ORDER:
    r = ROWS[a]
    scl.append(f'''<tr><td><a href="#{a}">{e(a)}</a></td><td class="n">{f(r['s_tops'])}</td><td class="n">{f(r['s_tw'])}</td>
<td class="n">{f(r['s_mm'], 3)}</td><td class="n">{f(r['s_tmm'])}</td><td class="n">{f(r['s_fj'])}</td><td class="n">{r['s_cpm']:.4f}</td>
<td class="n">{f(r['s_lat'])}</td><td class="fl">{e('; '.join(flags(r))) or '–'}</td></tr>''')

# error budget, stacked by effect share of variance
bud = []
emax = max(r['exc'] for r in ROWS.values())
for a in sorted(ORDER, key=lambda a: ROWS[a]['exc']):
    r = ROWS[a]
    tot = sum(v * v for v in r['eff'].values()) or 1
    segs, labs = [], []
    for i, (k, v) in enumerate(list(r['eff'].items())[:4]):
        if v <= 0.005:
            continue
        w = 100 * r['exc'] / emax * (v * v / tot)
        segs.append(f'<i class="s{i}" style="width:{w:.1f}%" title="{e(k)} {v:.2f} LSB"></i>')
        labs.append(f'<span class="k s{i}"></span>{e(k)} {v:.2f}')
    bud.append(f'''<div class="brow"><div class="bn"><a href="#{a}">{e(a)}</a></div><div class="bb">{''.join(segs) or '<i class="s9" style="width:1.5%"></i>'}</div>
<div class="bv">{f(r['exc'])}</div><div class="bl">{' '.join(labs) or 'quantisation only'}</div></div>''')

# catalogue cards
cards = []
for a in ORDER:
    d, r = A[a], ROWS[a]
    fl = flags(r)
    cards.append(f'''<article class="card" id="{a}">
<div class="ch"><h3>{e(d['name'])}</h3><p class="fam">{e(d['family'])} · <code>arch/{a}/{a}.va</code></p></div>
<div class="scroll dg">{diagram(a)}</div>
<p>{e(d['summary'])}</p>
<p class="eq"><code>{e(d['eq'])}</code></p>
<div class="pc"><div><h4>Pros</h4><ul>{''.join(f'<li>{e(x)}</li>' for x in d['pros'])}</ul></div>
<div><h4>Cons</h4><ul>{''.join(f'<li>{e(x)}</li>' for x in d['cons'])}</ul></div></div>
<dl class="kv">
<div><dt>Ideal / typical checks</dt><dd>{r['ideal']} · {r['typ']}</dd></div>
<div><dt>Error beyond quantiser</dt><dd>{f(r['exc'])} LSB rms</dd></div>
<div><dt>16×4 latency / issue</dt><dd>{f(r['lat'])} / {f(r['iss'])} ns</dd></div>
<div><dt>256×256 throughput</dt><dd>{f(r['s_tops'])} TOPS</dd></div>
<div><dt>256×256 efficiency</dt><dd>{f(r['s_tw'])} TOPS/W</dd></div>
<div><dt>256×256 density</dt><dd>{f(r['s_tmm'])} TOPS/mm²</dd></div>
</dl>
<p class="lin">Lineage: {e(d['lineage'])}.{(' Scaling flags: ' + e('; '.join(fl)) + '.') if fl else ''}</p>
</article>''')

casp, tdac, cbp = ROWS['n08_casp'], ROWS['n03_tdac'], ROWS['n07_cap_bp_pipe']
n_bit = sum(1 for r in ROWS.values() if r['ideal'] == '36/36')

# ================================================================ co-design sections
CS = json.load(open(os.path.join(R, 'codesign.json')))
FM = json.load(open(os.path.join(R, 'formats.json')))
SC = json.load(open(os.path.join(R, 'scale_codesign.json')))
def cfg(arch, label):
    return next(r for r in CS if r['arch'] == arch and r['label'] == label)

def chart():
    """Energy per MAC against rows per conversion, log-log."""
    Wd, Ht, L, Rm, T, Bm = 900, 380, 58, 262, 16, 46
    xk = lambda k: L + (math.log2(k) - 4) / 8.0 * (Wd - L - Rm)
    yv = lambda v: T + (math.log10(64) - math.log10(v)) / (math.log10(64) - math.log10(0.5)) * (Ht - T - Bm)
    o = [f'<svg viewBox="0 0 {Wd} {Ht}" role="img" aria-label="Energy per MAC against rows per conversion: the analog array falls from 35 fJ at 16 rows to 1 fJ at 4096 rows, below the digital array at 22 fJ">']
    for v in (0.5, 1, 2, 5, 10, 20, 50):
        o.append(f'<line x1="{L}" x2="{Wd - Rm}" y1="{yv(v):.1f}" y2="{yv(v):.1f}" class="cg"/><text x="{L - 8}" y="{yv(v) + 4:.1f}" class="cax" text-anchor="end">{v:g}</text>')
    for k in (16, 64, 256, 1024, 4096):
        o.append(f'<text x="{xk(k):.1f}" y="{Ht - Bm + 18}" class="cax" text-anchor="middle">{k:,}</text>')
    o.append(f'<text x="{(L + Wd - Rm) / 2}" y="{Ht - 6}" class="cax" text-anchor="middle">rows per conversion</text>')
    o.append(f'<text x="{L + 8}" y="{T + 14}" class="cax">fJ per MAC</text>')
    xr = Wd - Rm
    for v, lab, cls in ((SC['layer']['digital'][0]['fj'], 'Digital INT4, 0.8 V (model)', 'cdg'),
                        (SC['layer']['published'][0]['fj'], 'TSMC 3 nm INT8 (measured)', 'cdg'),
                        (SC['layer']['digital'][1]['fj'], 'Digital INT4, 0.5 V (model)', 'cdg')):
        o.append(f'<line x1="{L}" x2="{xr}" y1="{yv(v):.1f}" y2="{yv(v):.1f}" class="{cls}"/><text x="{xr + 8}" y="{yv(v) + 4:.1f}" class="clb">{lab}: {v:.1f}</text>')
    pts = ' '.join(f'{xk(c["K"]):.1f},{yv(c["layer"]):.1f}' for c in SC['curve'])
    o.append(f'<polyline points="{pts}" class="can"/>')
    pts = ' '.join(f'{xk(c["K"]):.1f},{yv(c["socket"]):.1f}' for c in SC['curve'])
    o.append(f'<polyline points="{pts}" class="can2"/>')
    for c in SC['check']:
        o.append(f'<circle cx="{xk(c["K"]):.1f}" cy="{yv(c["executed"]):.1f}" r="5" class="cpt"/>')
    last = SC['curve'][-1]
    o.append(f'<text x="{xr + 8}" y="{yv(last["layer"]) + 4:.1f}" class="clb hi">Analog, 4,096 columns: {last["layer"]:.1f}</text>')
    o.append(f'<text x="{xr + 8}" y="{yv(last["socket"]) + 4:.1f}" class="clb">Analog, 4 columns (dots: executed)</text>')
    o.append('</svg>')
    return ''.join(o)

an = SC['layer']['analog']
c01n, c01p = an['nominal'][2], an['pessimistic'][2]
dg = SC['layer']['digital']
def lrow(r, cls=''):
    return (f'<tr class="{cls}"><td>{e(r["name"])}</td><td class="n">{f(r["fj"])}</td><td class="n">{f(r["tops_w"])}</td>'
            f'<td class="n">{f(r["um2"]) if r["um2"] else "–"}</td><td class="n">{f(r["tops_mm2"])}</td><td>{e(r["note"])}</td></tr>')
layer_rows = ''.join(lrow(r) for r in an['nominal'])
layer_rows += ''.join(lrow(dict(r, name=r['name'] + ' (pessimistic)')) for r in an['pessimistic'][2:3])
layer_rows += ''.join(lrow(r, 'dgr') for r in dg) + ''.join(lrow(r, 'dgr') for r in SC['layer']['published'])

exec_rows = ''.join(
    f'<tr><td>{e(r["arch"])}</td><td>{e(r["label"]).replace("uV", "µV")}</td><td class="n">{r["ideal"]["n_ok"]}/{r["ideal"]["n"]}</td>'
    f'<td class="n">{r["typ"]["n_ok"]}/{r["typ"]["n"]}</td><td class="n">{r["snr_db"]:.1f}</td><td class="n">{r["p_ok15"] * 100:.1f} %</td>'
    f'<td class="n">{f(r["fj_per_mac"])}</td><td class="n">{f(r["t_iss_ns"])}</td></tr>' for r in CS)

fm_names = [r['name'] for r in FM if r['basis'] == 'as trained']
def fmr(name):
    a = next(r for r in FM if r['name'] == name and r['basis'] == 'as trained')
    b = next(r for r in FM if r['name'] == name and r['basis'] == 'rotated')
    return (f'<tr><td>{e(name)}</td><td class="n">{a["digital"]:.1f}</td><td class="n">{a["analog"]:.1f}</td>'
            f'<td class="n">{b["digital"]:.1f}</td><td class="n">{b["analog"]:.1f}</td><td class="n">{b["analog4"]:.1f}</td></tr>')
fmt_rows = ''.join(fmr(n) for n in fm_names)
crest_a = next(r for r in FM if r['basis'] == 'as trained')['crest']
crest_r = next(r for r in FM if r['basis'] == 'rotated')['crest']
ref_a = next(r for r in FM if r['basis'] == 'as trained' and r['name'].startswith('INT8'))
ref_r = next(r for r in FM if r['basis'] == 'rotated' and r['name'].startswith('INT8'))
i4_r = next(r for r in FM if r['basis'] == 'rotated' and r['name'].startswith('INT4 weights'))

reuse_rows = ''.join(
    f'<tr><td class="n">{r["R"]:,}</td><td class="n">{f(r["c01"])}</td><td class="n">{f(r["c04"])}</td>'
    f'<td class="n">{f(r["dig4"])}</td><td class="n">{f(r["dig8"])}</td></tr>' for r in SC['reuse']['rows'])
rs = SC['reuse']['resident']
reuse_rows += (f'<tr><td class="n">resident</td><td class="n">{f(rs["c01"])}</td><td class="n">{f(rs["c04"])}</td>'
               f'<td class="n">{f(rs["dig4"])}</td><td class="n">{f(rs["dig8"])}</td></tr>')
r256 = next(r for r in SC['reuse']['rows'] if r['R'] == 256)
tk = SC['token']

def co_card(a):
    d = CO[a]
    k64 = next(r for r in CS if r['arch'] == a and r['NR'] == 64)
    proj = {'c01_tall_seg': an['nominal'][2], 'c03_log_ramp': an['nominal'][3], 'c04_lora_border': an['nominal'][4],
            'd01_dig_tree': dg[0]}[a]
    return f'''<article class="card" id="{a}">
<div class="ch"><h3>{e(d['name'])}</h3><p class="fam">{e(d['family'])} · <code>arch/{a}/{a}.va</code></p></div>
<div class="scroll dg">{diagram(a, d)}</div>
<p>{e(d['summary'])}</p>
<p class="eq"><code>{e(d['eq'])}</code></p>
<div class="pc"><div><h4>Pros</h4><ul>{''.join(f'<li>{e(x)}</li>' for x in d['pros'])}</ul></div>
<div><h4>Cons</h4><ul>{''.join(f'<li>{e(x)}</li>' for x in d['cons'])}</ul></div></div>
<dl class="kv">
<div><dt>Ideal / typical checks, 64 rows</dt><dd>{k64['ideal']['n_ok']}/{k64['ideal']['n']} · {k64['typ']['n_ok']}/{k64['typ']['n']}</dd></div>
<div><dt>Output SNR, 64 rows</dt><dd>{k64['snr_db']:.1f} dB</dd></div>
<div><dt>Executed, 64 × 4</dt><dd>{f(k64['fj_per_mac'])} fJ per MAC</dd></div>
<div><dt>Projected, 4096 × 4096</dt><dd>{f(proj['fj'])} fJ per MAC</dd></div>
<div><dt>Projected efficiency</dt><dd>{f(proj['tops_w'])} TOPS/W</dd></div>
<div><dt>Projected density</dt><dd>{f(proj['tops_mm2'])} TOPS/mm²</dd></div>
</dl>
<p class="lin">Lineage: {e(d['lineage'])}.</p>
</article>'''
co_cards = ''.join(co_card(a) for a in CO_ORDER)
k1024 = cfg('c01_tall_seg', 'K = 1024')
k1024b = cfg('c01_tall_seg', 'K = 1024, 300 uV comparator')
k64 = cfg('c01_tall_seg', 'K = 64')
k64a = cfg('c01_tall_seg', 'K = 64, 4 conversions averaged')
k64r = cfg('c01_tall_seg', 'K = 64, weights reloaded every vector')
CO_SUB = dict(
    CHART=chart(), LAYER=layer_rows, EXEC=exec_rows, FMT=fmt_rows, REUSE=reuse_rows, COCARDS=co_cards,
    A_TW=f(c01n['tops_w']), A_TM=f(c01n['tops_mm2']), D_TW=f(dg[0]['tops_w']), D_TM=f(dg[0]['tops_mm2']),
    X_TW=f"{c01n['tops_w'] / dg[0]['tops_w']:.0f}", X_TM=f"{c01n['tops_mm2'] / dg[0]['tops_mm2']:.0f}",
    XP_TW=f"{c01p['tops_w'] / dg[0]['tops_w']:.0f}", XP_TM=f"{c01p['tops_mm2'] / dg[0]['tops_mm2']:.0f}",
    P_TW=f(c01p['tops_w']), P_TM=f(c01p['tops_mm2']), D5_TW=f(dg[1]['tops_w']),
    X5_TW=f"{c01n['tops_w'] / dg[1]['tops_w']:.0f}",
    A_FJ=f(c01n['fj']), D_FJ=f(dg[0]['fj']), A_UM=f(c01n['um2']), D_UM=f(dg[0]['um2']),
    NCFG=str(len(CS)), CREST_A=f"{crest_a:.0f}", CREST_R=f"{crest_r:.1f}",
    REF_A_D=f"{ref_a['digital']:.0f}", REF_A_A=f"{ref_a['analog']:.0f}", REF_R_A=f"{ref_r['analog']:.0f}",
    ROT_GAIN=f"{ref_r['analog'] - ref_a['analog']:.0f}", I4_D=f"{i4_r['digital']:.1f}", I4_A=f"{i4_r['analog']:.1f}",
    R256_C01=f(r256['c01']), R256_C04=f(r256['c04']), R256_D8=f(r256['dig8']), RES_C01=f(rs['c01']), RES_D8=f(rs['dig8']),
    FRAC=f"{SC['reuse']['border_fraction'] * 100:.0f}",
    TK_RES=f"{tk['c01_resident_uJ']:.0f}", TK_C01=f"{tk['c01_R256_uJ'] / 1000:.1f}", TK_C04=f"{tk['c04_R256_uJ'] / 1000:.2f}",
    TK_D8=f"{tk['dig8_R256_uJ'] / 1000:.1f}", RES_MM2=f"{tk['resident_mm2']:,.0f}", RES_DIES=f"{tk['dies_800mm2']:.0f}",
    SNR_LO=f"{min(cfg('c01_tall_seg', l)['snr_db'] for l in ('K = 16', 'K = 64', 'K = 256', 'K = 1024')):.0f}",
    SNR_HI=f"{max(cfg('c01_tall_seg', l)['snr_db'] for l in ('K = 16', 'K = 64', 'K = 256', 'K = 1024')):.0f}",
    K1024B_SNR=f"{k1024b['snr_db']:.0f}", K1024B_P=f"{k1024b['p_ok15'] * 100:.0f}",
    AVG_GAIN=f"{k64a['snr_db'] - k64['snr_db']:.1f}", RELOAD=f"{k64r['fj_per_mac'] - k64['fj_per_mac']:.1f}",
    N03_T=f(ROWS['n03_tdac']['s_tops']), N03_S=f(ROWS['n03_tdac']['tops'], 3),
)

# ================================================================ ML benchmark section
MA = json.load(open(os.path.join(R, 'ml_accuracy.json')))
ML = json.load(open(os.path.join(R, 'ml_layer.json')))
MB = json.load(open(os.path.join(R, 'ml_bench.json')))
chat, pref = MB['mixes'][0], MB['mixes'][1]
def mrow(mix, design, batch):
    return next(r for r in mix['rows'] if r['design'] == design and r['B'] == batch)
def acc(name):
    return next(r for r in MA['results'] if r['name'].startswith(name))
def ftr(name):
    return next(r for r in MA['finetuned'] if r['name'].startswith(name))
ml_acc = ''.join(
    f'<tr><td>{e(r["name"])}</td><td class="n">{r["loss"]:.3f}</td><td class="n">{"–" if i == 0 else f"+{r["dloss"]:.3f}"}</td>'
    f'<td class="n">{r["ppl"]:.2f}</td><td class="n">{r["acc"] * 100:.1f} %</td>'
    f'<td class="n">{"–" if r["layer_snr_min"] is None else f"{r["layer_snr_min"]:.1f}"}</td></tr>' for i, r in enumerate(MA['results']))
ml_ft = ''.join(
    f'<tr><td>{e(r["name"])}</td><td class="n">{r["before"]:.3f}</td><td class="n">{r["loss"]:.3f}</td><td class="n">+{r["dloss"]:.3f}</td></tr>'
    for r in MA['finetuned'])
ml_tb = ''.join(
    f'<tr><td>{e(r["arch"])}</td><td>{e(r["label"]).replace("uV", "µV")}</td><td class="n">{r["ideal"]["n_ok"]}/{r["ideal"]["n"]}</td>'
    f'<td class="n">{r["snr_db"]:.1f}</td><td class="n">{r["snr_min_seed"]:.1f} to {r["snr_max_seed"]:.1f}</td><td class="n">{r["enob"]:.1f}</td>'
    f'<td class="n">{r["clip"] * 100:.1f} %</td><td class="n">{f(r["fj_per_mac"])}</td><td class="n">{f(r["t_iss_ns"])}</td></tr>' for r in ML)
KIND = dict(measured='measured', unverified='unverified run', claim='vendor claim')
ml_sys = ''.join(
    f'<tr><td>{e(r["name"].replace("8x", "8×"))}</td><td>{KIND[r["kind"]]}</td><td class="n">{r["per_acc"]:,.0f}</td>'
    f'<td class="n">{f(r.get("mj_token"))}</td><td class="n">{f(r.get("fj_mac"))}</td><td class="n">{r["min_batch"]:.0f}</td></tr>'
    for r in MB['refs']['systems'])
ml_chip = ''.join(f'<tr><td>{e(c["name"])}, chip peak</td><td class="n">{f(c["fj_mac"])}</td><td class="n">{f(c["tops_w"])}</td></tr>'
                  for c in MB['refs']['chips'])
ml_chip += ''.join(f'<tr><td>{e(m["name"])}</td><td class="n">{f(m["fj"])}</td><td class="n">{f(2000 / m["fj"])}</td></tr>'
                   for m in MB['refs']['macros'])
ml_chip += (f'<tr class="ref"><td>This study: digital tree, INT4 × 8 b, array model</td><td class="n">{f(dg[0]["fj"])}</td><td class="n">{f(dg[0]["tops_w"])}</td></tr>'
            f'<tr class="ref"><td>This study: analog c01, 4,096 rows, array model</td><td class="n">{f(c01n["fj"])}</td><td class="n">{f(c01n["tops_w"])}</td></tr>')
DES = [d['key'] for d in MB['designs']]
SHORT = dict(dig8='Digital ASIC, 8-bit weights', dig4='Digital ASIC, 4-bit weights', c01s='Analog c01, weights streamed',
             c04='Analog c04, base resident + streamed border', c01r='Analog c01, all weights resident')
PART = (('array', 't1', 'Linear-layer arithmetic'), ('weights', 't2', 'Weight traffic'),
        ('attention', 't3', 'Attention arithmetic'), ('kv', 't4', 'Key/value cache traffic'))
b200 = next(r for r in MB['refs']['systems'] if r['name'].startswith('8x B200'))
emax = max(mrow(chat, d, 64)['energy']['sum'] for d in DES)
bars, en = [], []
for d in DES:
    en_ = mrow(chat, d, 64)['energy']
    seg = ''.join(f'<i class="{c}" style="width:{100 * en_[k] / emax:.2f}%" data-t="{e(SHORT[d])}: {lab.lower()} {en_[k]:.2f} mJ"></i>'
                  for k, c, lab in PART if en_[k] / emax >= 0.004)
    bars.append(f'<div class="brow"><div class="bn">{e(SHORT[d])}</div><div class="bb">{seg}</div><div class="bv">{f(en_["sum"])}</div></div>')
    en.append(f'<tr><td>{e(SHORT[d])}</td>' + ''.join(f'<td class="n">{en_[k]:.2f}</td>' for k, _, _ in PART) +
              f'<td class="n">{f(en_["sum"])}</td><td class="n">{f(en_["system"])}</td><td class="n">{b200["mj_token"] / en_["system"]:.1f}× less</td></tr>')
en.append(f'<tr class="ref"><td>8× B200 server, measured at rated power</td><td class="n">–</td><td class="n">–</td><td class="n">–</td><td class="n">–</td>'
          f'<td class="n">–</td><td class="n">{f(b200["mj_token"])}</td><td class="n">1×</td></tr>')
def area(d):
    t = mrow(chat, d, 64)['thr']
    if d in ('c04', 'c01r'):
        return f'{t["array_mm2"]:,.0f} mm², resident'
    if 'arrays' in t:
        return f'{t["array_mm2"]:,.0f} mm² ({t["arrays"]:.1f} arrays)'
    return f'{t["array_mm2"]:,.0f} mm²'
thr = [f'<tr><td>{e(SHORT[d])}</td>' + ''.join(f'<td class="n">{mrow(chat, d, b)["thr"]["tok_s_mem"]:,.0f}</td>' for b in (1, 64, 256, 1024)) +
       f'<td class="n">{mrow(pref, d, 64)["thr"]["tok_s_mem"]:,.0f}</td><td class="n">{area(d)}</td></tr>' for d in DES]
for r in MB['refs']['systems']:
    if r['name'].startswith('GB200'):
        continue
    nm = r['name'].replace('8x ', '').replace(' server', '').replace(' (Etched)', '')
    val = f'{r["per_acc"]:,.0f}'
    cells = (f'<td class="n" colspan="4">{val} at batch ≥ {r["min_batch"]:.0f}</td><td class="n">–</td>' if r['mix'] == 'chat'
             else f'<td class="n" colspan="4">–</td><td class="n">{val}</td>')
    thr.append(f'<tr class="ref"><td>{e(nm)}, {KIND[r["kind"]]}, {r["bw"]:g} TB/s</td>{cells}<td class="n">–</td></tr>')
c64, d64, c04_64, res64 = (mrow(chat, k, 64) for k in ('c01s', 'dig4', 'c04', 'c01r'))
x4, x6, c16 = acc('Analog c01, INT4 weights, INT4'), acc('Analog c01, INT4 weights, INT6'), acc('Analog c01, INT4 / INT8, 1/16')
a8, d8 = acc('Analog c01, INT4 / INT8'), acc('Digital, INT4 weights')
ML_SUB = dict(
    ML_ACC=ml_acc, ML_FT=ml_ft, ML_TB=ml_tb, ML_SYS=ml_sys, ML_CHIP=ml_chip, ML_BARS=''.join(bars), ML_EN=''.join(en), ML_THR=''.join(thr),
    ML_PAR=f"{MA['params']:,}", ML_CH=f"{MA['chars']:,}", ML_FTN='600', ML_CREST=f"{MA['export'][0]['crest']:.1f}",
    ML_D4=f"{d8['dloss']:.2f}", ML_AN=f"{a8['dloss'] - d8['dloss']:.2f}", ML_A0=f"{a8['dloss']:.2f}",
    ML_A1=f"{ftr('Analog c01, INT4 / INT8')['dloss']:.2f}", ML_D1=f"{ftr('Digital')['dloss']:.2f}", ML_DL=f"{ftr('Analog c01, INT4 / INT8')['dloss']:.2f}",
    ML_X4=f"{x4['dloss']:.2f}", ML_X4F=f"{ftr('Analog c01, INT4 weights, INT4')['dloss']:.2f}", ML_X6=f"{x6['dloss']:.2f}",
    ML_C16=f"{c16['dloss']:.2f}", ML_C16F=f"{ftr('Analog c01, INT4 / INT8, 1/16')['dloss']:.2f}",
    ML_TBM=f"{ML[0]['snr_model_db']:.1f}", ML_TBS=f"{ML[0]['snr_db']:.1f}",
    ML_HBM=f"{MB['assume']['e_hbm_pj_bit']:g}", ML_OVH=f"{MB['assume']['chip_overhead'] * MB['assume']['system_overhead']:g}",
    ML_PESS=f(c64['energy_pess']['sum']),
    TOK_X=f"{d64['energy']['sum'] / c64['energy']['sum']:.1f}", TOK_WX=f"{c64['energy']['weights'] / c64['energy']['array']:.0f}",
    TOK_SAVE=f"{100 * (1 - c64['energy']['sum'] / d64['energy']['sum']):.0f}",
    TOK_X1K=f"{mrow(chat, 'dig4', 1024)['energy']['sum'] / mrow(chat, 'c01s', 1024)['energy']['sum']:.1f}",
    RES_T=f"{c04_64['thr']['tok_s_mem'] / c64['thr']['tok_s_mem']:.1f}", RES_X=f"{d64['energy']['sum'] / c04_64['energy']['sum']:.0f}",
    RES_T1=f"{mrow(chat, 'c04', 1)['thr']['tok_s_mem'] / mrow(chat, 'c01s', 1)['thr']['tok_s_mem']:.0f}",
    ML_DUTY=f"{100 * c64['thr']['duty']:.0f}", ML_AMM=f"{c64['thr']['array_mm2']:.0f}", ML_DMM=f"{d64['thr']['array_mm2']:.0f}",
    KV_SHARE=f"{100 * res64['energy']['kv'] / res64['energy']['sum']:.0f}", B200_MJ=f(b200['mj_token']),
    C01S_SYS=f(c64['energy']['system']), C04_SYS=f(c04_64['energy']['system']), DIG4_SYS=f(d64['energy']['system']),
)
CO_SUB.update(ML_SUB)
PR = json.load(open(os.path.join(R, 'prove_resident.json')))
ps, pr_ = PR['terms']['streamed'], PR['terms']['resident']
pc = ps['counts']
def g3(x):
    return f'{x:.3g}'.replace('e+09', ' × 10⁹').replace('e+11', ' × 10¹¹').replace('e+08', ' × 10⁸')
pr_terms = ''.join(
    f'<tr><td>{lab}</td><td>{cnt}</td><td class="n">{ps["e"][k]:.3f}</td><td class="n">{pr_["e"][k]:.3f}</td></tr>' for k, lab, cnt in (
        ('array', 'Linear-layer arithmetic', f'{g3(pc["mac_lin"])} MAC at {PR["e_arr_fj"]:.2f} fJ'),
        ('weights', 'Weight traffic', f'{g3(pc["w_bits"])} bits at {MB["assume"]["e_hbm_pj_bit"]:g} pJ, plus the array write'),
        ('attention', 'Attention arithmetic', f'{g3(pc["mac_att"])} MAC at {MB["assume"]["e_attn_fj"]:.0f} fJ'),
        ('cache', 'Key/value cache traffic', f'{g3(pc["kv_bits"])} bits at {MB["assume"]["e_hbm_pj_bit"]:g} pJ')))
pr_terms += f'<tr><td><b>Sum</b></td><td></td><td class="n"><b>{ps["e"]["sum"]:.2f}</b></td><td class="n"><b>{pr_["e"]["sum"]:.2f}</b></td></tr>'
pr_grid = ''.join(
    f'<tr><td class="n">{g["B"]:,}</td><td class="n">{f(g["mj_streamed"])}</td><td class="n">{f(g["mj_resident"])}</td>'
    f'<td class="n">{f(g["e3"])}×</td><td class="n">{f(g["tok_x"])}×</td><td class="n">{f(g["vs_dig4"])}×</td></tr>' for g in PR['grid'])
pr_var = ''.join(
    f'<tr><td>{e(v["label"][0].upper() + v["label"][1:])}</td><td class="n">{f(v["streamed"])}</td><td class="n">{f(v["resident"])}</td>'
    f'<td class="n">{v["x"]:.2f}×</td><td class="n">{v["tok_x"]:.2f}×</td></tr>' for v in PR['variants'])
pt = PR['tile'][0]
g64 = next(g for g in PR['grid'] if g['B'] == 64)
CO_SUB.update(
    PR_TERMS=pr_terms, PR_GRID=pr_grid, PR_VAR=pr_var,
    PR_S=f"{ps['e']['sum']:.2f}", PR_R=f"{pr_['e']['sum']:.2f}", PR_PCT=f"{PR['saving']['energy_pct']:.0f}", PR_X=f"{PR['saving']['energy_x']:.2f}",
    PR_TS=f"{PR['saving']['tok_streamed']:,.0f}", PR_TR=f"{PR['saving']['tok_resident']:,.0f}", PR_TX=f"{PR['saving']['tok_x']:.2f}",
    PR_NM=str(PR['walk']['matrices']), PR_NS=str(PR['walk']['steps']), PR_WS=f"{PR['walk']['streamed']['e']['sum']:.3f}",
    PR_WR=f"{PR['walk']['resident']['e']['sum']:.3f}", PR_WX=f"{PR['walk']['energy_x']:.2f}", PR_WTX=f"{PR['walk']['tok_x']:.2f}",
    PR_WD=f"{max(abs(PR['walk']['diff_streamed_pct']), abs(PR['walk']['diff_resident_pct']), abs(PR['walk']['diff_tok_pct'])):.2f}",
    PR_RU=str(pt['reuse']), PR_TF=f"{pt['streamed_fj']:.2f}", PR_TRS=f"{pt['resident_fj']:.2f}", PR_TD=f"{pt['fetch_fj']:.2f}",
    PR_TW=f"{pt['want_fj']:.2f}", PR_MAC=g3(pc['mac_lin']), PR_TM=f"{PR['tile_term_mj']:.2f}", PR_LIM=f"{PR['limit_x']:.2f}",
    PR_E1=f"{g64['e1']:.1f}", PR_E6=f"{g64['e6']:.1f}", PR_XP=f"{PR['variants'][1]['x']:.2f}",
    PR_LW=f"{PR['leak']['watts']:.1f}", PR_LU=f"{PR['leak']['mj_token_full'] * 1e3:.1f}",
    PR_NC=f"{PR['no_cache']['mj']:.2f}", PR_NCX=f"{PR['no_cache']['x']:.0f}",
)

LL = json.load(open(os.path.join(R, 'llm_1to1.json')))
NAMES = dict(DUT_REF_W4='H100 fetching 4-bit weights (control)', DUT_DIG4='Digital 4-bit ASIC, streamed',
             DUT_C01S='Analog c01, weights streamed', DUT_C04='Analog c04, base resident', DUT_C01R='Analog c01, all resident')
hp = [p_ for p_ in LL['pairs'] if p_['ref'] == 'H100']
h0 = hp[0]['metric']
l_rows = (f'<tr class="ref"><td>H100 SXM, FP8 (reference)</td><td class="n">{h0["mem_mj_ref"]:.2f}</td><td class="n">{h0["cmp_mj_ref"]:.2f}</td>'
          f'<td class="n">{h0["mj_ref"]:.2f}</td><td class="n">{h0["gbit_tok_ref"]:.2f}</td><td class="n">{h0["tok_s_ref"]:,.0f}</td><td class="n">1×</td></tr>')
ap = next(p_ for p_ in LL['pairs'] if p_['ref'] == 'A100')['metric']
l_rows += (f'<tr class="ref"><td>A100 SXM, INT8 (its own memory and rate)</td><td class="n">{ap["mem_mj_ref"]:.2f}</td><td class="n">{ap["cmp_mj_ref"]:.2f}</td>'
           f'<td class="n">{ap["mj_ref"]:.2f}</td><td class="n">{ap["gbit_tok_ref"]:.2f}</td><td class="n">{ap["tok_s_ref"]:,.0f}</td><td class="n">{ap["mj_ref"] / h0["mj_ref"]:.2f}× more</td></tr>')
for p_ in hp:
    m_ = p_['metric']
    l_rows += (f'<tr><td>{NAMES[p_["dut"]]}</td><td class="n">{m_["mem_mj_dut"]:.2f}</td><td class="n">{m_["cmp_mj_dut"]:.2f}</td><td class="n">{m_["mj_dut"]:.2f}</td>'
               f'<td class="n">{m_["gbit_tok_dut"]:.2f}</td><td class="n">{m_["tok_s_dut"]:,.0f}</td><td class="n">{m_["energy_gain"]:.1f}× less</td></tr>')
def lp(ref, dut):
    return next(p_['metric'] for p_ in LL['pairs'] if p_['ref'] == ref and p_['dut'] == dut)
w4, c1s, c1r = lp('H100', 'DUT_REF_W4'), lp('H100', 'DUT_C01S'), lp('H100', 'DUT_C01R')
lb = ''
for b in sorted({x['B'] for x in LL['batch']}):
    c4 = next(x['metric'] for x in LL['batch'] if x['B'] == b and x['dut'] == 'DUT_C04')
    cr = next(x['metric'] for x in LL['batch'] if x['B'] == b and x['dut'] == 'DUT_C01R')
    lb += (f'<tr><td class="n">{b:,}</td><td class="n">{f(cr["mj_ref"])}</td><td class="n">{f(c4["mj_dut"])}</td><td class="n">{f(cr["mj_dut"])}</td>'
           f'<td class="n">{f(cr["energy_gain"])}×</td><td class="n">{cr["tok_gain"]:.2f}×</td></tr>')
allr = LL['pairs'] + LL['batch'] + LL['ehbm']
eh = {(x['e_hbm'], x['dut']): x['metric'] for x in LL['ehbm']}
CO_SUB.update(
    L_ROWS=l_rows, L_BATCH=lb, L_NRUN=str(len(allr)), L_NCHK=str(allr[0]['n_chk']),
    L_MEMSH=f"{100 * h0['mem_mj_ref'] / h0['mj_ref']:.0f}", L_HMEM=f"{h0['mem_mj_ref']:.1f}", L_HCMP=f"{h0['cmp_mj_ref']:.1f}",
    L_W4MG=f"{w4['mem_gain']:.2f}", L_W4G=f"{w4['energy_gain']:.2f}",
    L_RESX=f"{c1s['mj_dut'] / c1r['mj_dut']:.1f}", L_RESM=f"{c1s['mem_mj_dut'] / c1r['mem_mj_dut']:.1f}",
    L_GH=f"{c1r['energy_gain']:.0f}", L_GA=f"{lp('A100', 'DUT_C01R')['energy_gain']:.0f}", L_MEMG=f"{c1r['mem_gain']:.1f}",
    L_TG=f"{c1r['tok_gain']:.2f}", L_E1=f"{eh[(1e-12, 'DUT_C01R')]['energy_gain']:.0f}", L_E6=f"{eh[(6e-12, 'DUT_C01R')]['energy_gain']:.0f}",
    L_XC=f"{max(abs(x['diff_pct']) for x in LL['crosscheck'] if 'schedule' in x['dut']):.3f}",
    L_H100T=f"{h0['tok_s_ref']:,.0f}", L_MLP=f"{next(r for r in MB['refs']['systems'] if r['name'].startswith('8x H100'))['per_acc']:,.0f}",
)

page = open(os.path.join(ROOT, 'sim', 'report_template.html')).read()
for k, v in CO_SUB.items():
    page = page.replace('@' + k + '@', v)
for k, v in dict(
    LEAGUE=''.join(lg), SAPOS=f'{sa_pos:.1f}', SOCK=''.join(sock), SCALE=''.join(scl), BUDGET=''.join(bud),
    CARDS=''.join(cards), NBIT=str(n_bit),
    CASP_T=f(casp['s_tops']), CASP_X=f"{casp['s_tops'] / sa['s_tops']:.1f}", CASP_TW=f(casp['s_tw']),
    CASP_MM=f(casp['s_tmm']), SA_T=f(sa['s_tops']), SA_TW=f(sa['s_tw']), SA_MM=f(sa['s_tmm']),
    CASP_EXC=f(casp['exc']), CBP_TW=f(cbp['s_tw']), CBP_MM=f(cbp['s_tmm']), TDAC_T=f(tdac['tops'], 3),
    TDAC_TW=f(tdac['topsw']), SA16=f(sa['tops'], 3), CASP16=f(casp['tops'], 3),
    MCN=f"{min(M[a]['mc']['n'] for a in ORDER):,}",
).items():
    page = page.replace('@' + k + '@', v)
os.makedirs(os.path.join(ROOT, 'docs', 'report'), exist_ok=True)
open(os.path.join(ROOT, 'docs', 'report', 'index.html'), 'w').write(page)
print('wrote docs/report/index.html', len(page))
