import json, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
from notesep import NoteSep
I, O = Path(sys.argv[1]), Path(sys.argv[2])
cases = json.loads((I / "cases.json").read_text())
model = NoteSep(device="auto")
t0 = time.time()
for c in cases:
    sc = [{k: n[k] for k in ("id", "pitch", "start", "end")} for n in c["score"]]
    b = model.separate(str(I / f"{c['name']}.flac"), sc)
    ids = [str(n["id"]) for n in b.notes]
    t = ids.index(c["target"])
    est = np.asarray(b.stems[t], np.float64)
    others = {i: {"mute": True} for i in ids if i != c["target"]}
    solo = np.asarray(b.render({**others, c["target"]: {"pitchShift": 2}}), np.float64).ravel()
    np.savez_compressed(O / f"notesep_{c['name']}.npz", mute=np.asarray(b.render({c["target"]: {"mute": True}}), np.float32).ravel(),
                        up2=np.asarray(b.render({c["target"]: {"pitchShift": 2}}), np.float32).ravel(), est=est.astype(np.float32), solo=solo.astype(np.float32), sr=b.sample_rate)
print("notesep", len(cases), "cases", round(time.time() - t0), "s", flush=True)
