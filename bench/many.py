import json
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import numpy as np, soundfile as sf
from score import R
from songs_edit import UP, comb, near, run
O = R / "out/many"
O.mkdir(parents=True, exist_ok=True)
B = defaultdict(list)
for r in json.loads((R / "results_split/songs.json").read_text()):
    if r["way"] == "direct":
        B[r["song"]].append(r)


def song(n):
    src = O / f"{n}_in.f32"
    x = sf.read(R / f"colab/out/cut_{n}.flac", dtype="float32")[0] if n.startswith("ace") else np.fromfile(R / f"out/songs/{n}.f32", np.float32)
    x.astype(np.float32).tofile(src)
    L = run(src, O / f"{n}_junk.f32")
    ids = {r["note"] for r in B[n]}
    f = O / f"{n}_all.f32"
    run(src, f, [v for i in sorted(ids) for v in (i, UP)])
    y = np.fromfile(f, np.float32)
    N = run(f, O / f"{n}_junk2.f32")
    rows = []
    for r in B[n]:
        a, b, p = next((q[1], q[2], q[3]) for q in L if int(q[0]) == r["note"])
        dn, do = (comb(y, a, b, z) - comb(x, a, b, z) for z in (p + UP, p))
        d = near(N, a, b, p + UP) and not near(N, a, b, p)
        rows.append(dict(song=n, note=r["note"], alone=r["detector"] and r["spectrum"], together=bool(d and dn >= 3 and do <= -3)))
    rest = [q for q in L if int(q[0]) not in ids]
    return rows, sum(near(N, q[1], q[2], q[3]) for q in rest), len(rest)


with ThreadPoolExecutor(3) as ex:
    A = dict(zip(B, ex.map(song, B)))
rows = [r for v in A.values() for r in v[0]]
W = R / "results_many"
W.mkdir(exist_ok=True)
(W / "many.json").write_text(json.dumps({"notes": rows, "others": {k: v[1:] for k, v in A.items()}}, indent=1))
text = "\n".join([
    f"notes {len(rows)} | alone {sum(r['alone'] for r in rows)} | together {sum(r['together'] for r in rows)}",
    f"together only {sum(r['together'] and not r['alone'] for r in rows)} | alone only {sum(r['alone'] and not r['together'] for r in rows)}",
    f"songs {len(A)} | every chosen note right {sum(all(r['together'] for r in v[0]) for v in A.values())}",
    f"other notes still found {sum(v[1] for v in A.values())} of {sum(v[2] for v in A.values())}",
])
(W / "table.txt").write_text(text + "\n")
print(text)
