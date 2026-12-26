# Ground truth, row by row

All rows produced 2026-12-26 with Beat Lens v2 (`analyze.py` as of the
v2 section detection rebuild). "Verified" names the method: synthetic
truth, an audible event confirmed in the slice data, two independent
detector versions agreeing, or left open as unverified.

## test_track.beatlens.json
Synthetic 40s track built for the lens: soft chords 0-8s, a 140 BPM drop
with a 55 Hz 808 from 8-20s, a silent breakdown 20-26s, a harder, denser
drop 26-40s.
- True boundaries: 8, 20, 26. Lens v2: [8.1, 20.2, 26.2]. Verified,
  synthetic truth.
- Hardness: 0.00 through intro and breakdown, 0.15-0.32 first drop,
  0.57-1.00 final drop. Verified.
- Tempo: true 140 BPM. Lens reads 143.6. Known flaw, recorded here so
  the table itself carries the warning: do not trust `tempo_bpm`.

## Discoverycore1.beatlens.json
Maverick's own track, 18.5s. The audible event: the floor drops out at
about 7.6s; everything after is far quieter melodic content.
- Lens v2 boundary: [7.6]. Verified against the slice data: hardness
  0.4-1.0 with sub present for the first ~7.5s, hardness and sub 0.00
  from 7.6s to the end while brightness stays alive.
- v1 had placed its only boundary at 2.5s, the loudest slice, which is
  a peak, not a change. This row is the regression test for that error.

## foreign.beatlens.json
"Foreign prod lovebites" by corey (@imatfault), produced by lovebites.
https://soundcloud.com/imatfault/foreign-corey-prod-lovebites, 96.1s.
Ground truth from the slice data:
- 0-14s: brightness only. Sub 0.00, bass 0.00.
- 14-27s: bass (60-250 Hz) creeps in, flickering up to 0.93, while sub
  stays exactly 0.00. An entrance being prepared.
- 27.1s: the sub lands (0.59 and rising). First full hardness peak at
  29.9s. The 808 enters with the vocal body, not before it.
- 27-89s: the sub is a sustained floor, 0.5-1.0 nearly every slice.
  Peaks at 29.9s, 41.1s, 79.2s (all 1.00) and 48.0s (0.83).
- ~89s to the end: the floor vanishes, brightness alone. Bookended.
- Lens v2 boundaries: [14.1, 27.6, 42.0, 53.6, 69.4, 81.0, 88.4].
  Entrance, drop and outro verified against the slices. The middle
  boundaries sit where v1 also fired (42.9, 51.3, 70.3, 78.7), two
  independent detectors agreeing they are real internal changes.
- The glide question, ANSWERED 2026-12-26 by the pitch layer
  (`pitch.py`: 300 Hz lowpass, librosa.pyin, plateau and transition
  analysis over 27-89s). 44 plateaus. Home pitch sits at the B0 area
  (the tracker reads about 22.5 in midi terms, at the floor of its
  range, so the note label is approximate; the pattern is not). A
  repeating melodic cycle: B up to D#, up to G/G#, falling back to
  B, for the whole floor. 25 transitions classify as glides against
  18 steps, including unambiguous slides of about 9 semitones
  stretched over 1 to 2 seconds; most steps are same-pitch
  re-articulations. Verdict: the 808 GLIDES between held plateaus.
  It is a melodic line, not a drone and not punches. (Listening
  question Q2 from 2026-12-13, closed.)

## lovbug_the_beginning.beatlens.json
"The Beginning" by lovbug (@lllovbug), featuring Waifu, Kiryano, Dior
princess, Avast, Kirai, Shinjin, Skoolio, Maknae and With3r. Released
2021-05-07. 1011.1s (16:51). The baseline track: the first real track
the lens ever read.
- Verified, from the map and the hardness curve: mean hardness 0.14.
  Only 23 of the 1011 seconds reach hardness 0.8 or above, in two
  ranges: a first crest 459.5-528s (peaks at 466.9, 484.1, 493.9,
  501.3, 512.4, all 1.00) and a second range 845-939s (peaks at 860.7,
  907.6, 912.8, 926.2, 939.2, all 1.00). The law this row taught:
  hardness is not a level, it is a placement. The track withholds for
  five minutes, crests, rests, crests again, drains.
- Lens v2 lists 30 boundaries, clustered where the architecture is:
  build 266.3-336.9s, first crest 439.1-528.2s, second range
  845.0-938.3s.
- UNVERIFIED, stated openly: the early boundaries (10.0-193.9s) are
  timbre-level changes in the quiet head, detected but never graded
  by ears. This row stays partial until the track's own maker, or
  another trusted grader, grades it. That is an invitation, not a gap
  in the paperwork.
