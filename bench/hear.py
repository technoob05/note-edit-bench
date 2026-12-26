import json
import numpy as np
from scipy.signal import istft, resample_poly, stft
from score import D, R, fit

F = np.fft.rfftfreq(1024, 1 / 16000)
K = 13 * np.arctan(0.00076 * F) + 3.5 * np.arctan((F / 7500) ** 2)
W = 0.25
N = int(K[-1] / W) + 1
Z = (np.arange(N) + 0.5) * W
BAND = np.stack([(K / W).astype(int) == i for i in range(N)]).astype(float)
BAND[0, 0] = 0
USED = BAND.sum(1) > 0
GAP = Z[:, None] - Z[None, :]
SPREAD = 10 ** (np.where(GAP < 0, 25 * GAP, -10 * GAP) / 10)
SPREAD /= SPREAD.sum(0)
DROP = 10 ** (-np.where(Z <= 12, 3, 0.25 * Z) / 10)
KHZ = np.maximum(np.array([F[b > 0].mean() if b.any() else 1000 for b in BAND]), 20) / 1000
QUIET = 10 ** ((3.64 * KHZ**-0.8 - 6.5 * np.exp(-0.6 * (KHZ - 3.3) ** 2) + 1e-3 * KHZ**4 - 92) / 10) / 4


def spec(x):
    return np.abs(stft(x, 16000, "hann", 512, 384, 1024)[2])


def disturbed(true, got, start, end):
    T, Y = spec(true), spec(fit(got, len(true)))
    mask = np.maximum((SPREAD @ (BAND @ T**2)) * DROP[:, None], QUIET[:, None])
    over = (BAND @ (Y - T) ** 2)[USED] > 10**0.15 * mask[USED]
    t = np.arange(T.shape[1]) * 128 / 16000
    return float(100 * over.any(0)[(t >= start) & (t <= end + 0.3)].mean())


def shaped(x, down, seed):
    X = stft(x, 16000, "hann", 512, 384)[2]
    phase = np.random.default_rng(seed).uniform(0, 2 * np.pi, X.shape)
    noise = istft(np.abs(X) * np.exp(1j * phase), 16000, "hann", 512, 384)[1]
    level = np.abs(stft(fit(noise, len(x)), 16000, "hann", 512, 384)[2])
    gain = np.sqrt((np.abs(X) ** 2).sum() / (level**2).sum())
    return x + 10 ** (-down / 20) * gain * fit(noise, len(x))


def outputs(c, x):
    n, out = c["name"], {"nothing": (x, x)}
    for mode in ("score", "app"):
        out["pitchnet_" + mode] = tuple(resample_poly(np.fromfile(R / f"out/{n}.{mode}.{q}", np.float32), 160, 441) for q in "mu")
    z = np.load(R / f"colab/out/notesep_{n}.npz")
    a = round(float(z["w"]) * 16000)
    est, solo = (fit(np.concatenate([np.zeros(a), z[k].astype(float)]), len(x)) for k in ("est", "solo"))
    out["notesep"] = (x - est, x - est + solo)
    z = np.load(R / f"colab/out/span_{n}.npz")
    out["spansynth"] = (z["mute"], z["up2"])
    return out


def main():
    rows = []
    for i, c in enumerate(json.loads((D / "cases.json").read_text())):
        z = np.load(D / f"{c['name']}.npz")
        x, e, u = (z[k].astype(float) for k in ("mix", "note", "up"))
        note = next(n for n in c["score"] if n["id"] == c["target"])
        span = note["start"], note["end"]
        truth = x - e, x - e + u
        todo = outputs(c, x) | {"correct": truth, "correct_plus_quiet_noise": tuple(shaped(t, 20, i) for t in truth)}
        for s, pair in todo.items():
            rows.append(dict(system=s, name=c["name"], mix=c["mix"], **{k: disturbed(t, y, *span) for k, t, y in zip(("mute", "up2"), truth, pair)}))
    (R / "results_hear").mkdir(exist_ok=True)
    (R / "results_hear/rows.json").write_text(json.dumps(rows))
    lines = []
    for edit in ("mute", "up2"):
        lines.append(f"{edit}: median % of disturbed frames, and notes with at most 5 %")
        for s in dict.fromkeys(r["system"] for r in rows):
            v = [np.array([r[edit] for r in rows if r["system"] == s and r["mix"] == m]) for m in ("own", "band", "drums")]
            lines.append(f"  {s:26s}" + " | ".join(f"{np.median(q):5.1f} {int((q <= 5).sum()):2d}/{len(q)}" for q in v))
    (R / "results_hear/table.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
