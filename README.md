# note-edit-bench

**Your AI song is perfect, except for one note. Can you fix only that note?**

Tools say yes. We measured it, on songs where the correct answer is known, and on real songs from Suno and Udio.

![Error left after removing one note, and how many edits worked in real AI songs](assets/result.svg)

**What we learned**

1. When the instrument plays alone, one note comes out almost cleanly. With a band and drums around it, about a third of the note's energy stays as error.
2. Split the song into stems first, then edit. In old Suno and Udio songs that worked in 17 of 30 places instead of 13.
3. No open tool we tried removes one note cleanly from a full mix yet. If you build one, this test is ready for it.

**Try it on your own song, free**

1. Split it: `pip install demucs && demucs song.wav`
2. Open the stem with the wrong note in [PitchNet](https://github.com/SessionLoops/PitchNet) and move the note.
3. Put the stems back together and compare with the original by ear.

---

This is a small screening test for tools that promise to do it. Every test piece is composed by our own code and each note is rendered alone, so the correct answer is known to the sample. The rules were fixed in [PLAN.md](PLAN.md) before the first number.

## What is tested

- 8 pieces of 10 seconds, 3 target notes each: a melody note, a middle note of a chord, a bass note.
- Each target is heard three ways: its instrument alone (`own`), all pitched instruments (`band`), and the band with drums (`drums`). That gives 72 cases.
- Two edits: remove the note (`mute`), and raise it by two semitones (`up2`).

The main score is the mute gain. 0 dB means the result is no better than leaving the song alone. 10 dB means one tenth of the note's energy remains as error.

## Results

`results/table.txt` has every score. `python bench/table.py` prints it again from the saved results.

Mute gain in dB, median of 24 notes, higher is better.

| System | Own | Band | Band and drums |
|---|---|---|---|
| Do nothing | 0 | 0 | 0 |
| Simple mask, told the note | 12.5 | 4.8 | 4.4 |
| PitchNet engine, told the note | 14.6 | 5.9 | 4.7 |
| NoteSep, told the note | 13.9 | 5.6 | 4.5 |
| PitchNet, finds notes itself | 12.3 | 0.1 | 0.0 |

By the rule fixed in advance, removing one note from a full mix is not solved here: no system reaches 10 dB with drums. PitchNet loses 10.3 dB [9.0, 12.5] between the instrument alone and the band with drums.

NoteSep loses 9.0 dB [7.0, 11.5] in the same comparison.

SpanSynth-Edit is not in this table. It leaves the music outside the edited span almost untouched, but makes all the sound inside that span again, so a sample by sample score is unfair to it. The fairer score compares spectra. For removing a note it gives 4.1 dB with the instrument alone, -6.6 dB in the band and -7.4 dB with drums. On the same score PitchNet gets 15.8, 7.4 and 5.0, and NoteSep 16.6, 7.8 and 5.9. A negative number means the result is further from the correct answer than the unedited song. It does not say how good the new sound is to hear.

## Singing, and songs from Suno and Udio

The rules were fixed in `PLAN_2.md` before these numbers.

**Singing.** Eight real sung arpeggios (VocalSet, CC BY 4.0) replace the lead in the same pieces, and one sung note is removed. Mute gain in dB, median of 8 notes:

| System | Singing alone | Band | Band and drums |
|---|---|---|---|
| Simple mask, told the note | 11.2 | 5.1 | 4.9 |
| PitchNet engine, told the note | 11.5 | 4.5 | 4.0 [3.0, 7.0] |
| NoteSep, told the note (rounded to whole semitones) | NS1 | NS2 | NS3 |
| PitchNet, finds notes itself | 11.5 | 0.7 | 0.0 |

**Songs.** Five songs from Suno (v3) and five from Udio, from public datasets. PitchNet found the notes itself and raised 30 of them by 3 semitones. An edit counts only when the detector and a plain spectrum check both see the new note arrive and the old one leave.

| Source | Edits that worked |
|---|---|
| Suno | 7 of 17 |
| Udio | 6 of 13 |

The plan was 40 edits. Some songs had fewer than four notes that fit the rule, and one rap song had none. These counts do not say how clean the result sounds.

## Split first, then edit

The rules were fixed in [PLAN_3.md](PLAN_3.md) before these numbers. Demucs splits the song, PitchNet edits the note in the stem that holds it, and the stems are added back together.

| 30 notes in old Suno and Udio songs | Edit directly | Split first |
|---|---|---|
| Suno | 7 of 17 | 8 of 17 |
| Udio | 6 of 13 | 9 of 13 |

Splitting won four extra places and lost none. The sample is small.

Where the correct answer is known, in the mix with band and drums (mute gain in dB, median):

| | Edit directly | Split first | Paired gain |
|---|---|---|---|
| PitchNet finds the note itself, 32 notes | 0.0 | 3.0 | 1.4 [0.0, 3.3] |
| of these, 8 sung notes | 0.0 | 5.3 | 4.5 [0.5, 9.1] |
| PitchNet is told the note, 32 notes (added later, not in the plan) | 4.5 | 5.3 | 0.8 [0.6, 1.2] |

So splitting helps a little, most for singing. The first interval only just clears zero, and every median is still far from the 10 dB we call good enough.

People already work this way by hand: [this producer](https://www.youtube.com/watch?v=l4TP-HGJ4-0) (Japanese) splits a Suno song into stems and repairs the clashing chord notes in Melodyne.

## Listening test

`listen/nghe-thu.html` is one page to send to people (in Vietnamese). They hear the correct edit, then rate three hidden versions: the correct one, PitchNet and NoteSep. It sends nothing; each person copies a line of results back. `listen/build.py` makes it.

## What this does not show

- No commercial recordings, and no songs from new versions of Suno. The free Suno plan has no downloads, and Udio has switched downloads off.
- The sung part has only 8 notes, so its numbers are wide, and the band is not in the key of the singer.
- One SoundFont made all the sounds. Real mixes with reverb and mastering may behave differently.
- In the band and drum mixes, 18 of the 24 targets have another note one or two octaves away at the same moment. With the instrument alone, none has. Part of the loss comes from this.
- PitchNet normally finds the notes itself. The rows marked `score` give it the correct position through a small adapter we wrote, so they show its separation engine and not its normal use.
- NoteSep received a 5 second window around the note, because a longer one did not fit in the memory of the machine.
- No person has rated the sound. The scores do not say how disturbing an error is to hear.
- Melodyne is a paid program and was not run.

## Run it

```bash
python -m venv .venv && .venv/bin/pip install numpy scipy soundfile mido
cpp/build.sh                # fetch PitchNet, onnxruntime and the sound font, then compile
python bench/make.py        # compose the pieces
python bench/run_local.py   # PitchNet engine, needs cpp/pn
python bench/run_remote.py  # score the files made on a GPU by colab/main.py
python bench/table.py
python bench/split.py known  # split first, needs the stems made by colab/main_split.py
python bench/split.py songs
python bench/figure.py
```

## Licence and credits

The code is under [AGPL-3.0](LICENSE), because `cpp/pn.cpp` and `cpp/demo.cpp` link against PitchNet, which uses that licence. `cpp/tsf.h` is TinySoundFont (MIT, its own notice is in the file).

Tools measured: [PitchNet](https://github.com/SessionLoops/PitchNet), [NoteSep](https://github.com/ben2002chou/notesep), [SpanSynth-Edit](https://github.com/mimbres/spansynth-edit), [Demucs](https://github.com/adefossez/demucs). The Suno and Udio songs and the VocalSet recordings are not in this repository; `bench/fetch.py` gets them from their public sources.

The date written in `PLAN.md` is one day ahead of the real one (25 December 2026). The commit time is correct.
