import json
from pathlib import Path
import numpy as np
from scipy.signal import stft
R = Path(__file__).resolve().parents[1]
D = R / "data"


def mag(x):
    return np.abs(stft(x, 16000, nperseg=1024, noverlap=768)[2])


def db(a, b):
    return float(10 * np.log10((np.sum(a) + 1e-20) / (np.sum(b) + 1e-20)))


def fit(y, n):
    y = np.asarray(y, np.float64).ravel()[:n]
    return np.pad(y, (0, n - len(y)))


def score(c, mute, up):
    z = np.load(D / f"{c['name']}.npz")
    x, e, u = (z[k].astype(np.float64) for k in ("mix", "note", "up"))
    X, E, U = mag(x), mag(e), mag(u)
    out = {}
    if mute is not None:
        y = fit(mute, len(x))
        t = x - e
        T, Y = mag(t), mag(y)
        B = E < 0.1 * T
        out["mute"] = db(e**2, (y - t) ** 2)
        out["mute_spec"] = db((X - T) ** 2, (Y - T) ** 2)
        out["by_mute"] = db((T * B) ** 2, ((Y - T) * B) ** 2)
    if up is not None:
        y = fit(up, len(x))
        T, Y = mag(x - e + u), mag(y)
        B = np.maximum(E, U) < 0.1 * T
        out["up2_spec"] = db((X - T) ** 2, (Y - T) ** 2)
        out["by_up2"] = db((T * B) ** 2, ((Y - T) * B) ** 2)
    return out


def boot(v, p, n=4000):
    g = np.random.default_rng(0)
    ps = np.unique(p)
    by = [v[p == q] for q in ps]
    m = [np.median(np.concatenate([by[i] for i in g.integers(0, len(ps), len(ps))])) for _ in range(n)]
    return [round(float(q), 1) for q in np.percentile(m, [2.5, 97.5])]
