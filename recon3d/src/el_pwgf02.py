"""PW-GF-02 element data for build3d.py: every bar from drawn positions (notes/10_PW-GF-02.md steps 4-5, cut circles in
out/PW-GF-02/cuts.json), concrete from step 6, inserts from step 7. Nothing is fitted to the BBS.
Frame: X 0-680 across, Y 0-8860 up, Z 0-200 through (Z=0 erection/corbel face, Z=200 mould face)."""
import math

from shapely.geometry import Point, Polygon, box

from build3d import spread

KEY = "01_PW-GF-02"  # file prefix in out/model/
TITLE = "PW-GF-02"


def crank(x_lo, x_up, y0, e1, e2, y1, z, R=80):
    """shape 26 crank: straight lower leg ends at e1, straight upper leg starts at e2 (drawn straight-line ends).
    Sharp corners c1/c2 lie one tangent length T = R tan(theta/2) beyond them; solve for theta."""
    dx = abs(x_up - x_lo)
    c1, c2 = e1, e2
    for _ in range(50):
        th = math.atan(dx / (c2 - c1))
        T = R * math.tan(th / 2)
        c1, c2 = e1 + T, e2 - T
    return [(x_lo, y0, z), (x_lo, c1, z), (x_up, c2, z), (x_up, y1, z)]


def bars():
    B = []
    add = lambda mark, d, R, corners: B.append(dict(mark=mark, dia=d, R=R, corners=corners))
    ya = spread(34, 34 + 59 * 149.02, 60)  # A / A1 levels (Elevation B circles)
    # A   T8 straight, Z 34, X 66.1 -> 650 (Elevation A)
    for y in ya:
        add("A", 8, 0, [(66.1, y, 34), (650, y, 34)])
    # A1  T8 straight, Z 166, X 30 -> 650
    for y in ya:
        add("A1", 8, 0, [(30, y, 166), (650, y, 166)])
    # B   T8 U 400/140/400, r 4d=32 -> R 36. legs Z 34 / 166. left back X 74 -> tips X 470; right back X 646 -> tips X 250.
    #     59 per side @ Y 85 + 149.83 k (one hidden mid-height, the top one behind C at 8775)
    for y in spread(85, 85 + 58 * 149.83, 59):
        add("B", 8, 36, [(470, y, 34), (74, y, 34), (74, y, 166), (470, y, 166)])
        add("B", 8, 36, [(250, y, 34), (646, y, 34), (646, y, 166), (250, y, 166)])
    # B1  T8 U 440/90/440, R 20. back X 4 in the left notch (outer face X 0), tips X 440, legs Z 34 / 120; 45 @ Y 100 + 196.82 k
    for y in spread(100, 100 + 44 * 196.82, 45):
        add("B1", 8, 20, [(440, y, 34), (4, y, 34), (4, y, 120), (440, y, 120)])
    # C   T12 straight 410 in the corbel, Z -98.6 (inside the H loops), X 24.9 -> 434.9
    for y in (8499.8, 8774.9):
        add("C", 12, 0, [(24.9, y, -98.6), (434.9, y, -98.6)])
    # C1  T12 straight 580, X 70 -> 650 (Section 1), at (Z 110.4, Y 8463.3) and (Z 126.1, Y 8773.2) (Elevation B circles)
    for z, y in ((110.4, 8463.3), (126.1, 8773.2)):
        add("C1", 12, 0, [(70, y, z), (650, y, z)])
    # C2  T12 straight 8800, Y 30 -> 8830 (Sections 1/2/3)
    for x in spread(75, 644, 8):
        add("C2", 12, 0, [(x, 30, 43.1), (x, 8830, 43.1)])
    for x in spread(36, 644, 8):
        add("C2", 12, 0, [(x, 30, 156.9), (x, 8830, 156.9)])
    # D   T12 U 600/125/600, r 24 -> R 30, in the Z-Y plane; legs Z 42 / 158 (Section 3), 7 @ X 114.1 .. 610.0
    #     bottom: back Y 36, tips Y 630; top: back Y 8824, tips Y 8230
    for x in spread(114.1, 610.0, 7):
        add("D", 12, 30, [(x, 630, 42), (x, 36, 42), (x, 36, 158), (x, 630, 158)])
        add("D", 12, 30, [(x, 8230, 42), (x, 8824, 42), (x, 8824, 158), (x, 8230, 158)])
    # E   T16 straight 8800, X 103 / 623 x Z 47.5 / 152.2, Y 30 -> 8830
    for x in (103, 623):
        for z in (47.5, 152.2):
            add("E", 16, 0, [(x, 30, z), (x, 8830, z)])
    # F   T16 U 800/560/800, r 47.5 -> R 55.5, in the X-Y plane; legs X 86 / 634; Z 64.1 and 135.0 (Section 3)
    for z in (64.1, 135.0):
        add("F", 16, 55.5, [(86, 843.8, z), (86, 51.8, z), (634, 51.8, z), (634, 843.8, z)])
        add("F", 16, 55.5, [(86, 8013.6, z), (86, 8805.6, z), (634, 8805.6, z), (634, 8013.6, z)])
    # G   T8 Shape 9, R 20, wraps the rebate; (X, Z) corners (Section 2/3 + Elevation A), 45 @ Y 120 + 195.9 k
    G = [(184, 143.8), (514, 143.8), (514, 4), (600, 4), (600, 166), (203.9, 166)]
    for y in spread(120, 120 + 44 * 195.9, 45):
        add("G", 8, 20, [(x, y, z) for x, z in G])
    # H   T10 Shape 9, r 30 -> R 35, plane X = 66.1 / 248.1 / 430 (Section 1); (Z, Y) corners (Elevation B)
    Hc = [(125.2, 8121.8), (125.2, 8485), (-119.9, 8485), (-119.9, 8790), (145.1, 8790), (145.1, 8070)]
    for x in (66.1, 248.1, 430):
        add("H", 10, 35, [(x, y, z) for z, y in Hc])
    # I   T20 shape 26, R 80, Z 100. lower X 210 from Y 30 (straight to 1168.2), upper X 150 from 1678.6 to Y 9025 (Elevation A)
    add("I", 20, 80, crank(210, 150, 30, 1168.2, 1678.6, 9025, 100))
    # I1  T20 shape 26, R 80, Z 100. lower X 485.6 from Y 30 (straight to 1175.4), upper X 580 from 1975.2 to Y 9805
    add("I1", 20, 80, crank(485.6, 580, 30, 1175.4, 1975.2, 9805, 100))
    return B


