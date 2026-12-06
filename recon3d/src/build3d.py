"""Step 8: assemble an element in 3D and tally every bar against the BBS.

The element data (bars, concrete, tubes, projecting marks, inserts) lives in el_<element>.py.
Every bar = list of SHARP corner points of its centre-line + centre-line bend radius R (= inner r + d/2).
Length = sum(segments) - sum(2 R tan(theta/2)) + sum(R theta)  (exact for a filleted polyline).
All positions come from the drawing (notes/04, 07, this file's comments). Nothing is fitted to the BBS.

usage: python3 build3d.py <element e.g. PW-GF-02> <bbs.json> <out_dir>   (writes <out_dir>/<KEY>.step8_check.txt, .bars3d.json, .inserts3d.json)
"""
import importlib
import json
import math
import sys

import numpy as np

UNIT = lambda d: math.pi / 4 * (d / 1000) ** 2 * 7860  # kg/m (step 1)


# ---------------------------------------------------------------- geometry
def fillet(corners, R, step=10.0):
    """centre-line length + sampled points of a polyline whose corners are filleted with radius R."""
    P = [np.array(p, float) for p in corners]
    if len(P) == 2 or R == 0:
        L = sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(len(P) - 1))
        return L, sample_poly(P, step)
    tang = []  # (A, B, centre, n, u1, theta) per interior corner
    L = sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(len(P) - 1))
    for i in range(1, len(P) - 1):
        u1 = (P[i] - P[i - 1]) / np.linalg.norm(P[i] - P[i - 1])
        u2 = (P[i + 1] - P[i]) / np.linalg.norm(P[i + 1] - P[i])
        th = math.acos(max(-1, min(1, float(u1 @ u2))))
        if th < 1e-9:
            tang.append(None)
            continue
        T = R * math.tan(th / 2)
        L += -2 * T + R * th
        A = P[i] - T * u1
        n = u2 - (u2 @ u1) * u1
        n /= np.linalg.norm(n)
        tang.append((A, P[i] + T * u2, A + R * n, n, u1, th))
    pts = [P[0]]
    for i in range(1, len(P) - 1):
        t = tang[i - 1]
        if t is None:
            continue
        A, B, C, n, u1, th = t
        pts += sample_poly([pts[-1], A], step)[1:]
        k = max(6, int(math.ceil(R * th / 3.0)))  # arcs: <= 3 mm chords (sagitta < 0.05 mm) so bends render true
        pts += [C + R * (-n * math.cos(f) + u1 * math.sin(f)) for f in np.linspace(0, th, k + 1)[1:]]
    pts += sample_poly([pts[-1], P[-1]], step)[1:]
    return L, pts


def sample_poly(P, step):
    out = [np.array(P[0], float)]
    for a, b in zip(P[:-1], P[1:]):
        a, b = np.array(a, float), np.array(b, float)
        n = max(1, int(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * k / n for k in range(1, n + 1)]
    return out


def spread(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)] if n > 1 else [a]


