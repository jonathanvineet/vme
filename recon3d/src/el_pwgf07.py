"""PW-GF-07 element data for build3d.py: every bar from drawn positions (notes/12_PW-GF-07.md step 4/5: R elevation
line pairs, cut circles in Sections 1/2/3, plan-section 2 linework), concrete from the M sheets. Nothing is fitted to the BBS.
Frame: X 0-2154.5 across, Y 0-5095 up, Z 0-200 through (Z=0 erection/corbel face, Z=200 mould face).
Origins: R Elevation A (18310.1, -1395.0); Section 1 Z = x - 25150.6; Sections 2/3 X = x - 28908.4 / 32880.4, Z = y - 12913.8."""
import math

from shapely.geometry import Point, Polygon, box

from build3d import spread
from el_pwgf02 import crank

KEY = "01_PW-GF-07"
TITLE = "PW-GF-07"

A2_X = [70.0, 253.1, 432.5, 600.6, 793.7, 985.6, 1168.7, 1351.8, 1520.6, 1718.1, 1894.9, 2084.3]   # Section 2, Z 158
A3_X = [111.2, 308.6, 507.6, 703.5, 900.9, 1098.3, 1295.7, 1493.1, 1690.5, 1888.0, 2085.4]          # Section 2, Z 42
B1_BOT_X = [120.8, 312.9, 505.0, 697.1, 886.7, 1075.1, 1283.4, 1473.0, 1663.9, 1849.7, 2041.8]     # Section 3
B1_TOP_X = [118.9, 313.5, 508.2, 702.8, 894.9, 1085.7, 1296.6, 1488.7, 1682.1, 1870.4, 2065.0]     # Section 2


def bars():
    B = []
    add = lambda mark, d, R, corners: B.append(dict(mark=mark, dia=d, R=R, corners=corners))
    # A   T8 straight, Z 34, X 70 -> 2124 (Elevation), 30 @ Y 52 .. 5061 (Section 1 circles, step 172.72)
    for y in spread(52, 5061, 30):
        add("A", 8, 0, [(70, y, 34), (2124, y, 34)])
    # A1  T8 straight, Z 166, X 30 -> 2125, 30 @ Y 52 .. 5021 (Section 1 circles, step 171.34)
    for y in spread(52, 5021, 30):
        add("A1", 8, 0, [(30, y, 166), (2125, y, 166)])
    # A2  T8 vertical, Z 158, Y 30 -> 5025 ; A3 T8 vertical, Z 42, Y 30 -> 5057 (X from Section 2 circles)
    for x in A2_X:
        add("A2", 8, 0, [(x, 30, 158), (x, 5025, 158)])
    for x in A3_X:
        add("A3", 8, 0, [(x, 30, 42), (x, 5057, 42)])
    # B   T8 U 400/90/400, R 20: loop into the left notch (X 0-40, Z 0-130); back X 4, legs Z 34 / 120, tips X 400
    #     26 @ Y 100 .. 4995 (step 195.8)
    for y in spread(100, 4995, 26):
        add("B", 8, 20, [(400, y, 34), (4, y, 34), (4, y, 120), (400, y, 120)])
    # B1  T8 U 400/120/400, R 20, in the Z-Y plane, legs Z 42 / 158: bottom back Y 34 tips 430, top back Y 5021 tips 4625
    for x in B1_BOT_X:
        add("B1", 8, 20, [(x, 430, 42), (x, 34, 42), (x, 34, 158), (x, 430, 158)])
    for x in B1_TOP_X:
        add("B1", 8, 20, [(x, 4625, 42), (x, 5021, 42), (x, 5021, 158), (x, 4625, 158)])
    # B2  T8 U 400/140/400, R 36 (straight base 70-130 in Section 2), legs Z 34 / 166
    #     left: back X 74, tips 470, 29 @ Y 100 .. 4976 ; right: back X 2120.5, tips 1724, 30 @ Y 100 .. 5016
    for y in spread(100, 4976, 29):
        add("B2", 8, 36, [(470, y, 34), (74, y, 34), (74, y, 166), (470, y, 166)])
    for y in spread(100, 5016, 30):
        add("B2", 8, 36, [(1724, y, 34), (2120.5, y, 34), (2120.5, y, 166), (1724, y, 166)])
    # C   T8 17A 645/580, R 20, projecting bar N12 (420 beyond the erection face): leg Z 156 from Y 4375 up to 5021,
    #     then out along -Z to -420 (Section 1). 10 @ X 100 .. 1834.5 (Section 2)
    for x in spread(100, 1834.5, 10):
        add("C", 8, 20, [(x, 4375, 156), (x, 5021, 156), (x, 5021, -420)])
    # D   T12 straight, X 30 -> 1894, at (Y, Z) = (4502.1, -150.6), (4658.7, -150.6), (4658.7, 140.0) (Section 1)
    for y, z in ((4502.1, -150.6), (4658.7, -150.6), (4658.7, 140.0)):
        add("D", 12, 0, [(30, y, z), (1894, y, z)])
    # D1  T12 straight, X 105 -> 2060 (Section 2), at (Y 4463.8, Z 121.7): Section 1 has TWO cut hatches at this exact
    #     point, the tag says (1). Modelled as 2 coincident bars (BBS qty 2) - finding.
    for _ in range(2):
        add("D1", 12, 0, [(105, 4463.8, 121.7), (2060, 4463.8, 121.7)])
    # E   T16 straight, X 99 / 2095.2 x Z 48.3 / 152, Y 30 -> 5025 (Sections 2/3)
    for x in (99, 2095.2):
        for z in (48.3, 152):
            add("E", 16, 0, [(x, 30, z), (x, 5025, z)])
    # F   T16 U 800/1995/800, R 55.5, X-Y plane: legs X 86.1 / 2068.8 (Section 3), back Y 50.5, tips Y 842.5; Z 64.1 / 136
    # F1  T16 U 800/2035/800: legs X 86.2 / 2107.0 (outline edges 78.2 / 2115.0), back Y 5004.5, tips Y 4212.5
    for z in (64.1, 136.0):
        add("F", 16, 55.5, [(86.1, 842.5, z), (86.1, 50.5, z), (2068.8, 50.5, z), (2068.8, 842.5, z)])
        add("F1", 16, 55.5, [(86.2, 4212.5, z), (86.2, 5004.5, z), (2107.0, 5004.5, z), (2107.0, 4212.5, z)])
    # G   T20 dowel, Z 100, Y 4095 -> 6115, X 477 / 1077 / 1677
    for x in (477, 1077, 1677):
        add("G", 20, 0, [(x, 4095, 100), (x, 6115, 100)])
    # H   T8 Shape 9 400/115/90/170/435, R 20, loop into the right rebate (Z 0-40); (X, Z) corners from Section 2.
    #     The last leg (Z 166.2) lies under A1 in the plan; its outer outline line Z 170.2 runs X 1640.6 -> 2054.5, so it ends at 1640.6.
    Hc = [(1594.5, 114), (1990.5, 114), (1990.5, 4), (2074.5, 4), (2074.5, 166.2), (1640.6, 166.2)]
    for y in spread(100, 4995, 26):
        add("H", 8, 20, [(x, y, z) for x, z in Hc])
    # I   T10 Shape 9 740/315/200/335/745, R 35, around the corbel; (Z, Y) corners from Section 1; X 100 .. 1899.5 @ 200
    Ic = [(137.4, 3746), (137.4, 4485), (-170, 4485), (-170, 4675), (156.4, 4675), (156.4, 3934)]
    for x in spread(100, 1899.5, 10):
        add("I", 10, 35, [(x, y, z) for z, y in Ic])
    # J   T20 shape 26, R 80, Z 100: lower straight Y 30 -> 1171.7, upper from 1474.6 to Y 6115 (Elevation)
    add("J", 20, 80, crank(197.1, 150.0, 30, 1171.7, 1474.6, 6115, 100))
    add("J", 20, 80, crank(1956.8, 2004.1, 30, 1171.7, 1474.6, 6115, 100))
    return B