# ---------------------------------------------------------------- concrete (step 6)
PLAN = Polygon([(40, 0), (480, 0), (480, 40), (610, 40), (620, 0), (680, 0), (680, 190), (670, 200),
                (10, 200), (0, 190), (0, 140), (40, 130)])
CORBEL = box(0, -150, 460, 0)            # X 0-460 x Z -150-0, Y 8455-8820 (M_Rectangular Corbel block)
PLAN_C = PLAN.union(CORBEL)
TOP, CY0, CY1 = 8860, 8455, 8820
RECESS = [(438.9, 2084.8), (311.1, 4084.8)]  # Ø300 x 15 deep in the MF face (Z 185-200)
SK_Y = [175, 760, 1360, 1960, 2560, 3160, 3760, 4360, 4960, 5560, 6160, 6760, 7360, 7960, 8546]
TUBES = [(150, 25), (340, 25), (530, 0)]  # (X, Y start), Z 100, r 30, to Y 1060


def mf_face(x, y):
    """Z of the MF face at (x, y): 200, 185 in a recess, 190 at the groove root (trapezoid 40 -> 20)."""
    z = 200.0
    for cx, cy in RECESS:
        if math.hypot(x - cx, y - cy) < 150:
            z = 185.0
    if 5045 < y < 5085:
        z = min(z, 200 - min(10.0, y - 5045, 5085 - y))
    return z


def cover(p):
    """distance from a centre-line point to the concrete surface (None if outside).
    Prism + corbel + MF recesses + groove. Shear-key pockets are reported separately (in_pocket)."""
    x, y, z = p
    corb = CY0 <= y <= CY1
    poly = PLAN_C if corb else PLAN
    pt = Point(x, z)
    if y < 0 or y > TOP or not poly.contains(pt):
        return None
    d = poly.exterior.distance(pt)
    if z < 0:
        d = min(d, y - CY0, CY1 - y)
    else:
        d = min(d, y, TOP - y)
        zf = mf_face(x, y)
        if z >= zf:
            return None
        if zf < 200:
            d = min(d, zf - z)
    return d


def in_tube(p, dia):
    x, y, z = p
    return any(y0 < y < 1060 and math.hypot(x - tx, z - 100) < 30 + dia / 2 for tx, y0 in TUBES)


