import json, sys
import numpy as np
from score import D, R, boot
V = sys.argv[1] if len(sys.argv) > 1 else ""
C = {c["name"]: c for c in json.loads((D / f"cases{V}.json").read_text())}
rows = [r for f in sorted((R / f"results{V}").glob("*.json")) if f.name != "table.json" for r in json.loads(f.read_text())]
T = {}
for s in dict.fromkeys(r["system"] for r in rows):
    q = {r["name"]: r for r in rows if r["system"] == s}
    for k in ("mute", "mute_spec", "by_mute", "up2_spec", "by_up2"):
        line = []
        for m in ("own", "band", "drums"):
            n = [a for a in C if C[a]["mix"] == m and k in q.get(a, {})]
            if not n:
                continue
            v = np.array([q[a][k] for a in n])
            p = np.array([C[a]["piece"] for a in n])
            T[f"{s}|{k}|{m}"] = [round(float(np.median(v)), 1), boot(v, p), len(v)]
            line.append(f"{m} {np.median(v):6.1f} {boot(v, p)} n={len(v)}")
        if line:
            print(f"{s:15s}{k:10s}", " | ".join(line))
    if s in ("nothing", "oracle"):
        continue
    a = [n for n in C if C[n]["mix"] == "own" and n in q]
    d = np.array([q[n]["mute"] - q[n[:-3] + "drums"]["mute"] for n in a])
    T[f"{s}|drop"] = [round(float(np.median(d)), 1), boot(d, np.array([C[n]["piece"] for n in a]))]
    print(f"{s:15s}drop own to drums", T[f"{s}|drop"], "missed", sum(q[n].get("hit") is False for n in q))
    for kind in dict.fromkeys(c["kind"] for c in C.values()):
        T[f"{s}|{kind}"] = round(float(np.median([q[n]["mute"] for n in q if C[n]["mix"] == "drums" and C[n]["kind"] == kind])), 1)
    print(" " * 15 + "in drums mix:", {k: T[f"{s}|{k}"] for k in dict.fromkeys(c["kind"] for c in C.values())})
(R / f"results{V}/table.json").write_text(json.dumps(T, indent=1))