# ---------------------------------------------------------------- concrete (M1/M2, concrete_auto: 2.217 vs 2.196 m³)
PLAN = Polygon([(0, 140), (0, 190), (10, 200), (2144.5, 200), (2154.5, 190), (2154.5, 10), (2144.5, 0), (2094.5, 0),
                (2084.5, 40), (1954.5, 40), (1954.5, 0), (40, 0), (40, 130)])
CORBEL = box(0, -200, 1935, 0)   # LEDGE 1935 x 200, Y 4455-4705 (M1 "LEDGE 1935|220", "200|200", 250 / 390 from the top)
PLAN_C = PLAN.union(CORBEL)
TOP, CY0, CY1 = 5095, 4455, 4705
TUBES = [(477, 25), (1077, 25), (1677, 25)]  # (X, Y start), Z 100, r 30, to Y 1060 (M1 hidden lines)


def cover(p):
    """distance from a centre-line point to the concrete surface (None if outside). Prism + corbel.
    Not modelled: shear-key pockets, MF recesses (M1 RECESS rows) - see notes."""
    x, y, z = p
    corb = CY0 <= y <= CY1
    poly = PLAN_C if corb else PLAN
    pt = Point(x, z)
    if y < 0 or y > TOP or not poly.contains(pt):
        return None
    d = poly.exterior.distance(pt)
    return min(d, y - CY0, CY1 - y) if z < 0 else min(d, y, TOP - y)


def in_tube(p, dia):
    x, y, z = p
    return any(y0 < y < 1060 and math.hypot(x - tx, z - 100) < 30 + dia / 2 for tx, y0 in TUBES)


PROJECTING = {"B", "C", "G", "H", "J"}  # loops into the notch / rebate joints, N12 projecting bars, dowels above the top
INSERTS = []

VIEWER = dict(
    concrete="2.217 m³ auto vs 2.196 schedule (+0.97 %)",
    solids=[dict(poly=list(PLAN.exterior.coords)[:-1], y0=0, y1=TOP),
            dict(poly=[(0, -200), (1935, -200), (1935, 0), (0, 0)], y0=CY0, y1=CY1)],
    lines=[], boxes=[], discs=[], anchors=[], plates=[],
    tubes=[dict(x=x, z=100, r=30, y0=y0, y1=1060) for x, y0 in TUBES],
    views=dict(iso=["3D", [-5200, 6900, 8600], [1077, 2700, 0]], front=["Elevation A", [1077, 2800, 11500], [1077, 2800, 0]],
               side=["Section 1", [-9000, 2800, -100], [1077, 2800, -100]], top=["Top", [1077, 12000, -101], [1077, 5095, -100]],
               corbel=["Corbel", [-1300, 5900, 1900], [700, 4600, 0]], right=["Right edge / rebate", [3300, 1500, 1700], [1950, 700, -100]]),
)
