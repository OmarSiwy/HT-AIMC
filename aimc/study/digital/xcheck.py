import sys,re,glob,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dflow as DF, sta as S, syn
txt='module m(input clk, input [4:0] a, input [2:0] b, input [8:0] c, output [8:0] y); wire [7:0] p = a*b; assign y = p + c; endmodule'
for corner in ('tt_25','ss_m40'):
    js=syn.synth('xchk_'+corner,txt,'m',corner,600,0.003)
    log=max(glob.glob(S.SCR+'/xchk_'+corner+'_*.log'),key=os.path.getmtime)
    d=[float(x) for x in re.findall(r'Delay\s*=\s*([\d.]+) ps',open(log).read())][-1]
    l=S.Lib(syn.trimmed(corner,0.003))
    # ABC's convention: primary inputs driven by inv_2 with load; emulate port slew from inv_2 at mean load
    nl=S.Netlist(js,'m',l); nl.clk=None
    a=S.STA(nl,l,{},0.0,0.0,0.1,0.0,0.05,out_load=0.005)
    m=max(max(a.arr[b]) for b in nl.ports['y'][1])
    print(corner,'ABC stime',d,'ps   mine',round(1e3*float(m),1),'ps  (no input-driver delay on my side)')
    # second form: every input driven by the kit's inv_2 (the same driver ABC was given), step input
    inv=l.cells['sky130_fd_sc_hd__inv_2']['pins']['Y']['arcs'][0]['t']
    ar,sl={},{}
    for p in ('a','b','c'):
        for b in nl.ports[p][1]:
            if isinstance(b,str): continue
            cl=a.cap.get(b,0.0)
            ar[b]=max(S.flut(inv['cell_rise'],0.01,cl),S.flut(inv['cell_fall'],0.01,cl)); sl[b]=max(S.flut(inv['rise_transition'],0.01,cl),S.flut(inv['fall_transition'],0.01,cl))
    class P(S.STA):
        pass
    # rerun with per-net arrivals: patch the constructor's port values through a tiny subclass of dict behaviour
    src=S.STA.__init__
    orig=S.STA.__init__
    import types
    b2=S.STA(nl,l,{},0.0,0.0,0.1,0.0,0.05,out_load=0.005)
    # simplest: shift by the worst driver delay and use the worst slew (upper bound), then by the mean (estimate)
    wd,ws=max(ar.values()),max(sl.values()); md=sum(ar.values())/len(ar); ms=sum(sl.values())/len(sl)
    for nm,x,y in (('worst driver',wd,ws),('mean driver',md,ms)):
        q=S.STA(nl,l,{},0.0,0.0,0.1,x,y,out_load=0.005)
        print('   ',corner,nm,round(1e3*max(max(q.arr[b]) for b in nl.ports['y'][1]),1))