def in_pocket(p, dia):
    """bar surface inside a shear-key pocket (25 deep; the floor is the limit): left notch face X 40 -> 65 (Z 30-90),
    rebate floor Z 40 -> 65 (X 515-575), bottom pockets Y 0 -> 25 (X 95-205 / 285-395, Z 72.5-127.5)."""
    x, y, z = p
    r = dia / 2
    for s in SK_Y:
        if s + 10 - r < y < s + 140 + r:
            if x - r < 65 and 30 - r < z < 90 + r and x > 40 - r:
                return True
            if z - r < 65 and 515 - r < x < 575 + r and z > 40 - r:
                return True
    if y < 25 and 72.5 - r < z < 127.5 + r and (95 - r < x < 205 + r or 285 - r < x < 395 + r):
        return True
    return False


PROJECTING = {"B1", "G", "I", "I1"}  # allowed to leave the concrete (step 7)

# inserts for the clash check: anchor plates as point clouds (each point a sphere of the plate's half thickness)
INSERTS = []


def _plate(name, pts, r):
    INSERTS.append(dict(mark=name, dia=2 * r, L=0, pts=[[round(v, 1) for v in q] for q in pts]))


def _rng(a, b, step=2.5):
    n = max(1, int(round((b - a) / step)))
    return [a + (b - a) * k / n for k in range(n + 1)]


# point clouds are inset by the sphere radius so the plate's edges sit at the drawn edges
for xa in (140, 540):  # N1 RR-SA-5.0-240: plate 15 (X) x 40 (Z 80-120), Y 8620 -> 8860 (embedded 240)
    _plate("N1", [(xa, y, z) for y in _rng(8627.5, 8860) for z in _rng(87.5, 112.5)], 7.5)
for ya in (920, 3495, 5325, 7900):  # N2 RR-SA-2.5-150: plate 30 (X) x 10 (Y), 150 deep from its face
    for xa, z0 in ((140, 0), (540, 40)):
        _plate("N2", [(x, ya, z) for x in _rng(xa - 10, xa + 10) for z in _rng(z0, z0 + 145)], 5)


# ---------------------------------------------------------------- viewer (step 9); z in the drawing frame (flipped in the page)
VIEWER = dict(
    concrete="1.11 m³ · 2783.54 kg (hand, verified)",
    solids=[dict(poly=list(PLAN.exterior.coords)[:-1], y0=0, y1=TOP),
            dict(poly=[(0, -150), (460, -150), (460, 0), (0, 0)], y0=CY0, y1=CY1)],  # corbel
    lines=[[[0, y, 200], [680, y, 200]] for y in (5045, 5085)],  # groove on the MF face
    boxes=[dict(c=[52.5, s + 75, 60], s=[25, 150, 80]) for s in SK_Y]            # shear keys, left notch face
    + [dict(c=[545, s + 75, 52.5], s=[80, 150, 25]) for s in SK_Y]               # shear keys, rebate floor
    + [dict(c=[x, 12.5, 100], s=[130, 25, 75]) for x in (150, 340)],             # bottom pockets
    discs=[dict(x=x, y=y, z=192.5, r=150, h=15) for x, y in RECESS],              # MF recesses Ø300 x 15
    tubes=[dict(x=x, z=100, r=30, y0=y0, y1=1060) for x, y0 in TUBES],
    anchors=[],
    plates=[dict(n="N1 RR-SA-5.0-240", c=[x, 8740, 100], s=[15, 240, 40]) for x in (140, 540)]
    + [dict(n="N2 RR-SA-2.5-150", c=[x, y, z0 + 75], s=[30, 10, 150]) for y in (920, 3495, 5325, 7900) for x, z0 in ((140, 0), (540, 40))],
    views=dict(iso=["3D", [-9300, 10200, 15300], [340, 4500, 0]], front=["Elevation A", [340, 4600, 17500], [340, 4600, 0]],
               side=["Elevation B", [17500, 4600, -100], [340, 4600, -100]], top=["Top", [340, 14000, -101], [340, 8860, -100]],
               corbel=["Corbel", [-1100, 9500, 1700], [260, 8650, 0]], rebate=["Rebate close-up", [760, 1720, 620], [545, 1450, -40]],
               bottom=["Bottom / tubes", [820, -520, 760], [340, 260, -100]]),
)
