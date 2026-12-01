#!/bin/sh
# fourth list (13:38): 7-bit conversions for the flash-SAR question (c01 and the pair), today's noise model.
for c in sf/125/1.62 fs/125/1.62; do python3 wfloor.py c01_hn40_a_7bit $c cmp=hn40 nbit=7; done
python3 wfloor.py p2_hn40_a_7bit sf/125/1.62 cmp=hn40 H=2 dummy=0 nbit=7
