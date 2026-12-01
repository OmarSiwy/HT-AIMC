"""ccsum.v against exact integer arithmetic in iverilog: random codes, 4 passes with weights +1, +16/15, -1, -16/15."""
import random, re, subprocess, sys
from pathlib import Path
C=Path('/home/omare/Documents/Projects/Research/HT-AIMC/aimc/study/charge_pipe'); W=Path(sys.argv[1]); bad=0
for NB in (16,8,4):
  for SH in (0,1):
    L={16:4,8:3,4:2}[NB]; rnd=random.Random(NB*10+SH); N=40; exp=[]; ev=[]
    lat=1+SH+L                                # input register, shifter, tree: controls are applied this many clocks after the codes
    seq=[]
    for v in range(N):
        tot=0
        for p,(hi,neg) in enumerate(((0,0),(1,0),(0,1),(1,1))):
            big=v<4
            c=[(127 if v%2 else -128) if big else rnd.randint(-128,127) for _ in range(NB)]
            s=[3 if big else rnd.randint(0,3) for _ in range(NB)] if SH else [0]*NB
            t=sum(a<<b for a,b in zip(c,s)); e=t<<8
            w=e+((e>>4)+(e>>8) if hi else 0)
            tot=(0 if p==0 else tot)+(-w if neg else w); seq.append((c,s,hi,neg,int(p==0)))
        exp.append(tot)
    T=len(seq)+lat+8
    tb=["module tb; reg clk=0; reg [%d:0] code; reg [%d:0] sh; reg hi,neg,first; wire signed [26:0] y; ccsum u(clk,code,sh,hi,neg,first,y); initial begin"%(8*NB-1,2*NB-1)]
    for k in range(T):
        c,s=(seq[k][0],seq[k][1]) if k<len(seq) else ([0]*NB,[0]*NB)
        ctl=seq[k-lat] if 0<=k-lat<len(seq) else (0,0,0,0,1)
        hx=''.join('%02x'%(x&255) for x in reversed(c)); sv=sum(x<<(2*i) for i,x in enumerate(s))
        tb.append("code=%d'h%s; sh=%d'h%x; hi=%d; neg=%d; first=%d; #5 clk=1; #5 $display(\"%%0d\",y); clk=0;"%(8*NB,hx,2*NB,sv,ctl[2],ctl[3],ctl[4]))
    tb.append("$finish; end endmodule"); (W/'cctb.v').write_text('\n'.join(tb))
    r=subprocess.run(f"iverilog -g2012 -DNB={NB} -DSH={SH} -o {W}/cctb.out {W}/cctb.v {C}/ccsum.v && vvp -n {W}/cctb.out",shell=True,capture_output=True,text=True)
    out=[x for x in r.stdout.split('\n') if re.fullmatch(r'-?\d+|x+|X+',x)]
    # find the alignment once, then require every vector
    got=[int(x) if re.fullmatch(r'-?\d+',x) else None for x in out]
    ok=[o for o in range(0,16) if all(4*i+3+o<len(got) and got[4*i+3+o]==exp[i] for i in range(N))]
    print(NB,SH,'latency offset',ok,'vectors',N,'max |exp|',max(abs(e) for e in exp), r.stderr[:200]); bad+=not ok
print('FAIL' if bad else 'all exact')
