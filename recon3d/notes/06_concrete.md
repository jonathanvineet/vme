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

## Mould face
**Not yet confirmed.** In M1 Section 1 the "MF" MTEXT sits at Z ≈ 124, inside the wall thickness, so its position alone doesn't say which face it refers to. Expected: MF = face Z = 200 (the flat face opposite the corbel; you can't cast a corbel face-down on a flat mould). To verify: look at the MF arrow/leader in the M1 PDF.

## Open items
1. **Residual 0.0023 m³.** Candidates: (a) recess formers of the 14 RR spread anchors (2 × RR-SA-5.0-240, 8 × 1.4-160, 4 × 2.5-200). ~0.00016 m³ each would explain it exactly; the anchor blocks in the DWG are 2D symbols without the recess shape. (b) The left side pocket at Y 8830 (present on the right, not drawn on the left: +0.00024 if it exists). **Test:** repeat this calculation on other elements and see if the residual scales with anchor count.
2. Exact Z position and extents of the bottom pockets (assumed centred like the detail).
