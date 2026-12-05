"""Step 8: assemble PW-GF-01 in 3D and tally every bar against the BBS.

Frame (notes/04): X 0-1310 across, Y 0-9095 up, Z 0-200 through (Z=0 corbel face, Z=200 mould face).
Every bar = list of SHARP corner points of its centre-line + centre-line bend radius R (= inner r + d/2).
Length = sum(segments) - sum(2 R tan(theta/2)) + sum(R theta)  (exact for a filleted polyline).
All positions come from the drawing (notes/04, 07, this file's comments). Nothing is fitted to the BBS.

usage: python3 build3d.py <bbs.json> <out_dir>
"""
import json
import math
import sys

import numpy as np
from shapely.geometry import Point, Polygon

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


# ---------------------------------------------------------------- the bars (drawn positions)
def bars():
    B = []
    add = lambda mark, d, R, corners: B.append(dict(mark=mark, dia=d, R=R, corners=corners))

    # A  T8 straight, Z 34, X 66->1240, 62 @ Y 34..9061 (S1)
    for y in spread(34, 9061, 62):
        add("A", 8, 0, [(66, y, 34), (1240, y, 34)])
    # A1 T8 straight, Z 166, X 30->1280, 61 @ Y 34..9021 (S1)
    for y in spread(34, 9021, 61):
        add("A1", 8, 0, [(30, y, 166), (1280, y, 166)])
    # B  T8 U 400/140/400, r 4d=32 -> R 36. Back at X 74 / 1236, tips X 470 / 840, legs Z 34 / 166. 61+61 @ Y 85.2..9003.7
    for y in spread(85.2, 9003.7, 61):
        add("B", 8, 36, [(470, y, 34), (74, y, 34), (74, y, 166), (470, y, 166)])
        add("B", 8, 36, [(840, y, 34), (1236, y, 34), (1236, y, 166), (840, y, 166)])
    # B1 T8 U 440/90/440, r 2d=16 -> R 20. Back centre-line X 4 / 1306 (outer face X 0 / 1310; S2 + S3 lines 0/8), tips X 440 / 870,
    #    legs Z 34 / 120 (S4). left 46 @ Y 120..8995, right 46 @ Y 100..8995
    for y in spread(120, 8995, 46):
        add("B1", 8, 20, [(440, y, 34), (4, y, 34), (4, y, 120), (440, y, 120)])
    for y in spread(100, 8995, 46):
        add("B1", 8, 20, [(870, y, 34), (1306, y, 34), (1306, y, 120), (870, y, 120)])
    # C  T8 L 580/300, R 20 (2d assumed; 4d also passes). 300 leg at Z 158 from Y 8721 up to bend at Y 9017,
    #    580 leg along Z to -420 (S1/S4). X 100..1210 (7, @185)
    for x in spread(100, 1210, 7):
        add("C", 8, 20, [(x, 8721, 158), (x, 9017, 158), (x, 9017, -420)])
    # D  T10 closed tie M_T1, r 30 -> R 35 (S3). Rect X 535..775 x Z -220..165, both 135deg hooks at corner (570,-185),
    #    60 mm tails. Sharp corners: hook corners lie 84.5 (=35 tan 67.5) beyond the tangent points.
    T = 35 * math.tan(math.radians(67.5))
    for y in (4467.7, 4533.0, 4598.2):
        t1 = (594.7 + 60 * .7071, -209.7 + 60 * .7071)
        t2 = (545.3 + 60 * .7071, -160.3 + 60 * .7071)
        c = [t1, (535, -185 - T), (535, 165), (775, 165), (775, -220), (570 - T, -220), t2]
        add("D", 10, 35, [(x, y, z) for x, z in c])
    # E  T12 straight, Z 156.9, Y 30->9025, 15 @ X 36..1274
    for x in spread(36, 1274, 15):
        add("E", 12, 0, [(x, 30, 156.9), (x, 9025, 156.9)])
    # E1 T12 straight, Z 43.1, Y 30->9065 (S1), 14 @ X 75..1234
    for x in spread(75, 1234, 14):
        add("E1", 12, 0, [(x, 30, 43.1), (x, 9065, 43.1)])
    # F  T12 U 600/125/600, r 24 -> R 30. Legs Z 42 / 158. bottom: back Y 36, tips Y 630 (14 @ X 114..1194);
    #    top: back Y 9021, tips Y 8427 (13 @ X 114..1189)
    for x in spread(114, 1194, 14):
        add("F", 12, 30, [(x, 630, 42), (x, 36, 42), (x, 36, 158), (x, 630, 158)])
    for x in spread(114, 1189, 13):
        add("F", 12, 30, [(x, 8427, 42), (x, 9021, 42), (x, 9021, 158), (x, 8427, 158)])
    # G  T16 straight, X 103/1211 x Z 48.3/151.4, Y 30->9025
    for x in (103, 1211):
        for z in (48.3, 151.4):
            add("G", 16, 0, [(x, 30, z), (x, 9025, z)])
    # H  T16 U 800/1150/800, r 47.5 -> R 55.5, in-plane; legs X 86.3 / 1223.8; Z 64 and 134.8
    for z in (64, 134.8):
        add("H", 16, 55.5, [(86.3, 844, z), (86.3, 51.8, z), (1223.8, 51.8, z), (1223.8, 844, z)])
        add("H", 16, 55.5, [(86.3, 8211, z), (86.3, 9002.6, z), (1223.8, 9002.6, z), (1223.8, 8211, z)])
    # I  T20 straight, Z 100, Y 8095->9775, X 355/655/955
    for x in (355, 655, 955):
        add("I", 20, 0, [(x, 8095, 100), (x, 9775, 100)])
    # J  T20 Shape 8, R 80, plane X = 595 / 715 (S3). (Z,Y): (95,3490)(95,4480)(-125,4480)(-125,4890)  (S1 arcs)
    for x in (595, 715):
        add("J", 20, 80, [(x, y, z) for z, y in ((95, 3490), (95, 4480), (-125, 4480), (-125, 4890))])
    # K  T20 Shape 9 hairpin, R 80, plane X = 562.1 / 653.6 / 745.1 (S3).
    #    (Z,Y): (122.3,5514)(122.3,4620)(-205,4620)(-205,4440)(149.3,4440)(149.3,5265)  (S1 arcs)
    for x in (562.1, 653.6, 745.1):
        add("K", 20, 80, [(x, y, z) for z, y in ((122.3, 5514), (122.3, 4620), (-205, 4620), (-205, 4440), (149.3, 4440), (149.3, 5265))])
    # L  T20 shape 26 crank, R 80, Z 100. lower leg X 210 (1100) from Y 30 (drawn line starts at 38 only because bar A at Y 34 hides 30-38; cover 30), crank 60 over 360, upper leg X 150 (1160) to Y 9775.
    #    corner Y 1154.6 / 1514.6 from the straight ends 1148 / 1521 + tangent 6.6
    for xl, xu in ((210, 150), (1100, 1160)):
        add("L", 20, 80, [(xl, 30, 100), (xl, 1154.6, 100), (xu, 1514.6, 100), (xu, 9775, 100)])
    return B


