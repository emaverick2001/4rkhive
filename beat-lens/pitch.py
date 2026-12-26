"""Pitch layer: does a sustained sub glide, or hold and step?

Answers the question the hardness map cannot: on a track whose sub is
a sustained floor, does the pitch move continuously between notes
(glide) or jump and hold (step)? Method: lowpass to the sub/bass
region, track pitch with librosa.pyin (already in the venv, no new
dependency), find stable plateaus, classify the transitions.

Usage: .venv/bin/python pitch.py <audio> <t_start> <t_end>
Example (Foreign's floor): .venv/bin/python pitch.py foreign.wav 27 89
"""
import sys
import numpy as np
import librosa
from scipy.signal import butter, sosfilt

NOTE = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def name(midi):
    m = int(round(midi))
    return f"{NOTE[m % 12]}{m // 12 - 1}"


def main(path, t0, t1):
    y, sr = librosa.load(path, sr=22050, mono=True)
    sos = butter(4, 300, btype="lowpass", fs=sr, output="sos")
    yf = sosfilt(sos, y)
    f0, voiced, _ = librosa.pyin(yf, fmin=30, fmax=300, sr=sr, hop_length=512)
    times = librosa.times_like(f0, sr=sr, hop_length=512)
    midi = librosa.hz_to_midi(np.where(f0 > 0, f0, np.nan))
    sel = (times >= t0) & (times <= t1) & voiced & ~np.isnan(midi)
    t, m = times[sel], midi[sel]
    if len(m) < 50:
        print("not enough voiced low pitch in that window")
        return
    # median smooth, 5 frames (~0.12s)
    k = 5
    ms = np.array([np.median(m[max(0, i - k):i + k + 1]) for i in range(len(m))])

    plateaus = []  # (t_start, t_end, median_midi)
    i = 0
    while i < len(ms):
        j = i
        while j < len(ms) and abs(ms[j] - ms[i]) <= 0.35:
            j += 1
        if j - i >= 18:  # >= ~0.42s stable
            plateaus.append((t[i], t[j - 1], float(np.median(ms[i:j]))))
            i = j
        else:
            i += 1
    print(f"plateaus in {t0}-{t1}s: {len(plateaus)}")
    glides = steps = 0
    for idx, (a, b, med) in enumerate(plateaus):
        print(f"  {a:6.2f}-{b:6.2f}s  {name(med)}  ({med:.2f})")
        if idx + 1 < len(plateaus):
            gap = plateaus[idx + 1][0] - b
            dm = plateaus[idx + 1][2] - med
            if abs(dm) > 0.5 and gap >= 0.08:
                glides += 1
                kind = "GLIDE"
            else:
                steps += 1
                kind = "step"
            print(f"      -> {kind} ({dm:+.2f} semitones over {gap:.2f}s)")
    print(f"verdict data: {glides} glides, {steps} steps between plateaus")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))
