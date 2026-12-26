# First loop: composed from Maverick's principles

D minor, 140 BPM, 8 bars. Progression Dm, Bb, F, C, two bars each.
Paste the code into strudel.cc and press play.

```js
// Music Oracle, first loop. Every choice cites its principle.
setcpm(140/4) // one cycle = one bar at 140 bpm

stack(
  // Orchestral piano bed: one voicing per bar, struck and left to ring.
  // Principle: the piano is the heart.
  note("<[d3,f3,a3,c4] [d3,f3,a3,c4] [bb2,d3,f3,a3] [bb2,d3,f3,a3] [f3,a3,c4,e4] [f3,a3,c4,e4] [c3,e3,g3,b3] [c3,e3,g3,b3]>")
    .s("piano").gain(0.45).room(0.7),

  // The one memorable melody, eighth notes, singable in one listen.
  // Principle: one memorable melody, one idea fully said.
  note("<f4 a4 c5 a4 f4 a4 d5 c5 a4 g4 f4 e4 f4 d4 f4 a4 d5 c5 bb4 a4 f4 d4 f4 bb4 a4 g4 f4 d4 f4 g4 a4 bb4 a4 c5 f5 c5 a4 f4 a4 c5 f5 e5 c5 a4 f4 a4 g4 f4 g4 c5 e5 c5 g4 e4 g4 b4 c5 b4 g4 e4 d4 e4 g4 c5>")
    .s("piano").gain(0.65).room(0.5),

  // Drums: silent for the first four bars, half-time trap after.
  // Snare on the 3, sparse kick, hats with a roll in the last bar.
  // Principle: withhold, then land. Space is an instrument.
  s("<~ ~ ~ ~ [bd ~ ~ bd] [bd ~ ~ ~] [bd ~ ~ bd] [bd ~ bd ~]>").gain(0.9),
  s("<~ ~ ~ ~ [~ ~ sd ~] [~ ~ sd ~] [~ ~ sd ~] [~ ~ sd ~]>").gain(0.6),
  s("<~ ~ ~ ~ [hh hh hh hh hh hh hh hh] [hh hh hh hh hh hh hh hh] [hh hh hh hh hh hh hh hh] [hh hh hh hh hh hh hh [hh hh]]>").gain(0.35),

  // Gliding 808: enters only at bar 5, with the drums, on the chord
  // roots F and C. Long overlapping sines approximate the glide.
  // Principle: the sub is earned, and when it lands it is a floor.
  note("<~ ~ ~ ~ f1 f1 c2 [c2 g1]>")
    .s("sine").attack(0.01).release(1.6).gain(0.8)
)
```

## Choice notes

- **No drums and no sub for bars 1 to 4.** Structure law: withhold,
  then land. The bright material plays alone first, the Foreign
  entrance pattern.
- **Sub lands at bar 5, exactly with the drums.** The moment the body
  of the track arrives. Principle: the sub is earned.
- **808 roots follow the chords (F, C) and sustain.** Principle: the
  sub is a sustained floor, not decoration. In this Strudel version
  the glide is approximated by long overlapping releases; the graded
  render implements a true pitch glide. Stated openly, not hidden.
- **One melody, no second idea.** The piano bed only harmonises; it
  never competes. Cut list applied before anything was written.
- **The loop crests in its second half and never spends its hardest
  moment early.** The Beginning's lesson: 23 seconds of peak in 17
  minutes. Here, the peak is placed in bars 5 to 8 by construction.

## The grade

Rendered and measured with Beat Lens: see `first-loop.grade.md` in
this folder, and `first-loop.beatlens.json` for the raw map.
