"""Intents (sizes, counts) and geometry of the family, shared by decks.py and derive.py. Every kit number is read from the card; AIMC_KIT or the first argument
that is a directory selects the card directory."""
import json, math, os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
_arg = next((a for a in sys.argv[1:] if Path(a, "card.json").is_file()), None)
KIT = Path(_arg or os.environ.get("AIMC_KIT") or HERE.parents[1] / "flow/kit/sky130A")
CARD = json.load(open(KIT / "card.json"))
MIM = CARD["passives"]["mim"]["cap_mim_m3_1"]
P_MIM = (4 * MIM["1x1"]["C_F"] - MIM["2x2"]["C_F"]) / 8            # C = a A + p P from the 1x1 and 2x2 plates
A_MIM = MIM["1x1"]["C_F"] - 4 * P_MIM
C_SUB = MIM["1x1"]["C_F"]                                          # rule minimum plate
SUB = 15                                                           # sub-units per weight unit: 4-bit binary input, full-swing digital drive (no row DAC reference)
C_CELL = SUB * C_SUB
MIM_S = CARD["rules"]["mim"]["cap_mim_m3_1"]["min_space"]["value"]
MIM_SUR = CARD["rules"]["mim"]["cap_mim_m3_1"]["bottom_plate_surround"]["value"]
BOT_SPACE = 1.2                                                    # um, met3 bottom plate to bottom plate and to other met3: sky130A_mr.drc:813-822 (capm.2b)
VIA2_LAND = 0.23                                                   # um, via2 (0.2 wide, 0.1 from the plate, via2.4 surround) outside the capm on one side
SD_EXT = CARD["rules"]["sd_extension_end"]["value"] if isinstance(CARD["rules"]["sd_extension_end"], dict) else CARD["rules"]["sd_extension_end"]
CPP = CARD["rules"]["contacted_poly_pitch"]["value"]
LM = CARD["wires"]["met4"]
WIRE_C, WIRE_R = LM["magic_dense"]["c_total_aF_per_um"] * 1e-18, LM["r_per_um"]
CIN = CARD["logic"]["lvt"]["fo"]["tt"]["27"]["1.8"]["cin_F"]        # one minimum gate input
NR = int(os.environ.get("GEOM_NR", 16))                            # rows per line: 16 is the views' own; n01 is also measured at 32 and 64 (phase 1 floor --nr)
SFX = "" if NR == 16 else f"_nr{NR}"
# intents, um. group: capacitor group = weight bit x input bit; wn/wp: in-cell driver of the largest group (others scale with their capacitance)
DES = {"n01": dict(wbits=(1, 2, 4), nbit=8, cdac=128, w_sw=12, w_rst=160 * NR // 16, wn=4, wp=12, w_dac=16),
       "lsb": dict(wbits=(1, 2), nbit=7, cdac=64, w_sw=8, w_rst=80 * NR // 16, wn=2, wp=6, w_dac=8)}
CMP = dict(tail=8, inp=8, nlat=4, plat=4, rst_x=2, rst_o=4)         # StrongARM: nfet_lvt tail, pair, latch n; pfet latch; pfet resets
X_FS = 0.25                                                         # line swing (fraction of VDD) every timing is settled for; results/line_stats.json: p99.99 of 'split' = 0.183 / 0.229

CELL_DENS = 0.70                                                   # standard cell density, study/AREA.md
INV16_W = 16 * (0.65 + 1.0)                                        # um, N+P width of sky130_fd_sc_hd__inv_16 (16 nfets 0.65, 16 pfets 1.0: libs.ref spice, 32 devices)

def side_for(c):
    return (-4 * P_MIM + math.sqrt(16 * P_MIM ** 2 + 4 * A_MIM * c)) / (2 * A_MIM)

def units(d):
    return NR * sum(DES[d]["wbits"])

def arm_area(wbits):
    """MIM footprint of one arm (um2): one plate per (weight bit, input bit) group, each on its own driven met3 bottom plate.
    Pitch = side + 2 * 0.14 (bottom plate surround, card) + 1.2 (bottom plate spacing, KLayout sky130A_mr.drc:810-822 capm.2b; the card has only capm.2a) and, on one side, the via2 landing beside the plate."""
    s = [side_for(C_SUB * w * a) for w in wbits for a in (1, 2, 4, 8)]
    return sum((x + 2 * MIM_SUR + BOT_SPACE) * (x + 2 * MIM_SUR + BOT_SPACE + VIA2_LAND) for x in s)

def drv_width(d):
    """Total in-cell driver width of one arm, um."""
    D = DES[d]
    return (D["wn"] + D["wp"]) * SUB * sum(D["wbits"]) / (8 * max(D["wbits"]))

def cell_area(d, lib):
    """MIM plates lie above the logic, so the larger of the two (1.3: ASSUMED logic utilisation)."""
    D = DES[d]
    logic = 4 * lib["dlxtp_1"] + 2 * 4 * len(D["wbits"]) * lib["nand2_1"] + 2 * len(D["wbits"]) * 2 * lib["nand2_1"] + 2 * drv_width(d) * lib["inv_16"] / INV16_W
    return max(2 * arm_area(D["wbits"]), logic / CELL_DENS)

def line(d, lib, n_sw=8):
    """(C of the cells, wire C, wire R) of one line over 16 rows."""
    L = NR * math.sqrt(cell_area(d, lib))
    return units(d) * C_CELL, WIRE_C * L, WIRE_R * L
