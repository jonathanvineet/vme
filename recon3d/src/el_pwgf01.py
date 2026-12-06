"""PW-GF-01 element data for build3d.py: every bar from drawn positions (notes/04, 07, 08), concrete for cover (notes/06).
Frame: X 0-1310 across, Y 0-9095 up, Z 0-200 through (Z=0 corbel face, Z=200 mould face)."""
import math

from shapely.geometry import Point, Polygon

from build3d import spread

KEY = "01_PW-GF-01"  # file prefix in out/model/
TITLE = "PW-GF-01"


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


INSERTS = []  # anchors are not in the clash check for PW-GF-01
PROJECTING = {"B1", "C", "I", "L", "J"}  # allowed to leave the concrete (notes/07)




# ---------------------------------------------------------------- viewer (step 9)
_SK = (175, 598, 1198, 1798, 2398, 2998, 3598, 4198, 4798, 5398, 5998, 6598, 7198, 7798, 8398)
VIEWER = dict(
    concrete="2.27 m³ · 5675.97 kg (hand, verified)",
    solids=[dict(poly=[(40, 0), (1270, 0), (1270, 130), (1310, 140), (1310, 190), (1300, 200), (10, 200), (0, 190), (0, 140), (40, 130)], y0=0, y1=9055),
            dict(poly=[(40, 0), (1270, 0), (1270, 75), (40, 75)], y0=9055, y1=9095),  # front 75 of the top step (slope Z 70-80 simplified)
            dict(poly=[(505, -250), (805, -250), (805, 0), (505, 0)], y0=4405, y1=4655)],  # corbel
    lines=[[[0, y, 200], [1310, y, 200]] for y in (5045, 5085)],  # groove on the MF face
    boxes=[dict(c=[52.5, y + 75, 65], s=[25, 150, 80]) for y in _SK] + [dict(c=[1257.5, y + 75, 65], s=[25, 150, 80]) for y in _SK + (8820,)]
    + [dict(c=[x, 12.5, 100], s=[130, 25, 75]) for x in TUBES_X],
    discs=[],
    tubes=[dict(x=x, z=100, r=30, y0=25, y1=1060) for x in TUBES_X],
    anchors=[dict(n="N1 RR-SA-5.0-240", x=x, y=9055, z=100, dir=[0, -1, 0], L=240) for x in (270.5, 1039.5)]
    + [dict(n="N2 RR-SA-1.4-160", x=x, y=y, z=0, dir=[0, 0, 1], L=160) for x in (270, 1040) for y in (945, 3600, 5495, 8150)]
    + [dict(n="N3 RR-SA-2.5-200", x=1270, y=y, z=105, dir=[-1, 0, 0], L=200) for y in (945, 3600, 5495, 8150)],
    plates=[],
    views=dict(iso=["3D", [-9500, 10500, 15500], [655, 4800, 0]], front=["Elevation A", [655, 4800, 19000], [655, 4800, 0]],
               side=["Section 1", [20000, 4800, -100], [655, 4800, -100]], top=["Top", [655, 15000, -101], [655, 9100, -100]],
               corbel=["Corbel", [-1300, 5300, 2300], [655, 4600, 0]], bottom=["Bottom", [-1600, -900, 1900], [655, 500, -100]],
               edge=["Edge close-up", [-420, 1950, 520], [110, 1570, -100]]),
)
