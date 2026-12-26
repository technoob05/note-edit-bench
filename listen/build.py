import base64, json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / "bench"))
from score import D, R, fit
C = {c["name"]: c for c in json.loads((D / "cases.json").read_text())}


def mp3(x):
    b = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", "16000", "-ac", "1", "-i", "-", "-b:a", "96k", "-f", "mp3", "-"], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return "data:audio/mpeg;base64," + base64.b64encode(b).decode()


out = []
for k in range(1, 7):
    n = f"p{k}_melody_drums"
    c = C[n]
    z = np.load(D / f"{n}.npz")
    x, e, u = (z[q].astype(np.float64) for q in ("mix", "note", "up"))
    p = resample_poly(np.fromfile(R / f"out/{n}.score.u", np.float32), 160, 441)
    s = np.load(R / f"colab/out/notesep_{n}.npz")
    a = round(float(s["w"]) * 16000)
    est, solo = (fit(np.concatenate([np.zeros(a), s[q].astype(np.float64)]), len(x)) for q in ("est", "solo"))
    t = next(q for q in c["score"] if q["id"] == c["target"])
    i = int(max(0, t["start"] - 2) * 16000)
    cut = slice(i, i + 5 * 16000)
    f = np.minimum(1, np.minimum(np.arange(80000), np.arange(80000)[::-1]) / 800)
    w = lambda y: mp3(fit(y, len(x))[cut] * f)
    out.append(dict(id=f"p{k}", ref=w(x - e + u), v=dict(dung=w(x - e + u), pitchnet=w(p), notesep=w(x - est + solo))))
(H / "nghe-thu.html").write_text((H / "page.html").read_text().replace("/*DATA*/", json.dumps(out)))
