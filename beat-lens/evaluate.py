"""Score Beat Lens section maps against the calibration ground truth.

Uses mir_eval (MIT) for pairwise segmentation metrics, plus the standard
boundary hit-rate at +-0.5s and +-3s windows, computed plainly.
Ground truth lives in calibration/ground-truth.md; the reference
boundaries below are the verified facts from that file, nothing else.

Usage: .venv/bin/python evaluate.py
"""
import json
import numpy as np
import mir_eval.segment

ROWS = [
    # name, beatlens json, duration, verified reference boundaries, note
    ("test_track", "calibration/test_track.beatlens.json", 40.0,
     [8.0, 20.0, 26.0], "synthetic truth, full"),
    ("Discoverycore1", "calibration/Discoverycore1.beatlens.json", 18.5,
     [7.6], "one verified boundary, full"),
    ("foreign", "calibration/foreign.beatlens.json", 96.1,
     [14.0, 27.1, 89.0],
     "verified skeleton only (entrance, drop, outro); middle boundaries "
     "ungraded, so extra estimated boundaries count against precision"),
    ("first_loop (oracle)", "out/first_loop_render.beatlens.json", 13.71,
     [6.86], "composed truth: the midpoint change the lens missed"),
    # lovbug_the_beginning: deliberately unscored. Its early boundaries
    # are detected but unverified; there is no reference to score against.
]


def intervals(boundaries, duration):
    pts = [0.0] + sorted(boundaries) + [duration]
    return np.array([(pts[i], pts[i + 1]) for i in range(len(pts) - 1)])


def hit_rate(ref, est, window):
    if not ref:
        return None, None, None
    hits = sum(1 for r in ref if any(abs(r - e) <= window for e in est))
    matched = sum(1 for e in est if any(abs(r - e) <= window for r in ref))
    rec = hits / len(ref)
    prec = matched / len(est) if est else 0.0
    f = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    return prec, rec, f


def main():
    print(f"{'row':<22} {'pairF':>6} {'hitF@0.5s':>10} {'hitF@3s':>9}")
    for name, path, dur, ref, note in ROWS:
        d = json.load(open(path))
        est = [s for s in d["sections_s"] if 0.0 < s < dur]
        ri, ei = intervals(ref, dur), intervals(est, dur)
        _, _, pair_f = mir_eval.segment.pairwise(
            ri, list(range(len(ri))), ei, list(range(len(ei))))
        _, _, f05 = hit_rate(ref, est, 0.5)
        _, _, f3 = hit_rate(ref, est, 3.0)
        print(f"{name:<22} {pair_f:>6.3f} {f05:>10.3f} {f3:>9.3f}   ({note})")
    print("lovbug_the_beginning     UNSCORED: no verified reference exists yet")


if __name__ == "__main__":
    main()
