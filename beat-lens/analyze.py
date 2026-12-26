#!/usr/bin/env python3
"""
Beat Lens v2 — the resolution pass.

Reads an audio file and writes:
  <name>.beatlens.json  timestamped feature map (the part Muse reads)
  <name>.hardness.png   the hardness curve as an image

Features per time slice (~0.5s hop):
  onset      transient force (how hard hits land)
  sub        energy 20-60 Hz (the 808 floor)
  bass       energy 60-250 Hz
  loud       RMS loudness proxy
  bright     spectral centroid (timbre brightness)
  hardness   onset x low-end x loudness, normalised 0..1

Plus: tempo estimate, section boundaries from multi-channel novelty
with a segment-merge pass (v2),
and the top hardness moments with timestamps.

Usage: analyze.py <audio-file> [out-dir]
"""
import json
import sys
from pathlib import Path

import numpy as np
import librosa
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def band_energy(S_mag, freqs, lo, hi):
    mask = (freqs >= lo) & (freqs < hi)
    if not mask.any():
        return np.zeros(S_mag.shape[1])
    return np.mean(S_mag[mask, :] ** 2, axis=0)


def norm(x):
    x = np.asarray(x, dtype=float)
    lo, hi = np.percentile(x, 5), np.percentile(x, 99)
    if hi - lo < 1e-9:
        return np.zeros_like(x)
    return np.clip((x - lo) / (hi - lo), 0, 1)


