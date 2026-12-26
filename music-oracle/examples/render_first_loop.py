"""Structural render of the Music Oracle first loop, for Beat Lens grading.

Implements the exact arrangement in music-oracle/examples/first-loop.md:
D minor, 140 BPM, 8 bars. Piano bed + melody all 8 bars; half-time trap
drums and gliding 808 only in bars 5-8 (withhold, then land).
Synthesis is deliberately simple: the lens grades structure, not timbre.
"""
import numpy as np
import soundfile as sf

SR = 22050
BPM = 140.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT
NBARS = 8
DUR = BAR * NBARS
N = int(DUR * SR)
out = np.zeros(N)

def mf(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)

def add(seg, t0, gain=1.0):
    i = int(t0 * SR)
    j = min(N, i + len(seg))
    if j > i:
        out[i:j] += gain * seg[: j - i]

def piano_tone(midi, dur, bright=1.0):
    f = mf(midi)
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t / (1.1 * bright))
    sig = (np.sin(2 * np.pi * f * t)
           + 0.5 * np.sin(2 * np.pi * 2 * f * t)
           + 0.25 * np.sin(2 * np.pi * 3 * f * t)
           + 0.12 * np.sin(2 * np.pi * 4 * f * t))
    return sig * env

CHORDS = [  # two bars each: Dm, Bb, F, C
    [50, 53, 57, 60], [50, 53, 57, 60],
    [46, 50, 53, 57], [46, 50, 53, 57],
    [53, 57, 60, 64], [53, 57, 60, 64],
    [48, 52, 55, 59], [48, 52, 55, 59],
]
MELODY = [  # 8 eighth-notes per bar, one singable line
    [65, 69, 72, 69, 65, 69, 74, 72],
    [69, 67, 65, 64, 65, 62, 65, 69],
    [74, 72, 70, 69, 65, 62, 65, 70],
    [69, 67, 65, 62, 65, 67, 69, 70],
    [69, 72, 77, 72, 69, 65, 69, 72],
    [77, 76, 72, 69, 65, 69, 67, 65],
    [67, 72, 76, 72, 67, 64, 67, 71],
    [72, 71, 67, 64, 62, 64, 67, 72],
]
for b in range(NBARS):
    t0 = b * BAR
    for k, m in enumerate(CHORDS[b]):  # slight ascending stagger, cinematic
        add(piano_tone(m, BAR * 1.05, bright=0.9), t0 + k * 0.03, gain=0.16)
    for k, m in enumerate(MELODY[b]):
        add(piano_tone(m, BEAT * 0.55, bright=1.4), t0 + k * (BEAT / 2), gain=0.20)

def kick():
    t = np.arange(int(0.28 * SR)) / SR
    f = 120 * np.exp(-t / 0.05) + 43
    ph = np.cumsum(f) / SR
    return np.sin(2 * np.pi * ph) * np.exp(-t / 0.09)

def snare():
    t = np.arange(int(0.22 * SR)) / SR
    rng = np.random.default_rng(7)
    noise = rng.standard_normal(len(t)) * np.exp(-t / 0.05)
    body = np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.06)
    return noise * 0.7 + body * 0.5

def hat(dur=0.05):
    t = np.arange(int(dur * SR)) / SR
    rng = np.random.default_rng(3)
    n = rng.standard_normal(len(t))
    hp = np.diff(np.concatenate([[0.0], n]))  # crude highpass
    return hp * np.exp(-t / (dur / 2.5))

KICKS = {4: [0, 2.5], 5: [0], 6: [0, 2.5], 7: [0, 1.5, 2.5]}  # bar -> beats
for b, beats in KICKS.items():
    for bt in beats:
        add(kick(), b * BAR + bt * BEAT, gain=0.85)
for b in range(4, 8):
    add(snare(), b * BAR + 2 * BEAT, gain=0.5)  # snare on the 3
    for k in range(8):
        add(hat(), b * BAR + k * (BEAT / 2), gain=0.16)
    if b == 7:  # last-bar roll
        for k in range(4):
            add(hat(0.03), b * BAR + 3.5 * BEAT + k * (BEAT / 8), gain=0.14)

# Gliding 808: bars 5-6 root F1, bar 7 C2, bar 8 C2 gliding down to G1.
SEG = [(4, 29, 29), (5, 29, 29), (6, 36, 36), (7, 36, 31)]  # bar, from-midi, to-midi
for b, m0, m1 in SEG:
    t0 = b * BAR
    n = int(BAR * SR)
    t = np.arange(n) / SR
    f0, f1 = mf(m0), mf(m1)
    glide = np.clip(t / (BAR * 0.5), 0, 1) if m0 != m1 else np.zeros(n)
    freq = f0 * (f1 / f0) ** glide
    ph = np.cumsum(freq) / SR
    env = np.minimum(1.0, t / 0.02) * np.exp(-t / (BAR * 1.4))
    add(np.sin(2 * np.pi * ph) * env, t0, gain=0.75)

peak = np.max(np.abs(out))
out = out / peak * 0.9
sf.write("/home/hatch/workspace/beat-lens/first_loop_render.wav", out, SR)
print(f"rendered {DUR:.2f}s, sub lands at bar 5 = {4 * BAR:.2f}s")
