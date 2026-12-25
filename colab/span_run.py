import json, sys, time
from pathlib import Path
import numpy as np, torch
from scipy.signal import resample_poly
from diffusers import DiffusionPipeline
I, O = Path(sys.argv[1]), Path(sys.argv[2])
cases = json.loads((I / "cases.json").read_text())
pipe = DiffusionPipeline.from_pretrained("mimbres/spansynth-edit", custom_pipeline="pipeline", trust_remote_code=True).to("cuda")
t0 = time.time()
from math import gcd
for c in cases[int(sys.argv[3]) if len(sys.argv) > 3 else 0 :]:
    out = {}
    for e in ("mute", "up2"):
        torch.manual_seed(0)
        r = pipe(audio=str(I / f"{c['name']}.flac"), midi=str(I / f"{c['name']}_{e}.mid"), duration=11.0, edit_start=c["edit"][0], edit_end=c["edit"][1])
        y = np.asarray(r.audios[0, 0], np.float64)
        g = gcd(16000, int(r.sample_rate))
        out[e] = resample_poly(y, 16000 // g, int(r.sample_rate) // g).astype(np.float32)
        out[e + "_span"] = np.array(r.edit_interval, np.float64)
    np.savez_compressed(O / f"span_{c['name']}.npz", **out)
print("spansynth", len(cases), "cases", round(time.time() - t0), "s", flush=True)
