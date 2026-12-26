# note-edit-bench

**Your AI song is perfect, except for one note. Can you fix only that note?**

We measured it with open tools, on music where the correct answer is known and on old songs from Suno and Udio.

![Error left after removing one note, and how many edits worked in real AI songs](assets/result.svg)

**What we learned**

1. When one instrument plays alone and PitchNet is told which note to remove, about 3.5 % of the error energy of the unedited song is left (median). With a band and drums around it, about a third is left.
2. When PitchNet must find the note itself among a band and drums and removes it directly, the median result is no better than leaving the song alone.
3. Splitting the song into stems before editing did not clearly help. In old Suno and Udio songs, 17 of 30 edits passed both of our pitch checks, against 13 without splitting. In four new songs from an open generator, each way passed in 6 of 16, and only 3 of those places are the same. Try both and keep the one that sounds better.
4. For removing a note from the mix with band and drums, every open tool we tried has a median under our 10 dB line (a tenth of the error energy left). If you build one, this test is ready for it.

**Try it on your own song, free**

1. Split it: `pip install demucs && demucs song.wav`
2. Open the stem with the wrong note in [PitchNet](https://github.com/SessionLoops/PitchNet) and move the note.
3. Put the stems back together and compare with the original by ear.

---

This is a small screening test for tools that promise to do it. In the main test, our own code composes the pieces and renders each note alone, so we can build the exact correct answer for every edit. The rules were fixed in [PLAN.md](PLAN.md) before the first number.

## What is tested

- 8 pieces of 10 seconds, 3 target notes each: a melody note, a middle note of a chord, a bass note.
- Each target is heard three ways: its instrument alone (`own`), all pitched instruments (`band`), and the band with drums (`drums`). That gives 72 cases.
- Two edits: remove the note (`mute`), and raise it by two semitones (`up2`).

The main score is the mute gain: how much closer the edit is to the correct answer than the unedited song. 0 dB means no closer. 10 dB means one tenth of the error energy of the unedited song is left.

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

By the rule fixed in advance, removing one note from a full mix is not solved here: no system has a median of 10 dB with drums. With drums, the simple mask is close behind PitchNet when both are told the note: 4.4 against 4.7 dB. In that mode PitchNet loses 10.3 dB [9.0, 12.5] per note (median) between the instrument alone and the band with drums.

NoteSep loses 9.0 dB [7.0, 11.5] in the same comparison.

SpanSynth-Edit is not in this table. It makes all the sound inside the edited span again, so its waveform differs even when the notes are right. For it we compare spectra instead. For removing a note it gives 4.1 dB with the instrument alone, -6.6 dB in the band and -7.4 dB with drums. On the same score PitchNet gets 15.8, 7.4 and 5.0, and NoteSep 16.6, 7.8 and 5.9. A negative number means the result is further from the correct answer than the unedited song. It does not say how good the new sound is to hear.

## Singing, and songs from Suno and Udio

The rules were fixed in `PLAN_2.md` before these numbers.

**Singing.** Eight real sung arpeggios (VocalSet, CC BY 4.0) replace the lead in the same pieces, and one sung note is removed. Mute gain in dB, median of 8 notes:

| System | Singing alone | Band | Band and drums |
|---|---|---|---|
| Simple mask, told the note | 11.2 | 5.1 | 4.9 |
| PitchNet engine, told the note | 11.5 | 4.5 | 4.0 [3.0, 7.0] |
| NoteSep, told the note (rounded to whole semitones) | 14.5 | 5.1 | 4.9 [1.9, 9.0] |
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

Splitting won four extra places and lost none, in three different songs. Four out of four is not enough to rule out luck (sign test, p = 0.13). It can also cost something: in one Suno song the detector found all 25 other notes after the direct edit, and 22 after splitting.

We then made four new songs with [ACE-Step 1.5](https://github.com/ace-step/ACE-Step-1.5) (two sung, two instrumental) and took 16 more notes under the same rules.

| 16 notes in new ACE-Step songs | Edit directly | Split first |
|---|---|---|
| Both checks pass | 6 | 6 |
| Detector sees the edit | 8 | 7 |
| Spectrum check passes | 11 | 9 |

Here splitting won three places and lost three others. Over all 46 notes the count is 19 against 23, with seven won and three lost (sign test, p = 0.34). The early advantage did not repeat, so we do not claim that splitting helps.

**Several notes at once.** With the rules in [PLAN_4.md](PLAN_4.md) we moved all chosen notes of a song in one pass, up to four, on the full mix. 25 of the 46 notes passed both checks, against 19 when each note was edited alone. In only 1 of 13 songs did every chosen note pass, and the detector still found 399 of the 432 other notes. A chosen note can hide or help a neighbour, so do not read 25 against 19 as "more notes work better". The 46 notes come from 13 songs: one rap song had no note that fits the rule, so the 14 in the plan is one too many.

This test covers PitchNet. It does not show what Suno or Udio can do from a prompt.

Prompts and seed are in [colab_ace/main_ace.py](colab_ace/main_ace.py). On a T4 GPU the two sung songs came out as invalid numbers in 16-bit. The version we used names `ACESTEP_DTYPE` in its error message but never reads it, so the script switches the code to 32-bit. All four songs come from that one 32-bit run.

Where the correct answer is known, in the mix with band and drums (mute gain in dB, median):

| PitchNet mode | Edit directly | Split first | Paired gain |
|---|---|---|---|
| Finds the note itself, 32 notes | 0.0 | 3.0 | 1.4 [0.0, 3.3] |
| of these, 8 sung notes | 0.0 | 5.3 | 4.5 [0.5, 9.1] |
| Its second detection mode (`guided`), 32 notes | 0.0 | 3.0 | 1.2 [0.0, 3.6] |
| Told the note, 32 notes | 4.5 | 5.3 | 0.8 [0.6, 1.1] |

Our rule was that the first interval must be above zero before we say "splitting helps". It touches zero, so by our own rule that is **not shown yet**. The intervals resample the 8 pieces; a sung case counts with the piece it was made from. The stem is chosen with the known pitch and time of the note in every row, also when PitchNet finds the note itself. For the 8 sung notes, splitting first adds a median of 4.5 dB per note when PitchNet finds the note itself, but 8 notes are few.

People already work this way by hand: [this producer](https://www.youtube.com/watch?v=l4TP-HGJ4-0) (Japanese) splits a Suno song into stems and repairs the clashing chord notes in Melodyne.

## Would a listener notice?

No people rated the sound. Instead, `bench/hear.py` uses a simple model of hearing: a loud sound hides a quiet error at a similar pitch. It counts how much of the time, from the start of the note to 0.3 seconds after its end, has an error that the model says is loud enough to hear. The rules and the three controls are in [PLAN_5.md](PLAN_5.md). The quiet-noise control failed in the first run, because its noise also filled the silent parts. We shaped that noise frame by frame, left the hearing model as it was, and all three controls passed.

Median share of the time that the model flags an audible error, 24 notes with band and drums, lower is better. In brackets: notes flagged for at most 5 % of the time. We chose that limit; no listener has confirmed it.

| System | Remove the note | Raise it by two semitones |
|---|---|---|
| Do nothing | 68 % (1 of 24) | 49 % (0 of 24) |
| PitchNet, told the note | 37 % (0 of 24) | 48 % (0 of 24) |
| PitchNet, finds notes itself | 49 % (1 of 24) | 51 % (0 of 24) |
| NoteSep, told the note | 41 % (6 of 24) | 45 % (0 of 24) |

For removing a note, PitchNet (both modes) and NoteSep lower the flagged time from 68 % to between 37 and 49 %. For raising a note they stay between 45 and 51 %, about the same as the unedited song (49 %). SpanSynth-Edit gets 100 % in both columns. That is expected, because it plays the whole span again and the model compares with one exact answer, so do not read it as "sounds bad". An audible difference is also not always an ugly one.

The full table is in [results_hear/table.txt](results_hear/table.txt). `listen/nghe-thu.html` (in Vietnamese) lets you hear some of the edits yourself. `listen/build.py` makes it.

## What this does not show

- No commercial recordings, and no songs from new versions of Suno. The Suno and Udio songs come from public datasets.
- The sung part has only 8 notes, so its intervals are wide, and the band can be in a different key from the singer.
- One SoundFont made all the instruments in our own pieces. Real mixes with reverb and mastering may behave differently.
- In the band and drum mixes, 18 of the 24 targets have another note one or two octaves away at the same moment. With the instrument alone, none has. This may explain part of the loss; we did not test it separately.
- PitchNet normally finds the notes itself. The rows marked "told the note" (`score` in the files) give it the correct position through a small adapter we wrote, so they show its separation engine and not its normal use.
- NoteSep received a 5 second window around the note, because a longer one did not fit in the memory of the machine.
- The note detector that judges the song edits is the one PitchNet uses, and we only chose notes it could find. The spectrum check is separate, but it also picks the stem. These are checks of the pitch and not of the sound.
- The third test reuses notes from the first two. Fresh songs are the next step.
- No person has rated the sound. The listening check is a computed estimate, and it is not a full PEAQ test. It does not say how disturbing an error is.
- Melodyne was tried on six notes only, so this says nothing about it in general. See the next section.

## Melodyne on six notes

Melodyne is a paid program for changing single notes in a recording. We used the trial of Melodyne 5.4.2 Studio with the algorithm Polyphonic Sustain and followed the rules we wrote in [PLAN_5.md](PLAN_5.md) before seeing any result. We tried to raise each of six melody notes by two semitones, in a full band with drums.

- Two notes appeared as separate objects and could be moved. The match with the correct answer improved by 9.0 and 6.4 dB. PitchNet told the note reached 8.8 and 5.2 dB on the same two, and NoteSep 5.7 and 4.6 dB.
- On those two notes the computed listening check was not better than leaving the song alone: it marked 69 % and 51 % of the short audio frames as disturbed after the edit, and 68 % and 49 % in the unedited song.
- Three notes did not appear at their pitch and time.
- One note was joined with the same note repeated before and after it.

A person can still split or reassign notes by hand in Melodyne. Our rules did not allow that, so a skilled user may do better. Pictures of the four notes we could not move are in [results_hear/melodyne](results_hear/melodyne). The edits were made with [melodyne-mcp](https://github.com/technoob05/melodyne-mcp).

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install numpy scipy soundfile mido
cpp/build.sh                # fetch PitchNet, onnxruntime and the sound font, then compile
python bench/make.py        # compose the pieces
python bench/run_local.py   # PitchNet engine, needs cpp/pn
python bench/run_remote.py  # score the files made on a GPU by colab/main.py
python bench/table.py
python bench/split.py known  # split first, needs the stems made by colab/main_split.py
python bench/split.py songs
python bench/many.py         # several notes at once
python bench/hear.py         # the computed listening check
python bench/melodyne.py     # scores Melodyne exports, if you made them
python bench/figure.py
```

## Licence and credits

The code is under [AGPL-3.0](LICENSE), because `cpp/pn.cpp` and `cpp/demo.cpp` link against PitchNet, which uses that licence. `cpp/tsf.h` is TinySoundFont (MIT, its own notice is in the file).

Tools measured: [PitchNet](https://github.com/SessionLoops/PitchNet), [NoteSep](https://github.com/ben2002chou/notesep), [SpanSynth-Edit](https://github.com/mimbres/spansynth-edit), [Demucs](https://github.com/adefossez/demucs) (code under MIT; its author says the licence of the trained weights is not clear). The Suno and Udio songs and the VocalSet recordings are not in this repository; `bench/fetch.py` gets them from their public sources.

The date written in `PLAN.md` is one day ahead of the real one (25 December 2026). The commit time is correct.
