import json, sys
import numpy as np
from score import D, R, fit, score
O = R / "colab/out"
V = sys.argv[1] if len(sys.argv) > 1 else ""
rows = []
for c in json.loads((D / f"cases{V}.json").read_text()):
    x = np.load(D / f"{c['name']}.npz")["mix"].astype(np.float64)
    f = O / f"notesep_{c['name']}.npz"
    if f.exists():
        z = np.load(f)
        a = round(float(z["w"]) * 16000)
        est, tot, solo = (fit(np.concatenate([np.zeros(a), z[k].astype(np.float64)]), len(x)) for k in ("est", "total", "solo"))
        rows.append(dict(system="notesep", name=c["name"], **score(c, x - est, None if V else x - est + solo)))
        win = np.zeros(len(x))
        win[a : a + len(z["est"])] = 1
        rows.append(dict(system="notesep_sum", name=c["name"], **score(c, np.where(win, tot - est, x), None if V else np.where(win, tot - est + solo, x))))
    f = O / f"span_{c['name']}.npz"
    if f.exists():
        z = np.load(f)
        rows.append(dict(system="spansynth", name=c["name"], **score(c, z["mute"], z["up2"])))
(R / f"results{V}/remote.json").write_text(json.dumps(rows))
print({s: sum(r["system"] == s for r in rows) for s in ("notesep", "notesep_sum", "spansynth")})
