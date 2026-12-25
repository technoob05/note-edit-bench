import os, subprocess
from pathlib import Path
H = Path(__file__).resolve().parent
O = Path(os.environ.get("RESULTS_DIR", "/content/results"))
O.mkdir(parents=True, exist_ok=True)
log = open(O / "log.txt", "w")


def sh(c):
    r = subprocess.run(c, shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log.write(f"$ {c}\n{r.stdout[-6000:]}\nexit {r.returncode}\n")
    log.flush()
    print("exit", r.returncode, c[:80], r.stdout[-400:], flush=True)


sh("nvidia-smi -L; python -V; pip -q install uv")
sh("git clone -q --depth 1 https://github.com/ben2002chou/notesep /content/notesep; cd /content/notesep; git rev-parse HEAD; uv venv -q -p 3.12 /content/ns; uv pip install -q -p /content/ns/bin/python . && /content/ns/bin/notesep download")
for k in range(12):
    sh(f"/content/ns/bin/python {H}/notesep_run.py {H}/in {O} {k}")
sh("pip -q install 'spansynth-edit[diffusers] @ git+https://github.com/mimbres/spansynth-edit.git' ; pip list 2>/dev/null | grep -iE 'diffusers|torch |spansynth'")
sh(f"python {H}/span_run.py {H}/in {O}")
