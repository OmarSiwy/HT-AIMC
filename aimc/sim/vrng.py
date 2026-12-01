"""IEEE 1364-2005 17.9.3 uniform/normal, as Verilog-AMS $rdist_* use them (LRM 9.13.3).

The seed is a wrapping 32-bit Verilog integer. Reproduces VerA's stream so the
mirror model draws the same numbers in the same order as the .va tiles.
"""
import math, struct


class Seed:
    def __init__(self, v):
        self.v = v

def _wrap(x):
    x &= 0xFFFFFFFF
    return x - (1 << 32) if x & 0x80000000 else x

def uniform(sd, start, end):
    d = 0.00000011920928955078125
    if sd.v == 0:
        sd.v = 259341593
    if start >= end:
        a, b = 0.0, 2147483647.0
    else:
        a, b = float(start), float(end)
    sd.v = _wrap(69069 * sd.v + 1)
    stemp = ((sd.v & 0xFFFFFFFF) >> 9) | 0x3F800000
    c = struct.unpack('<f', struct.pack('<I', stemp))[0]
    c = c + c * d
    return (b - a) * (c - 1.0) + a

def normal(sd, mean, dev):
    s = 1.0
    while s >= 1.0 or s == 0.0:
        v1 = uniform(sd, -1, 1)
        v2 = uniform(sd, -1, 1)
        s = v1 * v1 + v2 * v2
    s = v1 * math.sqrt((-2.0 * math.log(s)) / s)
    return s * dev + mean

if __name__ == '__main__':
    sd = Seed(12345)
    r = normal(sd, 5, 2)
    print(repr(r), sd.v)
    assert abs(r - 4.9027475136280634) < 1e-14 and sd.v == -438629137
    print('ok: matches the conformance-suite reference digits')
