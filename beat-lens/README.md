# Beat Lens

An AI agent's ear for a track: turns an audio file into a timestamped
feature map (JSON) plus a hardness curve (PNG) that an agent can read.
Built by Maverick Espinosa (Arkhive) with Muse, first working signal
2026-12-26, section detection rebuilt the same night (v2).

Hardness = onset force x low-end energy (sub 20-60 Hz + bass 60-250 Hz) x
loudness, per ~0.5s slice, normalised 0..1 within the track.

## Install
    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
ffmpeg must be on the PATH (fetch.py uses it; librosa uses it for most
formats). yt-dlp is optional: fetch.py uses it when present.

## Get audio from SoundCloud
    .venv/bin/python fetch.py <soundcloud-track-url> [out.wav]
Tries yt-dlp first, then the public HLS stream route (reads the track
page's hydration data, discovers the public web client id from
SoundCloud's own JS assets, pulls the stream with ffmpeg). Output is
mono 22050 Hz WAV, the shape the lens expects. Private or label
restricted tracks may not fetch; that is a property of the track, not
a bug.

## Run
    .venv/bin/python analyze.py <audio-file> [out-dir]

Outputs `<name>.beatlens.json` and `<name>.hardness.png` in the out dir.

## For agents: how to read the map
The JSON carries the track's duration, its section boundaries in
seconds, its top hardness moments (timestamps with scores, spaced so
they are distinct events), mean and max hardness, and every ~0.5s
slice with onset, sub, bass, loudness and brightness (spectral
centroid) channels.

The law the data taught us, from the baseline run on lovbug's
"The Beginning" (16:51): hardness is not a level, it is a placement.
That track sits near silent for five minutes, crests twice, and only
23 of its 1011 seconds reach hardness 0.8 or above. Read a map the
same way: where the energy is withheld, where it lands, and what the
slices do in between (a bass channel rising while sub stays 0.00 is
an entrance being prepared; sub arriving is the floor landing).

One warning, earned: the tempo field is not trustworthy yet. The
estimator has read ~143.6 BPM on tracks of differing true tempo.
Trust the hardness, sub, bass and section layers; ignore BPM until
that layer is rebuilt.

## Calibration: how this tool grows
The `calibration/` folder is the tool's memory: maps graded by human
ears, stored as ground truth. Every detector change must pass every
row without regressing, and any user can add a row by grading a map
with the feedback template in that folder. Usage makes the tool
smarter only when the grading comes back; that loop is the design,
not an afterthought. See `calibration/README.md`.

## Verified (2026-12-26)
Synthetic 40s test track with known sections: soft intro 0-8s, drop 8-20s,
breakdown 20-26s, harder drop 26-40s. Curve read back exactly: 0.00 intro,
0.15-0.32 first drop, 0.00 breakdown, 0.57-1.00 final drop. Tempo 143.6
(true 140). Top moments all inside the drops.

## Known weak layer (v1 record, superseded by v2 below)
Section boundaries are approximate: caught 19.7s (true 20), missed the
quiet 8s entrance, split the final drop twice. Refinement is the
"add details" pass, per the build order: first working signal, then resolution.

## v2 — the resolution pass (2026-12-26)

Section detection rebuilt. v1 scored novelty from slice-to-slice jumps in
hardness and brightness, which jitter inside a loud section swamped: quiet
entrances were missed and single drops were split by their own hits.

v2 compares the mean channel levels (hardness, sub, bass, loudness,
brightness) of the ~4s before and after each slice. Sustained change scores,
jitter averages out. A merge pass then drops any boundary that would leave
a segment under ~5s, keeping the stronger one.

Verified before/after, same files:

- **Synthetic test track** (true boundaries 8s, 20s, 26s): v1 found
  [19.7, 28.1, 36.9] — one approximate, one late, one phantom inside the
  final drop, and the 8s entrance missed entirely. **v2: [8.1, 20.2, 26.2].
  All three true boundaries, no extras.**
- **Discoverycore1.wav** (Maverick's track; the audible change is the floor
  dropping out at ~7.6s): v1 [2.5] was the loudest slice, not a change.
  **v2: [7.6], exact.**
- **Foreign prod lovebites** (ground truth from the v1 slice data: bright
  intro alone 0–14s, bass creeps 14–27s, sub lands 27.1s, floor leaves
  ~89s): v1 caught only the drop. **v2: [14.1, 27.6, 42.0, 53.6, 69.4,
  81.0, 88.4]** — the quiet entrance and the outro are caught; the middle
  boundaries sit where v1 also fired (42.9, 51.3, 70.3, 78.7), so two
  independent detectors agree they are real internal changes.
- **lovbug, "The Beginning"** (16:51, no ground truth): v1 listed 37
  sections, v2 lists 30, and v2's cluster where the hardness curve says
  the architecture is: build 266–337s, first crest 439–528s, second range
  845–938s. The early boundaries (10–194s) are timbre-level changes in the
  quiet head, detected but unverified. That is the honest edge of v2.

Still known-weak, unchanged from v1: the tempo estimator. It has read
143.6 BPM on tracks of differing true tempo (the 140 BPM test track
included). Do not trust the BPM figure until that layer is rebuilt.

## Grading the detector, and the pitch layer
`evaluate.py` scores the section detector against the calibration
table with mir_eval: pairwise F and boundary hit-rate F at +-0.5s and
+-3s. Baseline scores live in `calibration/scores.md`. Any detector
change re-runs it; no row may regress.

`pitch.py <audio> <start> <end>` answers the question the hardness map
cannot: on a sustained sub, does the pitch glide between notes or
hold and step? Lowpass to the sub region, pyin pitch tracking,
plateau and transition analysis. First result, on Foreign's floor:
the 808 glides, a melodic line anchored at B. Details in
`calibration/ground-truth.md`.
