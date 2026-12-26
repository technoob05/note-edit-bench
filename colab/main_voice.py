import os, subprocess, time
from pathlib import Path
H = Path(__file__).resolve().parent
O = Path(os.environ.get("RESULTS_DIR", "/content/results"))
O.mkdir(parents=True, exist_ok=True)
sh = lambda c: subprocess.run(c, shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout[-1500:]
log = sh("nvidia-smi -L; pip -q install uv; git clone -q --depth 1 https://github.com/ben2002chou/notesep /content/notesep; cd /content/notesep; git rev-parse HEAD; uv venv -q -p 3.12 /content/ns; uv pip install -q -p /content/ns/bin/python . && /content/ns/bin/notesep download")
for k in range(12):
    log += sh(f"/content/ns/bin/python {H}/notesep_run.py {H}/in_voice {O} {k}")
    (O / "log_voice.txt").write_text(log)
print(log[-800:], flush=True)
time.sleep(150)
