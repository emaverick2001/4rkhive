# Grade: first loop

In the Beat Lens feedback format. The loop was composed from
PRINCIPLES.md (Maverick's worked example), rendered structurally
(`render_first_loop.py`, simple synthesis: the lens grades structure,
not timbre), and measured with Beat Lens v2.

**Track:** first-loop render, 13.71s, D minor, 140 BPM, 8 bars
**Lens version:** Beat Lens v2 (this repository, beat-lens/)
**Grader:** the lens, with the misses judged against the composed score

## What was asked (the target profile in the principles)
- Sub absent for bars 1 to 4 (0 to 6.86s). Bright material alone.
- Sub lands at bar 5 (6.86s), with the drums, and sustains as a floor.
- Hardness crest in the second half only. Nothing spent early.
- One section change at the midpoint.
- Restraint overall, per the baseline: peaks are placed, not poured.

## What the lens measured
- Mean sub, bars 1 to 4: 0.013. Mean sub, bars 5 to 8: 0.497.
- Mean hardness, bars 1 to 4: 0.004. Bars 5 to 8: 0.475.
- Top hardness moments: 12.3s (1.00) and 7.2s (0.75), both in the
  second half. Only 2 of 29 slices at hardness 0.8 or above.
- Mean hardness overall: 0.23.
- Sections returned: [0.0, 13.7]. One section.
- Tempo returned: 143.6 BPM. True tempo: 140.

## Where they agree
- **Sub placement: survived.** The low end is withheld for the full
  first half and lands where it was composed to land. The Foreign
  entrance pattern, reproduced by construction and confirmed by
  measurement.
- **Hardness placement: survived.** Every peak sits in bars 5 to 8.
  The first half is, by the numbers, silent at the floor: 0.004.
- **Restraint: survived.** Two slices of 29 at full hardness, in a
  14 second loop, is the baseline's lesson at loop scale.

## Where they miss
- **Section boundary: broke.** The detector found no boundary at
  6.86s, although the arrangement change there is the largest in the
  loop. Cause, stated plainly: the v2 detector compares roughly 4
  second windows and was calibrated on tracks from 18 seconds to 17
  minutes. On a 13.7 second loop whose piano and melody continue
  unchanged across the change, it under-segments. Oracle loops, 8 to
  16 bars, live exactly in this short-form zone. This grade is the
  first calibration row that proves the blind spot exists.
- **Tempo: broke, known flaw.** 143.6 against a true 140, the same
  bias already recorded in the Beat Lens calibration set. Reconfirmed,
  not new.

## Verdict
- Composition against principles: survived.
- Detector against the composition: broke on short-form sectioning.

## The corrected truth, stored for the next iteration
Beat Lens v2 sections cannot yet be trusted on tracks under about 20
seconds. Until the detector gains a short-form mode (shorter windows,
or a sub-channel step detector), oracle grades on short loops must
read sub and hardness placement from the slices, which this grade
did, and treat the sections field as unproven at this length.
