import json, shutil
import mido
import soundfile as sf
from make import piece
from score import D, R
P = R / "colab"
shutil.rmtree(P / "in", ignore_errors=True)
(P / "in").mkdir(parents=True)


def midi(notes, path):
    m = mido.MidiFile(ticks_per_beat=1000)
    ch = {}
    for n in notes:
        key = "drum" if n["bank"] else n["prog"]
        ch.setdefault((key, n["part"]), []).append(n)
    free = [c for c in range(16) if c != 9]
    for (key, _), ns in ch.items():
        t = mido.MidiTrack()
        m.tracks.append(t)
        c = 9 if key == "drum" else free.pop(0)
        t.append(mido.Message("program_change", channel=c, program=0 if key == "drum" else key))
        ev = [(n["start"], 1, n) for n in ns] + [(n["start"] + n["dur"], 0, n) for n in ns]
        now = 0
        for s, on, n in sorted(ev, key=lambda a: (a[0], a[1])):
            k = round(s * 2000)
            t.append(mido.Message("note_on" if on else "note_off", channel=c, note=n["key"], velocity=round(n["vel"] * 127) if on else 0, time=k - now))
            now = k
    m.save(path)


cases = json.loads((D / "cases.json").read_text())
for c in cases:
    notes, _ = piece(c["piece"])
    i = int(c["target"])
    own = notes[i]["part"]
    keep = [j for j, n in enumerate(notes) if c["mix"] == "drums" or (n["part"] == own if c["mix"] == "own" else n["part"] != "drum")]
    midi([notes[j] for j in keep if j != i], P / f"in/{c['name']}_mute.mid")
    midi([dict(notes[j], key=notes[j]["key"] + 2 * (j == i)) for j in keep], P / f"in/{c['name']}_up2.mid")
    x, sr = sf.read(D / f"{c['name']}.wav")
    sf.write(P / f"in/{c['name']}.flac", x, sr, subtype="PCM_16")
    s = next(n for n in c["score"] if n["id"] == c["target"])
    c["edit"] = [max(0, s["start"] - 0.2), min(10.9, s["end"] + 0.6)]
(P / "in/cases.json").write_text(json.dumps(cases))
print(len(cases))