# ---------------------------------------------------------------- concrete (notes/06)
PLAN = Polygon([(40, 0), (1270, 0), (1270, 130), (1310, 140), (1310, 190), (1300, 200), (10, 200), (0, 190), (0, 140), (40, 130)])
CORBEL_PLAN = Polygon([(505, -250), (805, -250), (805, 0), (505, 0)])
PLAN_C = PLAN.union(CORBEL_PLAN)
TUBES_X = (150, 355, 655, 955, 1160)  # Z centre 100 assumed (pocket centred), r 30, Y 25..1060


def top(z):
    return 9095 if z <= 70 else 9055 if z >= 80 else 9095 - 4 * (z - 70)


def cover(p):
    """distance from point to the concrete surface (negative/None if outside)."""
    x, y, z = p
    if y < 0 or (z >= 0 and y > top(z)):
        return None
    in_band = 4405 <= y <= 4655
    poly = PLAN_C if in_band else PLAN
    pt = Point(x, z)
    if not poly.contains(pt):
        return None
    d = poly.exterior.distance(pt)
    if z < 0:  # in the corbel
        d = min(d, y - 4405, 4655 - y)
    else:
        d = min(d, y, top(z) - y)
    return d


def in_tube(p, dia):
    x, y, z = p
    return y < 1060 and any(math.hypot(x - tx, z - 100) < 30 + dia / 2 for tx in TUBES_X)


