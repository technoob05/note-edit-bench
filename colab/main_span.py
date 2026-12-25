import subprocess, time
from pathlib import Path
import os
H = Path(__file__).resolve().parent
O = Path(os.environ.get("RESULTS_DIR", "/content/results"))
O.mkdir(parents=True, exist_ok=True)
subprocess.run("pip -q install 'spansynth-edit[diffusers] @ git+https://github.com/mimbres/spansynth-edit.git'", shell=True)
r = subprocess.run(f"python {H}/span_run.py {H}/in {O} 43", shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
(O / "log_span.txt").write_text(r.stdout[-3000:])
print(r.stdout[-300:], flush=True)
time.sleep(150)
