"""Number-format experiment on synthetic LLM-like data (numpy, no Verilog-A).

Question: for one linear layer y = W x with K = 1024 inputs, how much output
SNR does each data format keep, (a) computed exactly in digital and (b) on the
c01 charge array with its thermal noise (1.15 fF per cell) and an 8-bit +-4 sigma ADC?

Data are synthetic stand-ins, NOT a real model: activations are Gaussian with
log-normal channel scales and four "massive" channels (as LLM residual streams
have), weights are Student-t (df = 5) with log-normal row and column scales.
"Rotated" applies one random Hadamard rotation Q to the input basis:
y = (W Q^T)(Q x), which changes nothing in exact arithmetic (QuaRot).
"""
import json, math, os
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rng = np.random.default_rng(7)
K, N, T = 1024, 96, 256
KT = 1.380649e-23 * 300.15
N0 = math.sqrt(2 * KT / 1.15e-15) / 0.8 * (1.15 / 1.05)   # line + dummy noise per cell, fraction of full-scale product

s_in = np.exp(0.6 * rng.standard_normal(K))
s_in[rng.choice(K, 4, replace=False)] *= 20.0
X = rng.standard_normal((T, K)) * s_in
W = rng.standard_t(5, (N, K)) / math.sqrt(5 / 3) * np.exp(0.3 * rng.standard_normal((N, 1))) \
    * np.exp(0.3 * rng.standard_normal((1, K)))          # independent of the activation scales

def hadamard(n):
    h = np.array([[1.0]])
    while h.shape[0] < n:
        h = np.block([[h, h], [h, -h]])
    return h
Q = hadamard(K) * rng.choice([-1.0, 1.0], K) / math.sqrt(K)

def snr(y, yh):
    return 10 * math.log10(np.var(y) / np.mean((y - yh) ** 2))

# ---------------------------------------------------------------- quantizers
def q_levels(v, levels, fs):
    """Nearest of +-levels * fs (levels sorted ascending, non-negative, last = 1)."""
    a = np.abs(v) / fs
    idx = np.abs(a[..., None] - levels).argmin(-1)
    return np.sign(v) * levels[idx] * fs

LV = dict(
    int4=np.arange(8) / 7.0,                                              # sign + 3-bit magnitude
    fp4=np.array([0, .5, 1, 1.5, 2, 3, 4, 6]) / 6.0,                      # E2M1
    lns3=np.concatenate([[0], 2.0 ** (np.arange(-6, 1) / 2.0)]),          # format L: half-octave steps
    tern=np.array([0.0, 1.0]),
    int8=np.arange(128) / 127.0,
)

def best_fs(v, levels):
    """Per-vector full scale that minimises the squared error (clip search)."""
    amax = np.abs(v).max()
    best, bfs = None, amax
    for c in np.linspace(0.25, 1.0, 16):
        e = np.sum((v - q_levels(v, levels, c * amax)) ** 2)
        if best is None or e < best:
            best, bfs = e, c * amax
    return bfs

def quant_w(Wm, fmt, blk=None):
    """Per output column (row of Wm): one scale, or one power-of-two step per block of blk inputs."""
    Wq = np.empty_like(Wm)
    FS = np.empty_like(Wm)                       # full-scale weight of the cell holding each entry
    for j in range(Wm.shape[0]):
        fs = best_fs(Wm[j], LV[fmt])
        if blk is None:
            Wq[j] = q_levels(Wm[j], LV[fmt], fs)
            FS[j] = fs
        else:
            for b in range(0, Wm.shape[1], blk):
                seg = Wm[j, b:b + blk]
                cands = [fs / 2 ** e for e in range(4)]
                errs = [np.sum((seg - q_levels(seg, LV[fmt], c)) ** 2) for c in cands]
                c = cands[int(np.argmin(errs))]
                Wq[j, b:b + blk] = q_levels(seg, LV[fmt], c)
                FS[j, b:b + blk] = c
    return Wq, FS

def quant_x(Xm, fmt):
    Xq = np.empty_like(Xm)
    FS = np.empty(Xm.shape[0])
    for t in range(Xm.shape[0]):
        FS[t] = best_fs(Xm[t], LV[fmt])
        Xq[t] = q_levels(Xm[t], LV[fmt], FS[t])
    return Xq, FS

def analog(Xq, xfs, Wq, wfs, n_avg=1):
    """c01 behaviour on quantised data: thermal noise per cell, then an 8-bit +-4 sigma ADC per column."""
    y = Xq @ Wq.T
    # noise variance per (vector, column): sum over cells of (N0 * x_fs * w_fs_cell)^2
    nv = (N0 ** 2) * np.outer(xfs ** 2, (wfs ** 2).sum(1)) / n_avg
    y = y + np.sqrt(nv) * rng.standard_normal(y.shape)
    lsb = 4.0 * y.std(0) / 128.0
    return np.clip(np.round(y / lsb), -128, 127) * lsb

rows = []
for basis, Xb, Wb in (('as trained', X, W), ('rotated', X @ Q.T, W @ Q.T)):
    Y = Xb @ Wb.T
    crest = float(np.mean(np.abs(Xb).max(1) / Xb.std(1)))
    for wfmt, blk, xfmt, name in (
            ('int8', None, 'int8', 'INT8 weights, INT8 activations (digital reference)'),
            ('int4', None, 'int8', 'INT4 weights, one scale per column'),
            ('int4', 64, 'int8', 'INT4 mantissa + exponent per 64-row block (format Q)'),
            ('fp4', None, 'int8', 'FP4 (E2M1) weights, one scale per column'),
            ('lns3', None, 'lns3', 'Log codes for weights and activations (format L)'),
            ('tern', None, 'int8', 'Ternary weights'),
            ('int4', 64, 'int4', 'INT4 block weights, INT4 activations')):
        Wq, wfs = quant_w(Wb, wfmt, blk)
        Xq, xfs = quant_x(Xb, xfmt)
        yd = Xq @ Wq.T
        r = dict(basis=basis, name=name, crest=crest, digital=snr(Y, yd),
                 analog=snr(Y, analog(Xq, xfs, Wq, wfs)), analog4=snr(Y, analog(Xq, xfs, Wq, wfs, 4)))
        rows.append(r)
        print(f"{basis:10s} {name:55s} digital {r['digital']:5.1f} dB   analog {r['analog']:5.1f} dB   4x avg {r['analog4']:5.1f} dB")
    print(f"   mean crest factor of activations (max / rms): {crest:.1f}")
json.dump(rows, open(os.path.join(ROOT, 'sim', 'results', 'formats.json'), 'w'), indent=1)
