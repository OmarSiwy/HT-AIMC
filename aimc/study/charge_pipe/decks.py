"""Decks at 60 corners, 3 at a time: comparator (10 uV, 0.5 mV, 8 mV), CDAC step, CDAC reset, line reset, the complete hop (in-cell drivers, floating line,
wire R, NMOS switch, CDAC, switch opening) at six line levels, bucket-brigade hop. -> results/sim/raw.json"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from spice import *
import spice, geom as G, sizes
LIBA = json.load(open(HERE / "results/digital.json"))["cell_areas_um2"]
CORN = [(p, t, v) for p in ("tt", "ss", "ff", "sf", "fs") for t in (-40, 27, 125) for v in (1.62, 1.8, 1.95, 1.98)]
VID = (10e-6, 0.5e-3, 8e-3)
LEV = (0.05, 0.10, 0.15, 0.20, 0.25, 0.42)                  # fraction of the line's units driven (0.42 = the largest seen in line_stats)
TT = (0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6, 0.8, 1.0, 1.5, 2.4)     # ns after the driver edge
TB = (0.3, 0.5, 0.8, 1.2, 2, 3, 5, 10)
CW, CO = 2e-15, 6e-15                                       # ASSUMED wiring at the comparator's internal and output nodes

def deck(vdd, temp):
    b, c = [f'vdd vdd 0 {vdd}', f'.temp {temp}', f'vclk clk 0 pulse(0 {vdd} 1n 30p 30p 8n 40n)'], []
    K = G.CMP
    for k, vid in enumerate(VID):
        t = f'a{k}'
        b += [mos('t' + t, 't' + t, 'clk', '0', '0', NL, K["tail"]), mos('1' + t, 'x' + t, 'ip' + t, 't' + t, '0', NL, K["inp"]), mos('2' + t, 'y' + t, 'in' + t, 't' + t, '0', NL, K["inp"]),
              mos('3' + t, 'on' + t, 'op' + t, 'x' + t, '0', NL, K["nlat"]), mos('4' + t, 'op' + t, 'on' + t, 'y' + t, '0', NL, K["nlat"]),
              mos('5' + t, 'on' + t, 'op' + t, 'vdd', 'vdd', P, K["plat"]), mos('6' + t, 'op' + t, 'on' + t, 'vdd', 'vdd', P, K["plat"])]
        b += [mos('r' + n + t, n + t, 'clk', 'vdd', 'vdd', P, w) for n, w in (('x', K["rst_x"]), ('y', K["rst_x"]), ('on', K["rst_o"]), ('op', K["rst_o"]))]
        b += [f'c{n}{t} {n}{t} 0 {v} ic={vdd}' for n, v in (('x', CW), ('y', CW), ('on', CO), ('op', CO))]
        b += [f'vip{t} ip{t} 0 {0.6 * vdd + vid / 2}', f'vin{t} in{t} 0 {0.6 * vdd - vid / 2}']
        c += [f'let d{t}=abs(v(on{t})-v(op{t}))', f'meas tran td{k} trig v(clk) val={vdd / 2} rise=1 targ d{t} val={vdd / 2} rise=1',
              f'meas tran tr{k} trig v(clk) val={vdd / 2} fall=1 targ d{t} val={0.1 * vdd} fall=last']
    for v, D in G.DES.items():
        nb, Cs = D['nbit'], D['cdac'] * G.C_SUB
        Ccell, Cw, Rw = G.line(v, LIBA)
        # CDAC bit step, pull-up and pull-down, to 2^-(nbit+1) of the swing at the driven plate
        for e in ('up', 'dn'):
            w = D['w_dac']
            b += [f'vg{e}{v} g{e}{v} 0 pulse({vdd if e == "up" else 0} {0 if e == "up" else vdd} 2n 30p 30p 20n 60n)', mos(f'n{e}{v}', f'o{e}{v}', f'g{e}{v}', '0', '0', NL, w),
                  mos(f'p{e}{v}', f'o{e}{v}', f'g{e}{v}', 'vdd', 'vdd', P, 2 * w), f'cb{e}{v} o{e}{v} t{e}{v} {Cs / 2}', f'cr{e}{v} t{e}{v} 0 {Cs / 2} ic=0',
                  f'cic{e}{v} o{e}{v} 0 1a ic={0 if e == "up" else vdd}']
            c += [f'let f{e}{v}=abs(v(o{e}{v})-{vdd if e == "up" else 0})', f'meas tran tb{e}{v} trig v(g{e}{v}) val={vdd / 2} cross=1 targ f{e}{v} val={vdd / 2 ** (nb + 1)} cross=last']
        # resets from X_FS VDD, to 2^-(nbit+1) of it: line, CDAC
        b += [f'vrg{v} rg{v} 0 pulse(0 {vdd} 2n 30p 30p 20n 60n)', f'cq{v} q{v} 0 {Ccell + Cw} ic={G.X_FS * vdd}', mos(f'q{v}', f'q{v}', f'rg{v}', '0', '0', NL, D['w_rst']),
              f'cz{v} z{v} 0 {Cs} ic={G.X_FS * vdd}', mos(f'z{v}', f'z{v}', f'rg{v}', '0', '0', NL, D['w_sw'])]
        c += [f'meas tran t{n}{v} trig v(rg{v}) val={vdd / 2} rise=1 targ v({n}{v}) val={G.X_FS * vdd / 2 ** (nb + 1)} fall=last' for n in 'qz']
        # the hop: k of the units driven up by their cell drivers, the rest of the cells grounded; switch closed from the start, opens 2.5 ns after the edge
        b += [f'vh{v} hg{v} 0 pulse({vdd} 0 2n 30p 30p 20n 60n)', f'vs{v} sg{v} 0 pulse({vdd} 0 4.5n 30p 30p 20n 60n)', f'vd{v} sd{v} 0 pulse(0 {vdd} 4.5n 30p 30p 20n 60n)']
        for i, x in enumerate(LEV):
            t, s = f'{v}{i}', x * G.units(v) * G.SUB / (8 * max(D['wbits']))      # s: driven capacitance in units of the largest group
            b += [mos(f'hn{t}', f'hd{t}', f'hg{v}', '0', '0', NL, D['wn'] * s), mos(f'hp{t}', f'hd{t}', f'hg{v}', 'vdd', 'vdd', P, D['wp'] * s),
                  f'chd{t} hd{t} hl{t} {x * Ccell}', f'chu{t} hl{t} 0 {(1 - x) * Ccell + Cw / 2} ic=0', f'rh{t} hl{t} hm{t} {Rw / 2}', f'chw{t} hm{t} 0 {Cw / 2} ic=0',
                  mos(f'hr{t}', f'hl{t}', '0', '0', '0', NL, D['w_rst']), mos(f'hs{t}', f'hm{t}', f'sg{v}', f'hs{t}', '0', NL, D['w_sw']), mos(f'hd{t}', f'hs{t}', f'sd{v}', f'hs{t}', '0', NL, D['w_sw'] / 2), f'chs{t} hs{t} 0 {Cs} ic=0', f'chi{t} hd{t} 0 1a ic=0']
            b += [mos(f'ho{j}{t}', f'hm{t}', '0', '0', '0', NL, D['w_sw']) for j in range(1)] + [f'cho{t} hm{t} 0 {7 * D["w_sw"] * G.CARD["switch"]["nfet_01v8_lvt"]["caps"]["0"]["c_drain_fixed_w"]} ic=0']
            c += [f'meas tran h{t}_{j} find v(hs{t}) at={2.015 + tt}n' for j, tt in enumerate(TT)] + [f'meas tran h{t}_h find v(hs{t}) at=5n']
    # bucket brigade, one quarter of the n01 line per stage
    Cst = G.units('n01') * G.C_CELL / 4
    for k, dv in (('0', 0.0), ('1', 0.06 * vdd)):
        b += [f'vbg{k} bg{k} 0 pulse(0 {vdd} 3n 50p 50p 30n 60n)', f'cA{k} ba{k} 0 {Cst} ic={0.4 * vdd + dv}', f'cB{k} bb{k} 0 {Cst} ic={vdd}', mos(f'bb{k}', f'bb{k}', f'bg{k}', f'ba{k}', '0', NL, 40)]
    c += [f'meas tran icq{v} find v(q{v}) at=1.9n' for v in G.DES] + ['meas tran ica find v(ba1) at=2.9n', 'meas tran icb find v(bb1) at=2.9n']
    for i, tt in enumerate(TB):
        c += [f'meas tran b{i}{n} find v(bb{k}) at={3 + tt}n' for k, n in (('0', 'a'), ('1', 'b'))]
    # start from an operating point: the capacitors' ic= become .ic on their top node (floating nodes), nothing starts inconsistent
    ic = [f'.ic v({l.split()[1]})={l.split("ic=")[1]}' for l in b if ' ic=' in l]
    b = [l.split(' ic=')[0] if ' ic=' in l else l for l in b]
    return '\n'.join(b + ic + ['.control', 'option reltol=1e-5', 'tran 2p 16n 0 4p', *c, '.endc', '.end'])

def one(cc):
    p, t, v = cc
    out, d = run(f"c{G.SFX}_{p}_{t}_{v}", p, deck(v, t))
    m = meas(out)
    # the stored charges must be where the deck put them: a failed operating point would leave them at 0
    for k, want in (("icqn01", G.X_FS * v), ("icqlsb", G.X_FS * v), ("ica", 0.46 * v), ("icb", v)):
        assert abs(m[k] - want) < 0.05 * v, (cc, k, m[k], want)
    return dict(proc=p, temp=t, vdd=v, m=meas(out), deck_sha=sha(d / 'deck.sp'))

if __name__ == "__main__":
    sel = [c for c in CORN if f"{c[0]}/{c[1]}/{c[2]}" in sys.argv[1:]] or CORN
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(one, sel))
    n = {len(r["m"]) for r in res}
    print("measures per corner", n)
    if sel is CORN:
        assert len(n) == 1, "a measure failed at some corner"
        json.dump(res, open(HERE / f"results/sim/raw{G.SFX}.json", "w"), indent=0)
        json.dump({f: sha(p) for f, p in (("card.json", G.KIT / "card.json"), ("geom.py", HERE / "geom.py"), ("digital.json", HERE / "results/digital.json"))}, open(HERE / f"results/sim/inputs{G.SFX}.json", "w"))
    else:
        for r in res:
            print(r["proc"], r["temp"], r["vdd"], {k: f"{x:.5g}" for k, x in r["m"].items()})
