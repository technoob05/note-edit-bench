import json, subprocess, urllib.request
from score import D
X = D / "ext"
api = "https://datasets-server.huggingface.co/"
rows = lambda d, s, o=0: json.load(urllib.request.urlopen(f"{api}rows?dataset={d}&config=default&split={s}&offset={o}&length=100"))["rows"]
first = lambda d: json.load(urllib.request.urlopen(f"{api}first-rows?dataset={d}&config=default&split=train"))["rows"]
get = lambda u, f: f.exists() or urllib.request.urlretrieve(u, f)
info = {}
for d, tag in (("humair025/suno-audio", "suno"), ("mrfakename/udio-30s", "udio")):
    seen, n = set(), 0
    for r in first(d):
        r = r["row"]
        who = r.get("handle") or r["id"]
        if who in seen or float(r.get("duration") or 30) < 25:
            continue
        seen.add(who)
        n += 1
        get(r["audio"][0]["src"], X / f"{tag}{n}.src")
        info[f"{tag}{n}"] = {k: r.get(k) for k in ("id", "title", "tags", "model_name")}
        if n == 5:
            break
want = [f"{s}{i}_arpeggios_straight_a" for i in range(1, 12) for s in "mf"]
got, o = {}, 0
while o < 6000 and len(got) < 20:
    try:
        q = rows("Codec-SUPERB/vocalset_synth", "original", o)
    except Exception as e:
        print("stop", o, e)
        break
    if not q:
        break
    for r in q:
        if r["row"]["id"] in want:
            got[r["row"]["id"]] = r["row"]["audio"][0]["src"]
    o += 100
for n in [w for w in want if w in got][:8]:
    get(got[n], X / f"{n}.src")
    info[n] = {"id": n}
(X / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=1))
print(sorted(got), len(info))
