"""Row 7: sky130 inverter in VACASK through sprack's translation of the kit (b2c1551 stops parsing the BSIM4 bin cards)."""
import os, subprocess, sprack, tempfile
os.chdir(tempfile.mkdtemp())
c = sprack.Circuit('inv', pdk=sprack.PDK('sky130A', corner='tt', cache_dir='cache'))
c.V('dd', 'vdd', 0, 1.8); c.V('i', 'i', 0, pulse=(0, 1.8, '0.2n', '20p', '20p', '2n', '4n'))
c.pfet_01v8('P', 'o', 'i', 'vdd', 'vdd', w=2, l=0.15); c.nfet_01v8('N', 'o', 'i', 0, 0, w=1, l=0.15); c.tran('1p', '5n')
open('d.sim', 'w').write(c.netlist('vacask', strict=False))
o = subprocess.run(['vacask', 'd.sim'], capture_output=True, text=True); print((o.stdout + o.stderr)[-1500:])
