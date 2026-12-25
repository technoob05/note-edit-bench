import json, subprocess
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
import soundfile as sf
R = Path(__file__).resolve().parents[1]
D = R / "data"
SR = 44100
N = SR * 11
LEAD = [73, 40, 65, 56, 71, 68, 11, 0]
CHORD = [0, 4, 25, 16, 0, 24, 4, 25]
BASS = [33, 32, 33, 38, 32, 33, 32, 33]
PROG = [[0, 5, 3, 4], [0, 3, 4, 0], [5, 3, 0, 4], [0, 2, 3, 4]]
SCALE = [0, 2, 4, 5, 7, 9, 11]


def deg(root, d):
    return root + 12 * (d // 7) + SCALE[d % 7]


def piece(k):
    g = np.random.default_rng(k)
    beat = 60 / float(g.integers(92, 108))
    root = int(g.integers(-3, 4))
    notes = []

    def add(part, bank, prog, key, t, dur, vel):
        notes.append(dict(part=part, bank=bank, prog=prog, key=int(key), start=0.2 + t * beat, dur=dur * beat * 0.95, vel=vel))

    d = 14 + int(g.integers(0, 3))
    for bar, c in enumerate(PROG[k % 4]):
        for h in (0, 2):
            t = bar * 4 + h
            add("bass", 0, BASS[k - 1], deg(36 + root, c), t, 1.5, 0.8)
            add("bass", 0, BASS[k - 1], deg(36 + root, c), t + 1.5, 0.5, 0.65)
            for j in (0, 2, 4):
                add("chord", 0, CHORD[k - 1], deg(48 + root, c + j), t, 1.8, 0.6)
        for j in (2, 4):
            add("pad", 0, 48, deg(60 + root, c + j), bar * 4, 3.9, 0.35)
        t = 0.0
        while t < 4:
            L = min(float(g.choice([0.5, 1.0, 1.0])), 4 - t)
            d = int(np.clip(d + g.integers(-2, 3), 10, 19))
            add("lead", 0, LEAD[k - 1], deg(48 + root, d), bar * 4 + t, L, 0.8)
            t += L
        for b in range(8):
            add("drum", 128, 0, 42, bar * 4 + b / 2, 0.2, 0.45)
        for b in (0, 2):
            add("drum", 128, 0, 36, bar * 4 + b, 0.3, 0.85)
            add("drum", 128, 0, 38, bar * 4 + b + 1, 0.3, 0.75)
    pick = {}
    lead = [i for i, n in enumerate(notes) if n["part"] == "lead" and 3 < n["start"] < 7]
    pick["melody"] = int(g.choice(lead))
    t0 = float(g.choice(sorted({n["start"] for n in notes if n["part"] == "chord" and 2.5 < n["start"] < 7})))
    pick["chord"] = [i for i, n in enumerate(notes) if n["part"] == "chord" and n["start"] == t0][1]
    pick["octave"] = [i for i, n in enumerate(notes) if n["part"] == "bass" and n["start"] == t0][0]
    return notes, pick


def down(x):
    return resample_poly(x, 160, 441).astype(np.float32)


def main():
    raw = D / "raw"
    raw.mkdir(exist_ok=True, parents=True)
    jobs, plan = [], []
    for k in range(1, 9):
        notes, pick = piece(k)
        plan.append((k, notes, pick))
        for i, n in enumerate(notes):
            for up in (0, 2) if i in pick.values() else (0,):
                jobs.append(f"{n['bank']} {n['prog']} {n['key'] + up} {n['vel']} {n['dur']} 0.8 {raw}/{k}_{i}_{up}.f32")
    subprocess.run([R / "cpp/synth", R / "GeneralUser.sf2", str(SR)], input="\n".join(jobs), text=True, check=True)
    cases = []
    for k, notes, pick in plan:
        def add(y, i, up=0):
            x = np.fromfile(raw / f"{k}_{i}_{up}.f32", np.float32)
            a = int(notes[i]["start"] * SR)
            y[a : a + len(x)] += x[: N - a]
            return y
        bus = {p: np.zeros(N) for p in ("lead", "chord", "bass", "pad", "drum")}
        for i, n in enumerate(notes):
            add(bus[n["part"]], i)
        g = 0.6 / np.abs(sum(bus.values())).max()
        for kind, i in pick.items():
            e, u = g * add(np.zeros(N), i), g * add(np.zeros(N), i, 2)
            for mix in ("own", "band", "drums"):
                parts = [notes[i]["part"]] if mix == "own" else [p for p in bus if mix == "drums" or p != "drum"]
                x = g * sum(bus[p] for p in parts)
                name = f"p{k}_{kind}_{mix}"
                x.astype(np.float32).tofile(D / f"{name}.f32")
                sf.write(D / f"{name}.wav", x, SR, subtype="FLOAT")
                sf.write(D / f"{name}_16k.wav", down(x), 16000, subtype="FLOAT")
                np.savez(D / f"{name}.npz", mix=down(x), note=down(e), up=down(u))
                sc = [dict(id=str(j), pitch=n["key"], start=n["start"], end=n["start"] + n["dur"], prog=n["prog"]) for j, n in enumerate(notes) if n["part"] in parts and n["part"] != "drum"]
                cases.append(dict(name=name, piece=k, kind=kind, mix=mix, target=str(i), score=sc))
    (D / "cases.json").write_text(json.dumps(cases))
    print(len(cases), "cases; most pitched notes", max(len(c["score"]) for c in cases))


if __name__ == "__main__":
    main()
