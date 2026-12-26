import subprocess
import numpy as np
from score import R
SR, UP = 44100, 3


def run(i, o, ed=()):
    t = subprocess.run([R / "cpp/demo", R / "cpp/basic_pitch_nmp.onnx", i, o, *map(str, ed)], capture_output=True, text=True, check=True).stdout
    return [list(map(float, l.split())) for l in t.splitlines()]


def near(L, a, b, p):
    return any(abs(r[3] - p) < 0.6 and min(r[2], b) - max(r[1], a) > 0.5 * (b - a) for r in L)


def comb(x, a, b, p):
    s = x[int(a * SR) : int(b * SR)].astype(np.float64)
    P = np.abs(np.fft.rfft(s * np.hanning(len(s)), 4 * len(s))) ** 2
    f = np.fft.rfftfreq(4 * len(s), 1 / SR)
    f0 = 440 * 2 ** ((p - 69) / 12)
    return 10 * np.log10(sum(P[abs(f - h * f0) < max(0.02 * h * f0, 3)].sum() for h in (1, 2, 3)) + 1e-9)


