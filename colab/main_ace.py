import os, subprocess, time
from pathlib import Path
H = Path(__file__).resolve().parent
O = Path(os.environ.get("RESULTS_DIR", "/content/results"))
O.mkdir(parents=True, exist_ok=True)
log = ""


def sh(c):
    global log
    t = time.time()
    r = subprocess.run(c, shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log += f"$ {c[:200]}\n{r.stdout[-1500:]}\nexit {r.returncode} {time.time() - t:.0f} s\n"
    (O / "log_ace.txt").write_text(log)
    print("exit", r.returncode, c[:80], r.stdout[-300:], flush=True)


SPLIT = '''
import sys, numpy as np, soundfile as sf, torch
from pathlib import Path
from demucs.pretrained import get_model
from demucs.apply import apply_model
m = get_model("htdemucs").cuda().eval()
for f in sorted(Path(sys.argv[1]).glob("*.flac")):
    o = Path(sys.argv[2]) / f"stems_{f.stem}.flac"
    if o.exists():
        continue
    x, sr = sf.read(f, always_2d=True)
    assert sr == 44100
    x = torch.tensor(np.repeat(x.mean(1, keepdims=True), 2, 1).T, dtype=torch.float32)
    s = x.std() + 1e-8
    torch.manual_seed(0)
    y = apply_model(m, (x / s)[None].cuda(), shifts=1, split=True, overlap=0.25)[0].cpu() * s
    sf.write(o, np.clip(y.mean(1).numpy().T * 0.5, -1, 1), 44100, subtype="PCM_24")
    print(f.stem, flush=True)
'''
GEN = '''
import json, shutil, sys
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music
d = AceStepHandler(); print(d.initialize_service(project_root="/content/ace", config_path="acestep-v15-turbo", device="cuda"))
V = "[Verse]\\nĐêm nay thành phố lên đèn\\nMình ngồi nghe tiếng mưa quen\\n[Chorus]\\nHát lên cho hết ưu phiền\\nNgày mai nắng lại dịu êm"
W = "[Verse]\\nI found a melody inside my head\\nIt kept me dancing when I should be in bed\\n[Chorus]\\nOne note away, one note away\\nTurn it around and make it stay"
J = [("ace1", "slow Vietnamese pop ballad, piano, strings, female singer", V, False, 76), ("ace2", "upbeat pop song, electric guitar, synth, drums, male singer", W, False, 118), ("ace3", "jazz piano trio, piano, upright bass, brushed drums", "[Instrumental]", True, 104), ("ace4", "indie surf rock, clean electric guitar melody, bass, drums", "[Instrumental]", True, 126)]
for n, p, l, i, b in J:
    r = generate_music(d, LLMHandler(), GenerationParams(caption=p, instrumental=i, lyrics=l, bpm=b, duration=40, inference_steps=8, seed=1, thinking=False, use_cot_metas=False, use_cot_caption=False, use_cot_language=False), GenerationConfig(batch_size=1, audio_format="flac", use_random_seed=False, seeds=[1]), save_dir="/content/res")
    print(n, r.success, r.error, flush=True); shutil.copy(r.audios[0]["path"], f"{sys.argv[1]}/{n}.flac")
'''
Path("/content/split.py").write_text(SPLIT)
Path("/content/gen.py").write_text(GEN)
sh("nvidia-smi -L; pip -q install demucs soundfile uv 2>&1 | tail -3; pip list 2>/dev/null | grep -i demucs")
sh(f"python /content/split.py {H}/in_demo {O}")
sh("git clone -q https://github.com/ACE-Music/ACE-Step-1.5 /content/ace && cd /content/ace && git fetch -q --depth 1 origin 2e59c9d00d62c86ddb3d3b779203a20663f001f7 && git checkout -q FETCH_HEAD && uv sync -q -p 3.11")
sh(f"mkdir -p /content/ace_out /content/ace_cut; cp /content/gen.py /content/ace/gen.py; cd /content/ace && MPLBACKEND=Agg .venv/bin/python gen.py /content/ace_out;  for n in 1 2 3 4; do ffmpeg -v error -y -ss 10 -t 10 -i /content/ace_out/ace$n.flac -ac 1 -ar 44100 /content/ace_cut/ace$n.flac; cp /content/ace_out/ace$n.flac {O}/ace$n.flac; cp /content/ace_cut/ace$n.flac {O}/cut_ace$n.flac; done")
sh(f"python /content/split.py /content/ace_cut {O}")
sh("git clone -q --depth 1 https://github.com/ben2002chou/notesep /content/notesep; cd /content/notesep; uv venv -q -p 3.12 /content/ns; uv pip install -q -p /content/ns/bin/python . && /content/ns/bin/notesep download; uv pip install -q -p /content/ns/bin/python soundfile")
for k in range(12):
    sh(f"/content/ns/bin/python {H}/notesep_run.py {H}/in_voice {O} {k}")
(O / "done_ace.txt").write_text("done")
time.sleep(120)
