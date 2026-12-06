"""Step 8b: bar-to-bar clash check on the 3D centre-lines (bars3d.json from build3d.py).

Two bars clash where their surfaces overlap: centre-line distance < (d1 + d2) / 2.
overlap = (d1 + d2) / 2 - distance.  > TOL = real clash; 0..TOL = touching (normal tying contact / Revit rounding).
usage: python3 clash.py <out_dir> <KEY>   -> <out_dir>/<KEY>.clashes.json, prints a summary
"""
import collections
import json
import sys

import numpy as np
from scipy.spatial import cKDTree

STEP = 3.0  # mm between samples
TOL = 1.0   # overlap up to 1 mm = touching (Revit positions are rounded to ~0.1-1 mm)


def densify(pts):
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.asarray(a), np.asarray(b)
        n = max(1, int(np.ceil(np.linalg.norm(b - a) / STEP)))
        out += [a + (b - a) * k / n for k in range(n)]
    out.append(np.asarray(pts[-1]))
    return out


def main():
    out, KEY = sys.argv[1], sys.argv[2]  # usage: clash.py <out_dir> <KEY e.g. 01_PW-GF-02>
    bars = json.load(open(f"{out}/{KEY}.bars3d.json"))
    nb = len(bars)
    try:  # anchor plates (point clouds) from the element module; checked against bars only
        bars += json.load(open(f"{out}/{KEY}.inserts3d.json"))
    except FileNotFoundError:
        pass
    P, ID = [], []
    for i, b in enumerate(bars):
        for p in (b["pts"] if i >= nb else densify(b["pts"])):
            P.append(p)
            ID.append(i)
    P, ID = np.array(P), np.array(ID)
    dia = np.array([b["dia"] for b in bars])
    pairs = cKDTree(P).query_pairs(r=20.5, output_type="ndarray")
    pairs = pairs[(ID[pairs[:, 0]] != ID[pairs[:, 1]]) & ((ID[pairs[:, 0]] < nb) | (ID[pairs[:, 1]] < nb))]
    i, j = ID[pairs[:, 0]], ID[pairs[:, 1]]
    dist = np.linalg.norm(P[pairs[:, 0]] - P[pairs[:, 1]], axis=1)
    ov = (dia[i] + dia[j]) / 2 - dist
    keep = ov > 0
    worst = {}
    for a, b, o, k in zip(i[keep], j[keep], ov[keep], pairs[keep][:, 0]):
        key = (min(a, b), max(a, b))
        if key not in worst or o > worst[key][0]:
            worst[key] = (float(o), P[k].tolist())
    rows = []
    for (a, b), (o, p) in worst.items():
        rows.append(dict(a=int(a), b=int(b), ma=bars[a]["mark"], mb=bars[b]["mark"], overlap=round(o, 1), at=[round(v, 1) for v in p]))
    json.dump(rows, open(f"{out}/{KEY}.clashes.json", "w"))
    S = collections.defaultdict(lambda: [0, 0, 0.0])
    for r in rows:
        k = tuple(sorted((r["ma"], r["mb"])))
        S[k][0 if r["overlap"] <= TOL else 1] += 1
        S[k][2] = max(S[k][2], r["overlap"])
    print(f"{'pair':8s} {'touch<=1mm':>10s} {'CLASH>1mm':>9s} {'max overlap':>11s}")
    for k, (t, c, m) in sorted(S.items(), key=lambda kv: -kv[1][1]):
        print(f"{k[0]+'-'+k[1]:8s} {t:10d} {c:9d} {m:11.1f}")
    print(f"\nreal clashes (> {TOL} mm): {sum(v[1] for v in S.values())} bar pairs")


if __name__ == "__main__":
    main()
