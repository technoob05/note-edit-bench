import sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from score import R
from songs_edit import SR, UP, comb, near, run
O = R / "out/ai"
K = int(sys.argv[1])
x = np.fromfile(O / "song.f32", np.float32)
S = sf.read(R / "colab/out/stems_demo.flac", dtype="float32")[0].T * 2
L = run(O / "song.f32", O / f"junk{K}.f32")
r = next(q for q in L if int(q[0]) == K)
a, b, p = r[1:4]
j = int(np.argmax([comb(s, a, b, p) for s in S]))
f = O / f"stem{K}.f32"
S[j].tofile(f)
M = run(f, O / f"junk{K}.f32")
g = max((u for u in M if abs(u[3] - p) < 0.6), default=None, key=lambda u: min(u[2], b) - max(u[1], a))
if g is None:
    sys.exit(f"{K} not found in the stem")
run(f, O / f"stem_edit{K}.f32", (int(g[0]), UP))
y = x - S[j] + np.fromfile(O / f"stem_edit{K}.f32", np.float32)[: len(x)]
y.tofile(O / f"split{K}.f32")
run(O / "song.f32", O / f"direct{K}.f32", (K, UP))
for tag, z in (("split", y), ("direct", np.fromfile(O / f"direct{K}.f32", np.float32))):
    z.tofile(O / f"q{K}.f32")
    N = run(O / f"q{K}.f32", O / f"junk{K}.f32")
    ot = [u for u in L if u[0] != r[0]]
    print(K, "%.2f-%.2f midi %.0f" % (a, b, p), tag, "stem", ("drums", "bass", "other", "vocals")[j], "new found", near(N, a, b, p + UP), "old gone", not near(N, a, b, p), "others", sum(near(N, u[1], u[2], u[3]) for u in ot), "of", len(ot), "new %.1f dB old %.1f dB" % tuple(comb(z, a, b, q) - comb(x, a, b, q) for q in (p + UP, p)), "peak %.2f" % abs(z).max())
if len(sys.argv) > 2:
    n = int(float(sys.argv[3]) * 48000)
    w = np.ones(124800)
    w[:960] = np.linspace(0, 1, 960)
    w[-4800:] = np.linspace(1, 0, 4800)
    for name, z in (("goc", x), ("sua", y)):
        sf.write(Path(sys.argv[2]) / f"{name}.wav", np.clip(resample_poly(z, 160, 147)[n : n + 124800] * 0.8 * w, -1, 1), 48000)
