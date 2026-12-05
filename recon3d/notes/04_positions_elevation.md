# Step 4: bar positions from the R elevation (in progress)

Script: `src/elev_bars.py` → `out/PW-GF-01/elev_bars.json`.

## Method
1. S-RBAR LINEs inside the elevation viewport box (13 049 fragments: Revit's hidden-line removal cuts a bar wherever another passes in front).
2. Merge collinear fragments, bridging gaps ≤ 25 mm (the widest crossing bar) → 1 508 lines.
3. Pair parallel lines whose separation equals a bar diameter (8/10/12/16/20/25 ± 0.3) and that overlap ≥ 60 % → bar centre-line + dia + extent → 551 segments.
4. Coordinates relative to the concrete's bottom-left corner in this view: X0 = −20244.57, Y0 = −1395.0. Concrete = **1310 × 9095**, matching M1.

## Vertical bars: ✅ all identified, counts match BBS
| Elevation geometry (x = across width, y = up) | Mark | Seen | BBS |
|---|---|---|---|
| T12 y 38→9057, x 75 → 1234, pitch 89.2 | E1 (leg 9035) | 14 | 14 |
| T12 y 30→9025, x 36 → 1274, pitch 88.4 | E (leg 8990) | 15 | 15 |
| T12 y 37→622, x 114 → 1194, pitch 83.1 | F bottom set (U, 600 legs) | 14 | 14 |
| T12 y 8427→9021, x 114 → 1189, pitch 89.6 | F top set | 13 | 13 (Σ 27) |
| T16 full height, x 103 / 1211 | G perimeter | 2 | 4 (2 per face → depth from sections) |
| T20 y 8095→9775, x 355 / 655 / 955 | I (1680), projects 680 above the top | 3 | 3 |
| T20 lower x 210 / 1100 (y 38→1148), crank, upper x 150 / 1160 (y 1521→9775) | L cranked (1125 / 365 / 8260) | 2 | 2 |
| T20 y 4440→5514, x 562 / 654 / 745 (inside the corbel, 505–805) | K | 3 | 3 |
| T20 y 3490→4890, x 595 | J dowel | 1 visible | 2 (overlap → depth) |

## Findings
* **Tag spacing is a maximum.** "@90" bars are evenly distributed: E pitch 88.4, E1 89.2.
* **E and E1 are staggered** by about half a pitch (two faces).
* Some long bars show as 2 pieces where they pass behind the corbel or anchors (e.g. x = 655: 4402 + 2581). These are re-joined by matching x.
* A few stray segments (e.g. T12 x 699.3, y 630→9057) are duplicate outline pairings, still to be explained.

## Still to do in step 4
* Horizontal bars: A, A1 (T8 @150), B (U @150), B1 (U @200), C, H (perimeter U), D (tie). In elevation these overlap front/back and need the sections for depth.
* Measured outline length vs leg: G 8987 vs 8995, E1 9019 vs 9035. Is this the end-cap convention? Explain before using lengths for the tally.