PROJECTING = {"B1", "C", "I", "L", "J"}  # allowed to leave the concrete (notes/07)


# ---------------------------------------------------------------- check
def main():
    bbs = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    ref = {}
    for t in bbs["tables"]:
        for r in t["rows"]:
            if "Schedule Mark" in r:
                ref[r["Schedule Mark"]] = dict(dia=int(r["Bar Diameter"].split()[0]), L=int(r["Bar Length"].split()[0]),
                                               qty=int(r["Quantity"]), kg=float(r["Weight"].split()[0]), shape=r["Shape"])
    allbars = bars()
    rep = []
    w = lambda s: (rep.append(s), print(s))
    w("Step 8 - PW-GF-01 3D tally (centre-line length vs BBS; pass if BBS-25 < L <= BBS)\n")
    w(f"{'mark':4s} {'dia':>3s} {'qty':>7s} {'BBS L':>6s} {'3D L min..max':>17s} {'len':>4s} {'BBS kg':>7s} {'3D kg':>7s} {'min cover':>9s} {'out mm/bar':>10s} {'bars in tube':>12s}")
    tot = dict(n=0, Lbbs=0, kg_bbs=0, kg3d=0)
    ok_all = True
    geo = []
    for m, r in ref.items():
        bs = [b for b in allbars if b["mark"] == m]
        Ls, covs, outs, tubes, outmm, tubebars = [], [], 0, 0, [], 0
        for b in bs:
            L, pts = fillet(b["corners"], b["R"])
            b["L"] = L
            Ls.append(L)
            o, om, tb = 0, 0.0, False
            prev = None
            for p in pts:
                c = cover(p)
                if c is None:
                    o += 1
                    if prev is not None and cover(prev) is None:
                        om += float(np.linalg.norm(p - prev))
                elif m not in PROJECTING:
                    covs.append(c - b["dia"] / 2)
                if in_tube(p, b["dia"]):
                    tubes += 1; tb = True
                prev = p
            outs += o
            outmm.append(om)
            tubebars += tb
            geo.append(dict(mark=m, dia=b["dia"], L=round(L, 1), pts=[[round(v, 1) for v in p] for p in pts]))
        n_ok = len(bs) == r["qty"] and all(b["dia"] == r["dia"] for b in bs)
        l_ok = all(r["L"] - 25 < L <= r["L"] for L in Ls)
        o_ok = outs == 0 or m in PROJECTING
        kg3d = sum(Ls) / 1000 * UNIT(r["dia"])
        kg_bbs = round(r["qty"] * r["L"] / 1000 * UNIT(r["dia"]), 2)
        ok = n_ok and l_ok and o_ok and abs(kg_bbs - r["kg"]) < 0.006
        ok_all &= ok
        tot["n"] += len(bs); tot["Lbbs"] += r["qty"] * r["L"]; tot["kg_bbs"] += kg_bbs; tot["kg3d"] += kg3d
        w(f"{m:4s} T{r['dia']:<2d} {len(bs):3d}/{r['qty']:<3d} {r['L']:6d} {min(Ls):8.1f}..{max(Ls):8.1f} {'OK' if l_ok else 'FAIL':>4s} "
          f"{r['kg']:7.2f} {kg3d:7.2f} {(f'{min(covs):9.1f}' if covs else '       --')} {max(outmm):10.0f} {tubebars:12d}  {'✅' if ok else '❌'}")
    w(f"\nTOTAL bars {tot['n']} (BBS 421) | BBS length {tot['Lbbs']} mm (BBS 735300) | weight from BBS lengths {tot['kg_bbs']:.2f} kg (BBS 566.19)"
      f" | weight of the 3D centre-lines {tot['kg3d']:.2f} kg")
    w("RESULT: " + ("ALL MARKS PASS ✅" if ok_all else "SOME MARKS FAIL ❌"))
    w("\ncolumns: 'out mm/bar' = centre-line length outside the concrete (allowed only for projecting marks B1 C I L J);"
      " 'bars in tube' = bars whose surface enters a dowel tube (tube Z centre 100 assumed); 'min cover' = concrete surface to bar surface, mm (non-projecting marks)")
    open(f"{out}/step8_check.txt", "w").write("\n".join(rep) + "\n")
    json.dump(geo, open(f"{out}/bars3d.json", "w"))


if __name__ == "__main__":
    main()
