import json
from score import R
T = json.loads((R / "results/table.json").read_text())
B = json.loads((R / "results_split/songs.json").read_text())
old = [r for r in B if not r["song"].startswith("ace")]
won = {w: sum(r["detector"] and r["spectrum"] for r in old if r["way"] == w) for w in ("direct", "split")}
n = len(old) // 2
pct = lambda s, m: 100 * 10 ** (-T[f"{s}|mute|{m}"][0] / 10)
F = 'font-family="Helvetica,Arial,sans-serif"'
tx = lambda x, y, s, z=22, c="#1f2328", a="start", w=400: f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{a}" font-weight="{w}" {F}>{s}</text>'
o = [tx(40, 54, "Removing one note from a song", 32, w=700), tx(40, 88, "Error left behind, as a share of the removed note's energy. Shorter is better.", 20, "#57606a")]
y = 130
for m, l, c in (("own", "Instrument alone", "#2a9d8f"), ("band", "Whole band", "#e9a03b"), ("drums", "Band and drums", "#d1495b")):
    v = pct("pitchnet_score", m)
    o += [tx(40, y + 30, l), f'<rect x="250" y="{y}" width="{v * 14:.0f}" height="44" rx="6" fill="{c}"/>', tx(262 + v * 14, y + 31, f"{v:.1f} %" if v < 10 else f"{v:.0f} %", 24, w=700)]
    y += 62
o += [tx(40, y + 14, "PitchNet, told which note to remove. Median of 24 notes. Correct answers known.", 17, "#57606a"), tx(40, y + 78, f"Moving one note in {n} places of old Suno and Udio songs", 28, w=700)]
y += 104
for w, l, c in (("direct", "Edit the song directly", "#8b949e"), ("split", "Split into stems first", "#2a9d8f")):
    o.append(tx(40, y + 27, l))
    o += [f'<circle cx="{284 + i * 19}" cy="{y + 20}" r="7.5" fill="{c if i < won[w] else "#fff"}" stroke="{c}" stroke-width="2"/>' for i in range(n)]
    o.append(tx(880, y + 29, f"{won[w]} of {n}", 24, w=700))
    y += 46
o.append(tx(40, y + 16, "Filled: a note detector and a spectrum check both see the new note arrive and the old one leave.", 17, "#57606a"))
(R / "assets").mkdir(exist_ok=True)
(R / "assets/result.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {y + 44}" width="1000"><rect width="100%" height="100%" fill="#fff"/>' + "".join(o) + "</svg>")
