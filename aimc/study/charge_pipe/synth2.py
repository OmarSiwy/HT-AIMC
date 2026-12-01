"""Output adders of one column from liberty (yosys + abc, as digital.py): NB = 256/NR blocks, with and without the power-of-two shifters. -> results/ccsum.json"""
import json, re, subprocess
import digital as DG
out = {}
for NB in (32, 16, 8, 4):
    for SH in (0, 1):
        d = DG.SCR / f"cc_{NB}_{SH}"; d.mkdir(parents=True, exist_ok=True)
        l = DG.PDK / "lib/sky130_fd_sc_hd__tt_025C_1v80.lib"
        (d / "abc.scr").write_text(DG.ABC.replace("map -B 0.9", "map").replace("upsize\ndnsize", "upsize -D 700\ndnsize -D 700"))
        scr = f"read_verilog -sv -DNB={NB} -DSH={SH} {DG.HERE}/ccsum.v; synth -top ccsum -flatten -run begin:fine; techmap -map +/choices/kogge-stone.v; synth -run fine:; dfflibmap -liberty {l}; abc -liberty {l} -script {d}/abc.scr -D 700; clean; stat -liberty {l}; write_verilog -noattr {d}/col.v"
        o = subprocess.run(["yosys", "-p", scr], capture_output=True, text=True, timeout=900)
        assert o.returncode == 0, o.stdout[-800:] + o.stderr[-400:]
        out[f"NB{NB}_SH{SH}"] = dict(area_um2=float(re.findall(r"Chip area for module '\\ccsum': ([\d.]+)", o.stdout)[-1]), delay_s=float(re.findall(r"Delay =\s*([\d.]+) ps", o.stdout)[-1]) * 1e-12)
        print(NB, SH, out[f"NB{NB}_SH{SH}"], flush=True)
json.dump(out, open(DG.HERE / "results/ccsum.json", "w"), indent=1)
