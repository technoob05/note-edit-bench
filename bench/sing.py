import json, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.ndimage import median_filter
from make import N, SR, down, piece
from score import D
X = D / "ext"


def read(f):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).astype(np.float64)


def track(x, hop=441, w=2048):
    lo, hi = SR // 1100, SR // 75
    p, c = [], []
    for a in range(0, len(x) - 2 * w, hop):
        s = x[a : a + 2 * w]
        f = np.fft.rfft(s[:w], 4 * w)
        g = np.fft.rfft(s, 4 * w)
        r = np.fft.irfft(np.conj(f) * g)[: hi + 2]
        e = np.concatenate([[0], np.cumsum(s**2)])
        d = e[w] - e[0] + e[np.arange(hi + 2) + w] - e[np.arange(hi + 2)] - 2 * r
        m = d * np.arange(hi + 2) / np.maximum(np.cumsum(d), 1e-12)
        k = np.flatnonzero(m[lo:hi] < 0.15)
        k = lo + (k[0] if len(k) else np.argmin(m[lo:hi]))
        while k + 1 < hi and m[k + 1] < m[k]:
            k += 1
        q = m[k - 1] - 2 * m[k] + m[k + 1]
        k2 = k + (0.5 * (m[k - 1] - m[k + 1]) / q if q > 0 else 0)
        p.append(69 + 12 * np.log2(SR / k2 / 440))
        c.append(m[k] < 0.3 and np.sqrt(np.mean(s**2)) > 0.05 * np.abs(x).max())
    return np.array(p), np.array(c), (np.arange(len(p)) * hop + w) / SR


def notes(x):
    p, c, t = track(x)
    q = np.where(c, median_filter(p, 9), np.nan)
    out, i = [], 0
    while i < len(q):
        if np.isnan(q[i]):
            i += 1
            continue
        j = i + 1
        while j < len(q) and not np.isnan(q[j]) and abs(q[j] - np.median(q[i:j])) < 0.7:
            j += 1
        if t[j - 1] - t[i] > 0.12:
            out.append([t[i] - 0.01, t[j - 1] + 0.01, float(np.median(q[i:j]))])
        i = j
    for a, b in zip(out, out[1:]):
        if 0 < b[0] - a[1] < 0.15 or b[0] < a[1]:
            a[1] = b[0] = (a[1] + b[0]) / 2
    return out


def main():
    names = [k for k in json.loads((X / "info.json").read_text()) if "arpeggios" in k]
    cases = []
    for k, n in enumerate(names, 1):
        v = read(X / f"{n}.src")
        v = v[np.flatnonzero(np.abs(v) > 0.05 * np.abs(v).max())[0] :][: N - int(0.3 * SR)]
        v = np.pad(np.pad(v, (int(0.2 * SR), 0)), (0, N))[:N]
        ns = notes(v)
        ok = [i for i, a in enumerate(ns) if 2.5 < (a[0] + a[1]) / 2 < 7.5]
        i = max(ok, key=lambda i: ns[i][1] - ns[i][0])
        pn, _ = piece(k)
        bus = {}
        for j, a in enumerate(pn):
            r = np.fromfile(D / f"raw/{k}_{j}_0.f32", np.float32)
            s = int(a["start"] * SR)
            b = bus.setdefault(a["part"], np.zeros(N))
            r = r[: N - s]
            b[s : s + len(r)] += r
        lead = bus.pop("lead")
        v *= np.sqrt((lead**2).mean() / (v**2).mean())
        bus["voice"] = v
        g = 0.6 / np.abs(sum(bus.values())).max()
        f = np.minimum(1, np.minimum(np.maximum(0, np.arange(N) / SR - ns[i][0]), np.maximum(0, ns[i][1] - np.arange(N) / SR)) / 0.02)
        e = g * v * (0.5 - 0.5 * np.cos(np.pi * f))
        for mix in ("own", "band", "drums"):
            parts = ["voice"] if mix == "own" else [p for p in bus if mix == "drums" or p != "drum"]
            x = g * sum(bus[p] for p in parts)
            name = f"s{k}_voice_{mix}"
            x.astype(np.float32).tofile(D / f"{name}.f32")
            sf.write(D / f"{name}.wav", x, SR, subtype="FLOAT")
            np.savez(D / f"{name}.npz", mix=down(x), note=down(e), up=down(e))
            sc = [dict(id=f"v{j}", pitch=round(a[2], 2), start=round(a[0], 3), end=round(a[1], 3), prog=52) for j, a in enumerate(ns)]
            if mix != "own":
                sc += [dict(id=str(j), pitch=a["key"], start=a["start"], end=a["start"] + a["dur"], prog=a["prog"]) for j, a in enumerate(pn) if a["part"] not in ("lead", "drum")]
            cases.append(dict(name=name, piece=k, kind="voice", mix=mix, target=f"v{i}", score=sc))
        print(k, n, "target", [round(q, 2) for q in ns[i]], "| sung", " ".join(f"{a[2]:.1f}" for a in ns), "| target level against mix %.1f dB" % (10 * np.log10((e**2).sum() / (x[e != 0] ** 2).sum())))
    (D / "cases_voice.json").write_text(json.dumps(cases))


if __name__ == "__main__":
    main()
