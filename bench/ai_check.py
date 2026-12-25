import numpy as np
from score import R
O = R / "out/ai"
rd = lambda f: [tuple(map(float, l.split())) for l in open(O / f)]
x = np.fromfile(O / "song.f32", np.float32)
a = rd("notes.txt")
for k, s in ((32, 3), (46, 3), (34, 3), (53, 3)):
    y = np.fromfile(O / f"e{k}.f32", np.float32)
    d = np.flatnonzero(y != x) / 44100
    n = next(q for q in a if q[0] == k)
    b = rd(f"n{k}.txt")
    near = lambda q, L, p: any(abs(r[3] - p) < 0.6 and min(r[2], q[2]) - max(r[1], q[1]) > 0.5 * (q[2] - q[1]) for r in L)
    others = [q for q in a if q[0] != k]
    print(k, f"{n[1]:.2f}-{n[2]:.2f}s midi {n[3]:.1f} to {n[3]+s:.1f} | changed {d.min():.2f}-{d.max():.2f}s | new pitch found {near(n, b, n[3]+s)} old gone {not near(n, b, n[3])} | other notes found again {sum(near(q, b, q[3]) for q in others)}/{len(others)}")
