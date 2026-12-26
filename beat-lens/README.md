# Beat Lens v1 — first working signal

Muse's ear for a track: turns an audio file into a timestamped feature map
(JSON) plus a hardness curve (PNG) that Muse can read.

Hardness = onset force x low-end energy (sub 20-60 Hz + bass 60-250 Hz) x
loudness, per ~0.5s slice, normalised 0..1 within the track.

## Run
    .venv/bin/python analyze.py <audio-file> [out-dir]

Outputs `<name>.beatlens.json` and `<name>.hardness.png` in the out dir.

## Verified (2026-12-26)
Synthetic 40s test track with known sections: soft intro 0-8s, drop 8-20s,
breakdown 20-26s, harder drop 26-40s. Curve read back exactly: 0.00 intro,
0.15-0.32 first drop, 0.00 breakdown, 0.57-1.00 final drop. Tempo 143.6
(true 140). Top moments all inside the drops.

## Known weak layer
Section boundaries are approximate: caught 19.7s (true 20), missed the
quiet 8s entrance, split the final drop twice. Refinement is the
"add details" pass, per the build order: first working signal, then resolution.
