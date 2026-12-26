import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.signal import istft, resample_poly, stft
from score import D, R, score
O = R / "out"
O.mkdir(exist_ok=True)
T = sys.argv[1] if len(sys.argv) > 1 else ""
cases = json.loads((D / f"cases{T}.json").read_text())


def mask(c):
    x = np.load(D / f"{c['name']}.npz")["mix"].astype(np.float64)
    f, t, X = stft(x, 16000, nperseg=2048, noverlap=1536)
    total, mine = 0, None
    for n in c["score"]:
        f0 = 440 * 2 ** ((n["pitch"] - 69) / 12)
        h = np.maximum(1, np.round(f / f0))
        w = (np.exp(-0.5 * ((f - h * f0) / 12) ** 2) / h)[:, None] * ((t >= n["start"] - 0.03) & (t <= n["end"] + 0.15))
        total = total + w
        if n["id"] == c["target"]:
            mine = w
    e = istft(X * mine / (total + 1e-3), 16000, nperseg=2048, noverlap=1536)[1][: len(x)]
    return x - np.pad(e, (0, len(x) - len(e)))


def pn(mode, part):
    inp = []
    for c in part:
        s = c["score"]
        k = [n["id"] for n in s].index(c["target"])
        o = f"{O}/{c['name']}.{mode}"
        inp.append(f"{D}/{c['name']}.f32 44100 {mode} {k} {len(s)} {o}.m {o}.u")
        inp += [f"{n['start']} {n['end']} {n['pitch']}" for n in s]
    return subprocess.run([R / "cpp/pn", R / "cpp/basic_pitch_nmp.onnx"], input="\n".join(inp), text=True, capture_output=True, check=True).stdout


rows = []
for c in cases:
    z = np.load(D / f"{c['name']}.npz")
    x, e, u = (z[k].astype(np.float64) for k in ("mix", "note", "up"))
    for s, m, p in (("nothing", x, None if T else x), ("oracle", x - e, None if T else x - e + u), ("mask", mask(c), None)):
        rows.append(dict(system=s, name=c["name"], **score(c, m, p)))
with ThreadPoolExecutor(4) as ex:
    log = "".join(ex.map(lambda a: pn(*a), [(m, cases[i::6]) for m in ("score", "app", "guided") for i in range(6)]))
(R / f"results/pitchnet{T}.log").write_text(log.replace(str(D) + "/", ""))
hit = {(l.split()[0].split("/")[-1][:-4], l.split()[1]): "hit=1" in l for l in log.splitlines()}
for c in cases:
    for m in ("score", "app", "guided"):
        y = [resample_poly(np.fromfile(O / f"{c['name']}.{m}.{q}", np.float32), 160, 441) for q in "mu"]
        rows.append(dict(system="pitchnet_" + m, name=c["name"], hit=hit[c["name"], m], **score(c, y[0], None if T else y[1])))
(R / f"results{T}/local.json").write_text(json.dumps(rows))
