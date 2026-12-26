import json, sys, time
from pathlib import Path
import numpy as np
import soundfile as sf
from notesep import NoteSep
I, O, k = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
cases = json.loads((I / "cases.json").read_text())[k::12]
model = NoteSep(device="auto")
t0 = time.time()
for c in cases:
    f = O / f"notesep_{c['name']}.npz"
    if f.exists():
        continue
    t = next(n for n in c["score"] if n["id"] == c["target"])
    w = max(0.0, t["start"] - 1.8)
    T = sf.info(str(I / f"{c['name']}.flac")).duration
    sc = [dict(id=n["id"], pitch=int(round(n["pitch"])), start=n["start"], end=min(n["end"], T)) for n in c["score"] if n["start"] < T - 0.05]
    b = model.separate(str(I / f"{c['name']}.flac"), sc, window_start=w, window_seconds=5.0)
    ids = [str(n["id"]) for n in b.notes]
    i = ids.index(c["target"])
    solo = b.render({**{q: {"mute": True} for q in ids if q != c["target"]}, c["target"]: {"pitchShift": 2}})
    np.savez_compressed(f, w=w, est=np.asarray(b.stems[i], np.float32), total=np.asarray(b.render(), np.float32).ravel(), solo=np.asarray(solo, np.float32).ravel(), sr=b.sample_rate)
    print(c["name"], len(ids), "notes", round(time.time() - t0), "s", flush=True)
