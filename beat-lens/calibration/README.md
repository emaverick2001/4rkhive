# Calibration set

This folder is the tool's memory: the dynamic programming table.

Every track the lens reads decomposes into the same subproblems: where
does the sub land, where are the true section boundaries, where does the
energy crest and where is it withheld. A subproblem solved once, by ears
a human trusts, is stored here and never has to be solved again. Every
future version of the detector is graded against this table.

## The rule

Any change to `analyze.py` must re-run every row in this folder and must
not regress a verified boundary (tolerance about 1 second) or a verified
slice-level fact. A change that fixes one track and breaks a verified row
does not ship. The table outranks the intuition of whoever is editing,
including the authors.

## Caution: the table is young

Four rows is a beginning, not a basis for strong claims. The
detector's critique, and any agent's critique built on this table, is
only as sharp as the graded data behind it. With this few data
points, treat every grading as provisional: the table catches
regressions on what it covers and is blind to everything it does not.
Critique potential grows one way only, more graded rows.

## The rows

Four rows ship with the tool, all produced and graded on 2026-12-26.
Per-track truth, and how each fact was verified, lives in
[ground-truth.md](ground-truth.md). One row (lovbug, "The Beginning") is
deliberately partial: its hardness architecture is verified, its early
section boundaries are detected but unverified. Completing that row
takes the ears of the person who made the track.

## Add a row

1. Run the lens on a track (`fetch.py`, then `analyze.py`).
2. Listen, and grade the map with the feedback template
   ([FEEDBACK_TEMPLATE.md](FEEDBACK_TEMPLATE.md)): what the map said,
   what your ears say, verdict per claim (survived, broke, inconclusive),
   and the corrected truth.
3. Open a pull request or an issue carrying the graded JSON and the
   ground truth note. A row enters the table when a human grader has
   signed the verdicts, not when the tool produces a map.

Graded rows are the growth mechanism: more rows, fewer misses, and the
improvement is measurable against the table instead of argued.
