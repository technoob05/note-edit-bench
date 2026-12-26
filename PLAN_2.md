# Second screen: singing, and songs from Suno and Udio (written 26 December 2026, before any number)

## A. Singing, correct answer known
- 8 sung arpeggios from VocalSet (CC BY 4.0): `straight`, vowel a, the first 8 singers in the order m1, f1, m2, f2, ... that exist in the public copy.
- The singing takes the place of the lead in pieces 1 to 8. The band is not transposed to the key of the singer, so the mix can clash. The level is set to the level of the old lead.
- Notes come from a pitch track of the singing alone. The target is the longest sung note whose middle lies between 2.5 and 7.5 s.
- The stem of the target is the singing between its two boundaries, with 20 ms fades. Removing it is exact by construction.
- Mixes: `own` (singing alone), `band`, `drums`. 24 cases. Only `mute` is scored. The reading rules of `PLAN.md` apply unchanged.
- With the singing alone, cutting that time out would be a perfect answer, so `own` is an easy control. `band` and `drums` decide.

## B. Songs from Suno and Udio, correct answer unknown
- The first 5 songs in stored order, at most one per artist when the artist is given, from `humair025/suno-audio` (Suno v3 to v3.5, 2024) and from `mrfakename/udio-30s`. These are old versions, not Suno v5 or later.
- Seconds 10 to 20. PitchNet app mode. Notes at least 0.3 s long, middle between 2 and 8 s, MIDI 48 to 84, no note already found at the new pitch at that time. Ranked by energy, the notes at 1/8, 3/8, 5/8 and 7/8 of the list. Each is raised by 3 semitones. 40 edits.
- Judge 1 (the detector of PitchNet, so not independent): new pitch found, old pitch gone, share of the other notes found again.
- Judge 2 (independent, plain spectrum): the energy at the first three harmonics of the new pitch rises by at least 3 dB and at those of the old pitch falls by at least 3 dB.
- An edit counts as working only when both judges agree. Report the count out of 40 for each source. This does not measure how clean it sounds.
- Songs are used only for this measurement and are not redistributed.

## C. New Suno songs (added 26 December 2026, after A and B were scored, before any song was made)
A free Suno account, whatever model it offers. Four requests, every song they return is used: (1) the instrumental style Suno proposes on its own, (2) a slow Vietnamese piano ballad with a female singer, (3) a jazz piano trio, instrumental, (4) an upbeat pop song with a male singer. Same seconds, same rule for choosing notes, same two judges as B. B gave 30 edits and not 40, because some songs had fewer than four notes that fit the rule; the same will be done here.

Stopped the same day: the free Suno plan lists "No monthly song downloads", so there is no permitted way to get the audio. One song had been made and was not scored. C needs a paid plan with downloads.
