import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from score import D, R, boot, score
from songs_edit import comb, near, run, UP
G = Path(os.environ.get("STEMS", R / "colab/out"))
O = R / "out" / os.environ.get("SPLIT_OUT", "split")
O.mkdir(parents=True, exist_ok=True)
SR = 44100
NAMES = ("drums", "bass", "other", "vocals")


def stems(n):
    return sf.read(G / f"stems_{n}.flac", dtype="float32")[0].T * 2


def choose(S, a, b, p):
    return int(np.argmax([comb(s, a, b, p) for s in S]))


def known(c):
    n = c["name"]
    x = np.fromfile(D / f"{n}.f32", np.float32)
    S = np.stack([np.pad(s, (0, max(0, len(x) - len(s))))[: len(x)] for s in stems(n)])
    t = next(k for k in c["score"] if k["id"] == c["target"])
    j = choose(S, t["start"], t["end"], t["pitch"])
    f = O / f"{n}.f32"
    S[j].tofile(f)
    k = [q["id"] for q in c["score"]].index(c["target"])
    out = []
    for m in ("app", "guided", "score"):
        o = O / f"{n}.{m}"
        i = "\n".join([f"{f} 44100 {m} {k} {len(c['score'])} {o}.m {o}.u"] + [f"{q['start']} {q['end']} {q['pitch']}" for q in c["score"]])
        l = subprocess.run([R / "cpp/pn", R / "cpp/basic_pitch_nmp.onnx"], input=i, text=True, capture_output=True, check=True).stdout
        hit = "hit=1" in l
        y = np.fromfile(f"{o}.m", np.float32)
        y = np.pad(y, (0, max(0, len(x) - len(y))))[: len(x)]
        z = x - S[j] + y if hit else x
        out.append(dict(system="split_" + m, name=n, hit=hit, stem=NAMES[j], **score(c, resample_poly(z, 160, 441), None)))
    return out


def song_rows(n, x, S):
    I = O / f"{n}.f32"
    x.tofile(I)
    L = run(I, O / f"junk_{n}.f32")
    c = [r for r in L if r[2] - r[1] >= 0.3 and 2 < (r[1] + r[2]) / 2 < 8 and 48 <= r[3] <= 84 and not near(L, r[1], r[2], r[3] + UP)]
    c.sort(key=lambda r: -r[4])
    out = []
    for r in [c[i] for i in sorted({int(q * len(c) / 8) for q in (1, 3, 5, 7)})] if c else []:
        a, b, p = r[1:4]
        j = choose(S, a, b, p)
        s = O / f"{n}_stem{j}.f32"
        S[j].tofile(s)
        M = run(s, O / f"junk_{n}.f32")
        g = [u for u in M if abs(u[3] - p) < 0.6 and min(u[2], b) - max(u[1], a) > 0.5 * (b - a)]
        for way in ("direct", "split"):
            f = O / f"{n}_{int(r[0])}_{way}.f32"
            if way == "direct":
                run(I, f, (int(r[0]), UP))
                y = np.fromfile(f, np.float32)
            elif g:
                q = max(g, key=lambda u: min(u[2], b) - max(u[1], a))
                run(s, f, (int(q[0]), UP))
                y = x - S[j] + np.fromfile(f, np.float32)[: len(x)]
            else:
                y = x
            y.astype(np.float32).tofile(f)
            N = run(f, O / f"junk_{n}.f32")
            ot = [u for u in L if u[0] != r[0]]
            dn, do = (comb(y, a, b, z) - comb(x, a, b, z) for z in (p + UP, p))
            d1 = near(N, a, b, p + UP) and not near(N, a, b, p)
            out.append(dict(song=n, way=way, note=int(r[0]), start=a, end=b, midi=p, stem=NAMES[j], hit=way == "direct" or bool(g), detector=d1, spectrum=bool(dn >= 3 and do <= -3), new_db=round(dn, 1), old_db=round(do, 1), others=sum(near(N, u[1], u[2], u[3]) for u in ot), of=len(ot)))
    return out


def song(n):
    if n.startswith("ace"):
        x = sf.read(G / f"cut_{n}.flac", dtype="float32")[0]
        S = stems("cut_" + n if (G / f"stems_cut_{n}.flac").exists() else n)
    else:
        x = np.fromfile(R / f"out/songs/{n}.f32", np.float32)
        S = stems(n)
    return song_rows(n, x, np.stack([np.pad(s, (0, max(0, len(x) - len(s))))[: len(x)] for s in S]))


C = [c for f in ("cases.json", "cases_voice.json") for c in json.loads((D / f).read_text()) if c["mix"] == "drums"]
W = R / os.environ.get("SPLIT_RESULTS", "results_split")
W.mkdir(exist_ok=True)
SONGS = [f"{s}{i}" for s in ("suno", "udio") for i in range(1, 6)] + [f"ace{i}" for i in range(1, 5)]
SONGS = [s for s in SONGS if not s.startswith("ace") or (G / f"cut_{s}.flac").exists()]
if sys.argv[1] == "known":
    with ThreadPoolExecutor(3) as ex:
        A = [r for q in ex.map(known, C) for r in q]
    (W / "known.json").write_text(json.dumps(A, indent=1))
    P = {(r["system"], r["name"]): r["mute"] for f in ("results/local.json", "results_voice/local.json") for r in json.loads((R / f).read_text()) if "mute" in r}
    for m in ("app", "guided", "score"):
        for tag, q in (("all", C), ("instruments", [c for c in C if not c["name"].startswith("s")]), ("singing", [c for c in C if c["name"].startswith("s")])):
            s = np.array([next(r["mute"] for r in A if r["system"] == "split_" + m and r["name"] == c["name"]) for c in q])
            d = np.array([P["pitchnet_" + m, c["name"]] for c in q])
            p = np.array([c["name"][:2] + str(c["piece"]) for c in q])
            print(m, tag, len(q), "| direct %.1f | split %.1f | gain %.1f" % (np.median(d), np.median(s), np.median(s - d)), boot(s - d, p), "better in", int((s > d).sum()), "missed", sum(not r["hit"] for r in A if r["system"] == "split_" + m and r["name"] in {c["name"] for c in q}))
else:
    with ThreadPoolExecutor(3) as ex:
        B = [r for q in ex.map(song, SONGS) for r in q]
    (W / "songs.json").write_text(json.dumps(B, indent=1))
    for g in ("suno", "udio", "ace"):
        for w in ("direct", "split"):
            q = [r for r in B if r["song"].startswith(g) and r["way"] == w]
            if not q:
                continue
            print(g, w, len(q), "edits | detector", sum(r["detector"] for r in q), "| spectrum", sum(r["spectrum"] for r in q), "| both", sum(r["detector"] and r["spectrum"] for r in q), "| missed", sum(not r["hit"] for r in q), "| other notes kept %.0f %%" % (100 * np.median([r["others"] / r["of"] for r in q])))
