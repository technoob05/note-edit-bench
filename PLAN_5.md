# Plan 5: would a listener notice, and Melodyne

Written before the numbers.

## A computed listening check

No people are asked. A simple model of hearing compares each edit with the correct answer. It is an estimate and not a rating by people.

- Frames of 32 ms, every 8 ms, in quarter-Bark bands. The correct answer hides errors near it: spreading of 25 dB per Bark downwards and 10 dB per Bark upwards, and a mask 3 dB below that up to 12 Bark, then 0.25 dB per Bark.
- A frame is "disturbed" when the error is more than 1.5 dB above the mask in any band. These constants follow the noise-to-mask part of PEAQ (ITU-R BS.1387). This is not a full PEAQ and must not be called one.
- Full scale counts as 92 dB SPL. Errors under the threshold in quiet do not count.
- Only frames from the start of the note to 0.3 s after its end are counted.
- Score 1: share of disturbed frames, median over 24 notes for each mix.
- Score 2: number of notes with at most 5 % disturbed frames. We call these "error probably not noticed".
- Systems: nothing, PitchNet told the note, PitchNet finding notes itself, NoteSep, SpanSynth-Edit. Both edits, `mute` and `up2`.

The check must pass three controls before its numbers are used:

1. The correct answer against itself has 0 % disturbed frames.
2. The correct answer plus noise shaped 20 dB below its own spectrum has a median of at most 5 %.
3. The unedited song has a median of at least 50 % for an instrument alone.

**Amendment after the first run.** Control 2 failed (71.5 % for removing a note with the instrument alone). The noise was shaped by the spectrum of the whole clip, so it was equally loud in silent parts, where nothing can hide it. The control now shapes the noise frame by frame, 20 dB below the correct answer at each moment. The hearing model, limits and scores stay the same. If a control fails again, the check is dropped and no number from it is used.

## Melodyne

- The six clips in `listen/melodyne`: the melody note of pieces 1 to 6 in the band with drums. One note each, raised by two semitones, in the trial of Melodyne 5 with the algorithm Polyphonic Sustain and no other change.
- Each export is lined up with the original by one time shift of at most 50 ms. The level is not changed.
- Scores: `up2_spec`, `by_up2` and the listening check, beside PitchNet told the note and NoteSep on the same six clips.
- The person picks the note, so this compares with tools that are told the note.
- If Melodyne does not show the note as a separate object, that clip counts as "note not found" and is reported.
- Six notes describe these six notes. No claim that one tool is better in general.

## Result, 26 December 2026

Melodyne 5.4.2 Studio trial showed two of the six notes as separate objects (p1, p3). In p2, p4 and p5 no object was shown at the pitch and time of the note. In p6 the note was joined with its repeats. The rules above were not changed. Numbers: `results_hear/melodyne.json`.
