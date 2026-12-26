# Third screen: split the song first, then edit the note (written 26 December 2026, before any number)

Why: with one instrument alone PitchNet reaches 14.6 dB, in a full mix 4.7 dB, and close to 0 when it finds the notes itself. People who repair Suno songs by hand split the song into stems first (example: a Japanese producer fixing the chords of a Suno song with stems and Melodyne, youtube.com/watch?v=l4TP-HGJ4-0). Nobody we found has measured whether that helps.

## Steps of the method
1. Demucs `htdemucs` (open, MIT) splits the song into drums, bass, vocals, other.
2. Take the stem with the most energy at the first three harmonics of the target note while it sounds.
3. PitchNet edits the note in that stem only.
4. Result = song - stem + edited stem. If PitchNet misses the note, nothing is changed.

## D1. Correct answer known
The 24 `drums` cases of the first screen and the 8 sung `drums` cases. `mute` only. PitchNet finds the notes itself (`app`), as a user would have it; the version told the notes is reported second.
Main number: paired difference in mute gain, split first minus direct, median over the 32 notes with a 95% bootstrap interval over pieces. "Splitting first helps" needs that interval above 0. "Good enough" still needs a median of 10 dB.

## D2. Songs from AI
The same 30 notes in the 10 old Suno and Udio songs, with the same two judges on the finished mix. A note PitchNet does not find in the stem counts as failed. Compare with 13 of 30 for direct editing.

## D3. New songs from an open generator
Four songs made with ACE-Step 1.5 (MIT), two with singing and two without, prompts in `colab/main_split.py`, seed 1. Same rules as D2, direct and split first.
