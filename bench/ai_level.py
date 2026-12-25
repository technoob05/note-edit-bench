import numpy as np
from score import R
O = R / "out/ai"
x = np.fromfile(O / "song.f32", np.float32).astype(float)
for k, a, b in ((32, 4.69, 5.39), (46, 6.56, 7.08), (53, 7.63, 8.31)):
    y = np.fromfile(O / f"e{k}.f32", np.float32).astype(float)
    s = slice(int(a * 44100), int(b * 44100))
    r = lambda v: 20 * np.log10(np.sqrt(np.mean(v**2)) + 1e-12)
    print(k, "change against the mix while the note sounds: %.1f dB" % (r((y - x)[s]) - r(x[s])), "peak %.2f" % abs(y).max())