def main():
    if len(sys.argv) < 2:
        print("usage: analyze.py <audio-file> [out-dir]")
        return 1
    src = Path(sys.argv[1])
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else src.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = src.stem.replace(" ", "_")

    y, sr = librosa.load(str(src), sr=22050, mono=True)
    duration = float(librosa.get_duration(y=y, sr=sr))

    hop = 1024
    S = np.abs(librosa.stft(y, hop_length=hop))
    freqs = librosa.fft_frequencies(sr=sr)
    times = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr, hop_length=hop)

    onset = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    onset = onset[: S.shape[1]] if len(onset) >= S.shape[1] else np.pad(onset, (0, S.shape[1] - len(onset)))
    rms = librosa.feature.rms(S=S)[0]
    centroid = librosa.feature.spectral_centroid(S=S, sr=sr)[0]
    sub = band_energy(S, freqs, 20, 60)
    bass = band_energy(S, freqs, 60, 250)

    tempo, _ = librosa.beat.beat_track(y=y, sr=sr, hop_length=hop)
    tempo = float(np.atleast_1d(tempo)[0])

    # ~0.5s slices
    slice_len = max(1, int(0.5 * sr / hop))
    n = (len(times) // slice_len) * slice_len
    def sl(x):
        return x[:n].reshape(-1, slice_len).mean(axis=1)
    t_s = sl(times)
    onset_s, rms_s = sl(onset), sl(rms)
    sub_s, bass_s, cent_s = sl(sub), sl(bass), sl(centroid)

    low = norm(sub_s) * 0.6 + norm(bass_s) * 0.4
    hardness = norm(norm(onset_s) * low * norm(rms_s))

    # Section boundaries (v2): windowed multi-channel novelty.
    # The detector compares the mean channel levels of the ~4s before and
    # after each slice across every channel the lens hears (hardness, sub,
    # bass, loudness, brightness). Sustained change scores; slice-to-slice
    # jitter averages out. That is what lets it catch quiet entrances (bass
    # arriving under a steady melody, the sub floor leaving) that v1's
    # loudness-driven novelty missed, and what stops single drops being
    # split by their own internal hits.
    sub_n, bass_n, loud_n, bright_n = norm(sub_s), norm(bass_s), norm(rms_s), norm(cent_s)
    F = np.stack([hardness, sub_n, bass_n, loud_n, bright_n], axis=1)
    wts = np.array([1.0, 0.9, 0.7, 0.6, 0.5])
    W = 8  # slices, about 4s each side
    nov = np.zeros(len(F))
    for i in range(len(F)):
        a, b = F[max(0, i - W):i], F[i:i + W]
        if len(a) and len(b):
            nov[i] = float(np.sqrt(np.sum(wts * (a.mean(axis=0) - b.mean(axis=0)) ** 2)))
    med = float(np.median(nov))
    mad = float(np.median(np.abs(nov - med))) + 1e-9
    thresh = max(0.35, med + 2.5 * mad)
    cand = []
    for i in range(2, len(nov) - 2):
        if nov[i] == nov[max(0, i - 4):i + 5].max() and nov[i] > thresh:
            t = float(t_s[i])
            if cand and t - cand[-1][0] < 5:  # too close: keep the stronger
                if nov[i] > cand[-1][1]:
                    cand[-1] = (t, float(nov[i]))
            else:
                cand.append((t, float(nov[i])))
    # Merge pass: drop boundaries that would leave a segment shorter than
    # ~5s, keeping the stronger boundary. A boundary that does not separate
    # two real stretches of music is not a section change.
    bounds = [t for t, _ in cand]
    nv = {t: v for t, v in cand}
    changed = True
    while changed:
        changed = False
        edges = [0.0] + bounds + [duration]
        for j in range(len(bounds)):
            if edges[j + 1] - edges[j] < 5 or edges[j + 2] - edges[j + 1] < 5:
                bounds.pop(j)
                changed = True
                break
    sections = [0.0] + bounds + [round(duration, 1)]

    top_idx = np.argsort(hardness)[::-1]
    top, used = [], []
    for i in top_idx:
        if all(abs(t_s[i] - u) > 5 for u in used):
            top.append({"t": round(float(t_s[i]), 1), "hardness": round(float(hardness[i]), 2)})
            used.append(t_s[i])
        if len(top) == 10:
            break
    top.sort(key=lambda d: d["t"])

    slices = [
        {
            "t": round(float(t_s[i]), 1),
            "onset": round(float(norm(onset_s)[i]), 3),
            "sub": round(float(norm(sub_s)[i]), 3),
            "bass": round(float(norm(bass_s)[i]), 3),
            "loud": round(float(norm(rms_s)[i]), 3),
            "bright_hz": int(cent_s[i]),
            "hardness": round(float(hardness[i]), 3),
        }
        for i in range(len(t_s))
    ]

    result = {
        "file": src.name,
        "duration_s": round(duration, 1),
        "tempo_bpm": round(tempo, 1),
        "sections_s": [round(s, 1) for s in sections],
        "top_hardness_moments": top,
        "mean_hardness": round(float(hardness.mean()), 3),
        "max_hardness": round(float(hardness.max()), 3),
        "slices": slices,
    }
    json_path = out_dir / f"{stem}.beatlens.json"
    json_path.write_text(json.dumps(result, indent=1))

    fig, ax = plt.subplots(figsize=(14, 3.2))
    ax.plot(t_s, hardness, color="#7C4DFF", lw=1.2)
    ax.fill_between(t_s, hardness, color="#7C4DFF", alpha=0.25)
    for s in sections[1:-1]:
        ax.axvline(s, color="#FF7043", lw=0.8, alpha=0.7)
    for m in sorted(top, key=lambda d: -d["hardness"])[:5]:
        ax.annotate(f"{m['t']:.0f}s", (m["t"], m["hardness"]),
                    textcoords="offset points", xytext=(0, 6),
                    ha="center", fontsize=8, color="#333")
    ax.set_xlim(0, duration)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("seconds")
    ax.set_ylabel("hardness")
    ax.set_title(f"Beat Lens — {src.name}  ({duration:.0f}s, ~{tempo:.0f} BPM)")
    fig.tight_layout()
    png_path = out_dir / f"{stem}.hardness.png"
    fig.savefig(png_path, dpi=110)

    print(f"wrote {json_path}")
    print(f"wrote {png_path}")
    print(f"duration {duration:.1f}s  tempo ~{tempo:.1f} BPM  sections {len(sections) - 1}  mean hardness {hardness.mean():.2f}")
    by_hard = sorted(top, key=lambda d: -d["hardness"])
    print("top moments:", ", ".join(f"{m['t']:.0f}s ({m['hardness']:.2f})" for m in by_hard[:5]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
