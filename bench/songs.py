import json, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.signal import stft
from score import D, R
from sing import read
SR, S0, S = 44100, 10, 10
O = R / "out/songs"
O.mkdir(parents=True, exist_ok=True)
info = json.loads((D / "ext/info.json").read_text())
names = [k for k in info if k.startswith(("suno", "udio"))]
UP = 3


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


def song(n):
    x = read(D / f"ext/{n}.src")[S0 * SR : (S0 + S) * SR].astype(np.float32)
    x.tofile(O / f"{n}.f32")
    L = run(O / f"{n}.f32", O / f"{n}_same.f32")
    same = np.fromfile(O / f"{n}_same.f32", np.float32)
    c = [r for r in L if r[2] - r[1] >= 0.3 and 2 < (r[1] + r[2]) / 2 < 8 and 48 <= r[3] <= 84 and not near(L, r[1], r[2], r[3] + UP)]
    c.sort(key=lambda r: -r[4])
    out = []
    for r in [c[i] for i in sorted({int(q * len(c) / 8) for q in (1, 3, 5, 7)})] if c else []:
        k = int(r[0])
        f = O / f"{n}_{k}.f32"
        run(O / f"{n}.f32", f, (k, UP))
        y = np.fromfile(f, np.float32)
        M = run(f, O / f"junk_{n}.f32")
        a, b, p = r[1:4]
        ot = [u for u in L if u[0] != r[0]]
        dn, do = (comb(y, a, b, z) - comb(x, a, b, z) for z in (p + UP, p))
        out.append(dict(song=n, note=k, start=a, end=b, midi=p, found=near(M, a, b, p + UP), gone=not near(M, a, b, p), others=sum(near(M, u[1], u[2], u[3]) for u in ot), of=len(ot), new_db=round(dn, 1), old_db=round(do, 1), peak=round(float(np.abs(y).max()), 2)))
    return n, len(L), len(c), bool(np.array_equal(same, x)), out


with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(song, names))
rows = [r for *_, o in res for r in o]
(R / "results_songs").mkdir(exist_ok=True)
(R / "results_songs/songs.json").write_text(json.dumps(rows, indent=1))
for n, a, c, s, _ in res:
    print(n, "notes", a, "candidates", c, "unedited file identical", s)
for src in ("suno", "udio"):
    q = [r for r in rows if r["song"].startswith(src)]
    j1 = [r["found"] and r["gone"] for r in q]
    j2 = [r["new_db"] >= 3 and r["old_db"] <= -3 for r in q]
    print(src, len(q), "edits | detector", sum(j1), "| spectrum", sum(j2), "| both", sum(a and b for a, b in zip(j1, j2)), "| other notes kept, median %.0f %%" % (100 * np.median([r["others"] / r["of"] for r in q])), "| median new %+.1f dB, old %+.1f dB" % (np.median([r["new_db"] for r in q]), np.median([r["old_db"] for r in q])))
