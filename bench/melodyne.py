import json
import numpy as np
import soundfile as sf
from scipy.signal import correlate, resample_poly
from hear import disturbed, outputs
from score import D, R, fit, score

rows = []
for c in json.loads((D / "cases.json").read_text()):
    f = R / f"listen/melodyne/{c['name'].split('_')[0]}_melodyne.wav"
    if not c["name"].endswith("_melody_drums") or int(c["name"].split("_")[0][1:]) > 6:
        continue
    z = np.load(D / f"{c['name']}.npz")
    x, e, u = (z[k].astype(float) for k in ("mix", "note", "up"))
    y, sr = sf.read(f, always_2d=True) if f.exists() else (x[:, None], 16000)
    g = np.gcd(16000, sr)
    y = fit(resample_poly(y.mean(1), 16000 // g, sr // g), len(x))
    k = correlate(y, x, "full", "fft")[len(x) - 801 : len(x) + 800]
    lag = int(k.argmax()) - 800
    y = fit(y[lag:] if lag >= 0 else np.concatenate([np.zeros(-lag), y]), len(x))
    note = next(n for n in c["score"] if n["id"] == c["target"])
    tools = {s: v[1] for s, v in outputs(c, x).items() if s in ("nothing", "pitchnet_score", "notesep")} | ({"melodyne": y} if f.exists() else {})
    if not f.exists():
        rows.append(dict(system="melodyne", name=c["name"], found=False))
        print(f"{c['name']:18s}melodyne        note not shown as a separate object")
    for s, v in tools.items():
        q = score(c, None, v)
        rows.append(dict(system=s, name=c["name"], shift=lag if s == "melodyne" else 0, disturbed=disturbed(x - e + u, v, note["start"], note["end"]), **q))
        print(f"{c['name']:18s}{s:16s}" + " ".join(f"{a} {b:.1f}" for a, b in rows[-1].items() if a not in ("system", "name")))
if rows:
    (R / "results_hear/melodyne.json").write_text(json.dumps(rows))
else:
    print("no exports yet")
