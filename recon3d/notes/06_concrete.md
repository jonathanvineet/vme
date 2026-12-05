# Step 6: concrete shape and volume (PW-GF-01)

**Status: ✅ 99.90 % tally. Computed 2.272696 m³ vs target 2.270388 m³. Residual 0.0023 m³ (5.8 kg, 0.10 %), most likely the lifting-anchor recess formers. Not fudged; open item below.**
Sources: M1 elevation (A-WALL + A-WALL-HDLN hidden lines), M1 Section 1, M2 Sections 2/3/4, M2 details.

**Target:** Weight Schedule 5675.97 kg ÷ 2500 kg/m³ = **2.270388 m³** (the sheet shows 2.27 m³; 5675.97 / 2.27 = 2500.4, so density 2500 is confirmed).

## Shape (frame X across 0–1310, Y up 0–9095, Z through 0–200, Z = 0 = corbel face)
**Plan profile (constant up the height), from M2 Section 2/3:**
```
(40,0)→(1270,0)→(1270,130)→(1310,140)→(1310,190)→(1300,200)→(10,200)→(0,190)→(0,140)→(40,130)
```
* Z 0 → 130: 1230 wide (X 40 → 1270). That's the **side NOTCH 40 | 1230 | 40**.
* Z 130 → 140: slope 40 over 10. Z 140 → 200: full 1310 width, with **10 × 10 chamfers** on the Z = 200 corners.
* Area **251 100 mm²**.

**Features**
| Feature | Geometry | Count | Volume m³ |
|---|---|---|---|
| Prism | 251 100 mm² × 9095 | 1 | +2.283755 |
| Top step (TOP NOTCH) | Z 80 → 200 lowered 40 (top at 9055), slope Z 70 → 80, full width | 1 | −0.006354 |
| Groove (GROOVE) | on face Z = 200 at Y 5045 → 5085, 10 deep, 40 → 20 wide, full width 1310 | 1 | −0.000393 |
| Corbel | X 505 → 805 × Z −250 → 0 × Y 4405 → 4655 | 1 | +0.018750 |
| Side shear-key pockets | in the 40-notch faces X = 40 / 1270, 25 deep, 150 × 80 at face → 130 × 57 at base, Y 175 + every 600 (185, 608, 1208 … 8408, 8830) | 15 L + 16 R = 31 | −0.007450 |
| Bottom shear-key pockets | in the bottom face, X centres 150 / 355 / 655 / 955 / 1160, 130 × 75 → 110 × 55, 25 deep | 5 | −0.000978 |
| Dowel tubes N4 | Ø60, from Y 25 (pocket roof) to Y 1060, at the same 5 X centres | 5 | −0.014632 |
| **Total** | | | **2.272696** |
| Target | | | 2.270388 |
| **Residual** | | | **+0.002308 (5.8 kg)** |

* **Dowel tubes are subtracted as voids** in Revit's volume. Without them the residual would be 0.017 m³, so this is strongly supported.
* M2 TYPICAL SHEAR KEY DETAIL = 10 | 110 | 10 × 10 | 55 | 10, 25 deep → bottom pockets ✅. The side pockets measured in M1/M2 are 150 × 80 → 130 × 57.
* Insert positions to carry into step 7: dowel-tube X = 150, 355, 655, 955, 1160. These are the same X as I (355/655/955) and L (150/1160), so the projecting bars of the element below fit into these tubes.

## Mould face ✅
M1 PDF Section 1 (`out/PW-GF-01/mf_846.png`): corbel + J crank on the left, erection-mark ▷ on the corbel side, **MF symbol on the opposite face → MF = Z = 200** (cast with the corbel face up; the corbel is formed on top).

## Other angles checked on the residual (2026-12-05)
* **The Weight Schedule is a single total** ("SECTION | 2.27 m³ | 5675.97 kg"), with no per-component breakdown.
* **Corbel excluded?** (it's on S-BEAM, a separate Revit category) → residual −0.0164 m³; also tubes not voided → −0.0018 m³. Rejected: it needs a +0.0018 addition that nothing explains, and the corbel is cast as one piece (R sheet ties D and dowels J through it).
* **Anchor blocks** draw only the exposed steel (heads 15–45 mm), with no recess shape → no measurable evidence.
* **Twin walls** (same Revit type, weights differ by a few kg): PW-GF-10/12/14 (10181.31 / 10178.69 / 10183.99), 15/16/17, 28–30 vs 31. Diffing their M-sheet linework shows they differ by **15 mm-deep rectangular recesses in the MF face (Z 185 → 200)** at different positions. These recesses are **not drawn in the elevation** (10 vs 14 elevations are identical); they appear only where a section cuts them.
  → PW-GF-01 could carry such a recess that no section cuts. 0.0023 m³ / 15 mm = 0.154 m² (≈ 300 × 513). **This is now the leading explanation, ahead of anchor recesses.** It can't be proven from PW-GF-01's sheets.
  → Lesson for step 10: for every element, look for 15 mm MF-face recesses in the sections and expect volume gaps when none are cut.
* Prismoidal vs √-frustum formula for the pockets: < 0.00002 m³ total, negligible.

## Open items
1. Residual 0.0023 m³ (5.8 kg, 0.10 %): an uncut MF-face recess (most likely) or anchor recess formers. Recheck once the 3D model exists by testing other elements whose recesses are fully cut.
2. Exact Z position and extents of the bottom pockets (assumed centred like the detail).
