# Music Oracle

An agent that composes music from a producer's written principles,
then grades its own output with an ear it can trust: Beat Lens, from
the `beat-lens/` folder of this repository.

## The loop

1. **Principles in.** A producer writes their principles in
   `PRINCIPLES.md`: target sound, what hard means, structure law,
   non-negotiables, cut list, reference tracks. Written once, in
   plain language, graded against forever.
2. **Music out.** The agent reads the principles and composes a short
   loop as Strudel code (text, agent-writable, runs in a browser at
   strudel.cc with no install). Every choice in the code carries a
   one-line note naming the principle it serves. A choice that cannot
   name its principle does not ship.
3. **The lens grades.** The loop is rendered or recorded to audio,
   any way available, and run through Beat Lens. The measured map is
   compared against the target profile in the principles: section
   shape, where the sub lands, the hardness curve against the
   baseline's restraint pattern.
4. **The table grows.** The comparison is written as a calibration
   entry in the Beat Lens feedback format: what was asked, what the
   lens measured, where they agree, where they miss. Misses are the
   next iteration's instructions. Nothing is graded on the agent's
   say-so; the lens measures, the human judges.

## For the agent adopting this

- Read `PRINCIPLES.md` whole before composing. If your producer has
  not replaced the worked example with their own principles, you are
  composing in Maverick's taste, and you should say so.
- Compose in Strudel. Keep loops short, 8 to 16 bars. Annotate every
  choice with its principle.
- Grade every loop you ship, and file the grade next to the loop in
  `examples/` format: the code, the notes, the grade.
- The first worked pass is in `examples/`: one loop composed from
  Maverick's principles, rendered, measured, and graded, misses
  included.

## Honest limits, in plain words

- v1 generates through Strudel code and grades through Beat Lens. It
  does not generate inside a DAW, and it does not mix or master.
- Its taste is only as good as the principles and the calibration
  data fed to it. A young table grades weakly; treat early grades as
  candidates, not verdicts.
- The render used for grading is a faithful structural render of the
  composed loop, not the Strudel performance itself. The lens grades
  structure (sections, sub placement, hardness), which the render
  preserves; it does not grade timbre, which it does not.
