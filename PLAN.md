# note-edit-bench: screen plan, written before any number (2026-12-26 VN)

Question: when one note of a full mix is edited, does the note change and does everything else stay the same?

## Material
8 procedurally composed 10 s pieces (own work, seeds 1 to 8), each note rendered alone from one SoundFont and summed, so every note has an exact stem. 16 kHz mono scoring.
Each piece has 3 target notes: a melody note, a middle note of a chord (shared attack), a bass note doubled one octave up by the chord part.
Each target is heard in 3 mixes: `own` (its instrument only), `band` (all pitched parts), `drums` (band plus drums). Total 8 x 3 x 3 = 72 cases, paired by note.
Not covered: singing, commercial recordings, songs made by AI. Those have no per-note truth.

## Edits
`mute`: truth is the mix minus the stem of the note, exact to the sample.
`up2`: truth is the mix with that note played 2 semitones higher.

## Scores
- mute gain (primary): 10 log10(|note|^2 / |output - truth|^2). 0 dB equals doing nothing. Above 0 is better than leaving the note.
- mute gain, spectral: same with magnitude spectra, fair to systems that make new audio with other phases.
- up2 spectral gain: 0 dB equals doing nothing.
- bystander SNR: level of the untouched part over its error, in bins where the edited note is at least 20 dB below the mix.
Report median over 24 notes per mix, 95% bootstrap interval over pieces.

## Systems
Do nothing (0 dB by definition), a simple harmonic mask told the score (floor), PitchNet engine with its own detection, PitchNet engine told the score, NoteSep told the score, SpanSynth-Edit told the score.
Melodyne is commercial and is not run.

## Reading, fixed now
- "Solved in a full mix" needs median mute gain of at least 10 dB in `drums`.
- "Gets harder in a full mix" needs the paired drop from `own` to `drums` to have an interval above 0.
- A system that fails on a case counts as 0 dB (the note stays). Failures are counted.
- Control: the oracle (true stem removed) must score above 60 dB, otherwise the scorer is wrong and no number is used.
