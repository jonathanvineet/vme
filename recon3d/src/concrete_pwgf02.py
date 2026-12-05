"""Step 6 for PW-GF-02: concrete volume from the M1/M2 features vs the Weight Schedule.

Frame: X across 0-680, Y up 0-8860, Z through 0-200, Z = 0 = erection/corbel face, Z = 200 = MF.
Every number is a drawn coordinate (source in the comment). Nothing is fitted to the target.
usage: python3 concrete_pwgf02.py  -> prints the table, writes out/PW-GF-02/step6_check.txt
"""
import math
import os

from shapely.geometry import Polygon

H = 8860.0
TARGET_KG = 2783.54
RHO = 2500.0

# M1 Section 1 / Section 2 (A-WALL), constant up the height
PLAN = [(40, 0), (480, 0), (480, 40), (610, 40), (620, 0), (680, 0), (680, 190), (670, 200),
        (10, 200), (0, 190), (0, 140), (40, 130)]


def prismatoid(a1, b1, a2, b2, h):
    """pocket with rectangular mouth a1 x b1 and base a2 x b2, depth h"""
    am, bm = (a1 + a2) / 2, (b1 + b2) / 2
    return h / 6 * (a1 * b1 + 4 * am * bm + a2 * b2)


def groove():
    """M2 TYPICAL GROOVE DETAIL on face Z=200 at Y 5045-5085: 10 deep, 40 at the face, 20 at the root.
    Integrated across X so the 10x10 chamfer corners (X 0-10, 670-680) are handled exactly."""
    vol, dx = 0.0, 0.05
    x = dx / 2
    while x < 680:
        top = 200 - max(0.0, 10 - x, x - 670)          # concrete top at this X (chamfers)
        # groove cross-section in (Y, Z): depth d(y) = 10 in Y 5055-5075, linear to 0 at 5045 / 5085
        # removed height at y = max(0, top - (200 - d(y)))
        n, s = 200, 0.0
        for k in range(n):
            y = 5045 + (k + 0.5) * 40 / n
            d = min(10.0, (y - 5045), (5085 - y))
            s += max(0.0, top - (200 - d)) * 40 / n
        vol += s * dx
        x += dx
    return vol


def main():
    area = Polygon(PLAN).area
    rows = [("Prism (Section 1 profile x 8860)", f"{area:.0f} mm² × {H:.0f}", 1, area * H)]
    # LEDGE = corbel: M1 Elevation A "LEDGE 460 | 220", heights "365 | 40" from the top,
    # Section B "LEDGE 150 | 200"; M2 3D view shows the box on the Z0 face. Not on A-WALL in the DXF.
    rows.append(("Corbel (LEDGE)", "X 0-460 × Y 8455-8820 × Z -150-0", 1, 460 * 365 * 150))
    # Shear keys, M1 Elevation A + Section 1 (HDLN): 25 deep, 80 x 150 mouth -> 60 x 130 base
    sk = prismatoid(80, 150, 60, 130, 25)
    ys = [175, 760, 1360, 1960, 2560, 3160, 3760, 4360, 4960, 5560, 6160, 6760, 7360, 7960, 8546]
    rows.append(("Side shear keys, left notch face X 40", f"Z 20-100, Y {ys[0]} … {ys[-1]}", len(ys), -sk))
    rows.append(("Shear keys in the rebate floor Z 40", f"X 505-585, same Y", len(ys), -sk))
    # Bottom pockets, M1 Section 1 HDLN: X 85-215 / 275-405, Z 62.5-137.5, 25 deep to 110 x 55
    rows.append(("Bottom shear-key pockets", "X 85-215 / 275-405, 130×75 → 110×55, 25 deep", 2,
                 -prismatoid(130, 75, 110, 55, 25)))
    # Dowel tubes N4 Ø60, M1 Elevation A HDLN X 120/180, 310/370, 500/560; Section 1 Z 100
    a = math.pi / 4 * 60 ** 2
    rows.append(("Dowel tubes N4 Ø60 at X 150 / 340", "Y 25 → 1060 (above the pocket)", 2, -a * 1035))
    rows.append(("Dowel tube N4 Ø60 at X 530", "Y 0 → 1060 (no pocket)", 1, -a * 1060))
    rows.append(("Groove on MF face", "Y 5045-5085, 10 deep, 40 → 20", 1, -groove()))
    # Recesses, M2 RECESS DETAIL Ø300 x 15; M1 Elev A hidden arcs centre (438.9, 2084.8), (311.1, 4084.8)
    rows.append(("MF-face recesses Ø300 × 15", "(X 438.9, Y 2084.8), (X 311.1, Y 4084.8)", 2,
                 -math.pi / 4 * 300 ** 2 * 15))

    tot = sum(n * v for _, _, n, v in rows)
    target = TARGET_KG / RHO * 1e9
    out = ["Step 6 PW-GF-02 concrete (mm³ → m³)", ""]
    out.append(f"{'feature':42s} {'geometry':48s} {'n':>3s} {'m³':>10s}")
    for name, g, n, v in rows:
        out.append(f"{name:42s} {g:48s} {n:3d} {n * v / 1e9:+10.6f}")
    out.append("")
    out.append(f"{'TOTAL':95s} {tot / 1e9:10.6f}")
    out.append(f"{'TARGET 2783.54 kg / 2500':95s} {target / 1e9:10.6f}")
    r = (tot - target) / 1e9
    out.append(f"{'RESIDUAL':95s} {r:+10.6f}  ({r * RHO:+.2f} kg, {100 * r / (target / 1e9):+.3f} %)")
    txt = "\n".join(out)
    print(txt)
    d = os.path.join(os.path.dirname(__file__), "..", "out", "PW-GF-02")
    open(os.path.join(d, "step6_check.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