# ---------------------------------------------------------------- check
def main():
    E = importlib.import_module("el_" + sys.argv[1].lower().replace("-", ""))
    bars, cover, in_tube, PROJECTING = E.bars, E.cover, E.in_tube, E.PROJECTING
    in_pocket = getattr(E, "in_pocket", None)
    bbs = json.load(open(sys.argv[2]))
    out = sys.argv[3]
    ref, T = {}, dict(n=0, L=0, kg=0.0)
    for t in bbs["tables"]:
        for r in t["rows"]:
            if "_total" in r:
                T["n"] += int(r["_total"]["Quantity"]); T["L"] += int(r["_total"]["Total Bar Length"].split()[0])
                T["kg"] += float(r["_total"]["Weight"].split()[0])
            if "Schedule Mark" in r:
                ref[r["Schedule Mark"]] = dict(dia=int(r["Bar Diameter"].split()[0]), L=int(r["Bar Length"].split()[0]),
                                               qty=int(r["Quantity"]), kg=float(r["Weight"].split()[0]), shape=r["Shape"])
    allbars = bars()
    rep = []
    w = lambda s: (rep.append(s), print(s))
    w(f"Step 8 - {E.TITLE} 3D tally (centre-line length vs BBS; pass if BBS-25 < L <= BBS)\n")
    w(f"{'mark':4s} {'dia':>3s} {'qty':>7s} {'BBS L':>6s} {'3D L min..max':>17s} {'len':>4s} {'BBS kg':>7s} {'3D kg':>7s} {'min cover':>9s} {'out mm/bar':>10s} {'bars in tube':>12s}" + (f" {'in pocket':>9s}" if in_pocket else ""))
    tot = dict(n=0, Lbbs=0, kg_bbs=0, kg3d=0)
    ok_all = True
    findings = []
    geo = []
    for m, r in ref.items():
        bs = [b for b in allbars if b["mark"] == m]
        Ls, covs, outs, tubes, outmm, tubebars, pockbars = [], [], 0, 0, [], 0, 0
        for b in bs:
            L, pts = fillet(b["corners"], b["R"])
            b["L"] = L
            Ls.append(L)
            o, om, tb, pk = 0, 0.0, False, False
            prev = None
            for ip, p in enumerate(pts):
                c = cover(p)
                if c is None:
                    o += 1
                    if prev is not None and cover(prev) is None:
                        om += float(np.linalg.norm(p - prev))
                elif m not in PROJECTING:
                    covs.append(c - b["dia"] / 2)
                if in_tube(p, b["dia"]):
                    tubes += 1; tb = True
                if in_pocket and 0 < ip < len(pts) - 1 and in_pocket(p, b["dia"]):  # flat bar ends never enter
                    pk = True
                prev = p
            outs += o
            outmm.append(om)
            tubebars += tb
            pockbars += pk
            geo.append(dict(mark=m, dia=b["dia"], L=round(L, 1), pts=[[round(v, 1) for v in p] for p in pts]))
        n_ok = len(bs) == r["qty"] and all(b["dia"] == r["dia"] for b in bs)
        l_ok = all(r["L"] - 25 < L <= r["L"] for L in Ls)
        o_ok = outs == 0 or m in PROJECTING
        kg3d = sum(Ls) / 1000 * UNIT(r["dia"])
        kg_bbs = round(r["qty"] * r["L"] / 1000 * UNIT(r["dia"]), 2)
        ok = n_ok and l_ok and abs(kg_bbs - r["kg"]) < 0.006  # the BBS tally
        geo_flag = (not o_ok) or (covs and min(covs) < 0) or tubebars > 0 or pockbars > 0
        if geo_flag:
            findings.append(m)
        ok_all &= ok
        tot["n"] += len(bs); tot["Lbbs"] += r["qty"] * r["L"]; tot["kg_bbs"] += kg_bbs; tot["kg3d"] += kg3d
        w(f"{m:4s} T{r['dia']:<2d} {len(bs):3d}/{r['qty']:<3d} {r['L']:6d} {min(Ls):8.1f}..{max(Ls):8.1f} {'OK' if l_ok else 'FAIL':>4s} "
          f"{r['kg']:7.2f} {kg3d:7.2f} {(f'{min(covs):9.1f}' if covs else '       --')} {max(outmm):10.0f} {tubebars:12d}" + (f" {pockbars:9d}" if in_pocket else "") + f"  {'✅' if ok else '❌'}{' ⚠️' if geo_flag else ''}")
    ok_all &= tot["n"] == T["n"] and tot["Lbbs"] == T["L"] and abs(tot["kg_bbs"] - T["kg"]) < 0.02
    w(f"\nTOTAL bars {tot['n']} (BBS {T['n']}) | BBS length {tot['Lbbs']} mm (BBS {T['L']}) | weight from BBS lengths {tot['kg_bbs']:.2f} kg (BBS {T['kg']:.2f})"
      f" | weight of the 3D centre-lines {tot['kg3d']:.2f} kg")
    w("TALLY (count, length, weight vs BBS): " + ("ALL MARKS PASS ✅" if ok_all else "SOME MARKS FAIL ❌"))
    w("GEOMETRY FINDINGS ⚠️ (drawn positions: bar outside the concrete, cover < 0, in a tube or pocket): " + (" ".join(findings) or "none"))
    w(f"\ncolumns: 'out mm/bar' = centre-line length outside the concrete (allowed only for projecting marks {' '.join(sorted(PROJECTING))});"
      " 'bars in tube' = bars whose surface enters a dowel tube; 'min cover' = concrete surface to bar surface, mm (non-projecting marks)"
      + ("; 'in pocket' = bars whose surface enters a shear-key pocket" if in_pocket else ""))
    open(f"{out}/{E.KEY}.step8_check.txt", "w").write("\n".join(rep) + "\n")
    json.dump(geo, open(f"{out}/{E.KEY}.bars3d.json", "w"))
    json.dump(E.INSERTS, open(f"{out}/{E.KEY}.inserts3d.json", "w"))


if __name__ == "__main__":
    main()
