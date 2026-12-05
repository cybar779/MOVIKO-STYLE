# -*- coding: utf-8 -*-
"""
collision_check.py — cek tembus (interpenetrasi) antar karakter/furnitur di tiap shot.
  python scripts/collision_check.py            -> sampel tiap 12 frame
Output: ringkasan + output/collision_report.txt  (exit code 1 bila ada penetrasi > toleransi)
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "python-renderer"))
from config import SHOTS, OUT_DIR
import shots

TOL = 0.03   # meter


def surface_points(center, size, R, n=5):
    h = np.asarray(size) * 0.5
    g = np.linspace(-1, 1, n)
    X, Y, Z = np.meshgrid(g, g, g, indexing="ij")
    P = np.stack([X, Y, Z], -1).reshape(-1, 3)
    P = P[(np.abs(P) > 0.999).any(1)] * h
    return P @ np.asarray(R).T + center


def inside_depth(points, center, size, R):
    """Kedalaman penetrasi titik ke dalam OBB (positif = di dalam)."""
    h = np.asarray(size) * 0.5
    local = (points - center) @ np.asarray(R)          # R ortonormal
    d = h - np.abs(local)
    inside = (d > 0).all(1)
    return np.where(inside, d.min(1), 0.0)


def main():
    worst = []
    frames = []
    for s in SHOTS:
        frames += list(range(s["start"], s["end"], 12))
    for f in frames:
        sc, meta = shots.compose(f)
        cols = sc.colliders
        for i, (oa, na, ca, sa, Ra) in enumerate(cols):
            pts = surface_points(ca, sa, Ra)
            for j, (ob, nb, cb, sb, Rb) in enumerate(cols):
                if i == j or oa == ob:
                    continue
                if oa == "furn" and ob == "furn":
                    continue
                dep = inside_depth(pts, cb, sb, Rb)
                m = float(dep.max())
                if m > TOL:
                    worst.append((m, f, shots.get_shot(f)["id"], oa, na, ob, nb))
    worst.sort(reverse=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    lines = ["Collision check (toleransi %.0f cm), %d frame disampel" % (TOL * 100, len(frames))]
    if not worst:
        lines.append("OK — tidak ada penetrasi di atas toleransi.")
    else:
        lines.append("PENETRASI TERDETEKSI (top 25):")
        for m, f, sid, oa, na, ob, nb in worst[:25]:
            lines.append("  %.1f cm  frame %d shot %s: %s/%s <-> %s/%s" % (m * 100, f, sid, oa, na, ob, nb))
    txt = "\n".join(lines)
    print(txt)
    open(os.path.join(OUT_DIR, "collision_report.txt"), "w").write(txt + "\n")
    sys.exit(1 if worst else 0)


if __name__ == "__main__":
    main()
