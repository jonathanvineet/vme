# Step 8: 3D assembly and BBS tally (PW-GF-01)

**Status: ✅ ALL 15 MARKS PASS: 421/421 bars, every centre-line length in (BBS − 25, BBS], total 735 300 mm / 566.19 kg exact.**
Script: `src/build3d.py` → `out/PW-GF-01/step8_check.txt`, `out/PW-GF-01/bars3d.json` (sampled 3D centre-lines for the viewer).

## Method
* Each bar = **sharp corner points of its centre-line** (from the drawn positions, notes 04/07) + centre-line bend radius R = inner r + d/2.
* Length = Σ segments − Σ 2R·tan(θ/2) + Σ R·θ (exact fillet). Works for any bend angle (135° hooks of D, the 9.5° crank of L).
* Pass rule (step 2): BBS L − 25 < L₃D ≤ BBS L (Revit rounds every bar UP to the next 25).
* Nothing is fitted to the BBS; every number in `bars()` is a drawn coordinate, with its source in a comment.

## Result
| Mark | Qty | BBS L | 3D L | | Mark | Qty | BBS L | 3D L |
|---|---|---|---|---|---|---|---|---|
| A | 62 | 1175 | 1174.0 | | F | 27 | 1300 | 1278.2 |
| A1 | 61 | 1250 | 1250.0 | | G | 4 | 9000 | 8995.0 |
| B | 122 | 900 | 893.1 | | H | 4 | 2675 | 2673.1–2674.3 |
| B1 | 92 | 950 | 932.8 | | I | 3 | 1700 | 1680.0 |
| C | 7 | 875 | 865.4 | | J | 2 | 1575 | 1551.3 |
| D | 3 | 1425 | 1419.7 | | K | 3 | 2450 | 2443.3 |
| E | 15 | 9000 | 8995.0 | | L | 2 | 9750 | 9741.9 |
| E1 | 14 | 9050 | 9035.0 | | | | | |

* Weight with BBS lengths = **566.19 kg** = BBS. The weight of the real 3D centre-lines = **564.00 kg**. The 2.19 kg difference is the 25 mm round-up, as expected.

## Bent shapes decoded from the drawing (were open after step 4)
* **J, Shape 8** (S1 arcs, R 80): Z 95 vertical Y 3490 → bend → horizontal Y 4480 to Z −125 → bend → vertical to Y 4890. Outside: C 1000 / B 240 / A 420, **exact**.
* **K, Shape 9 hairpin** in the Z-Y plane (S1): down at Z 122.3 from Y 5514 → Y 4620 into the corbel → down at Z −205 → back at Y 4440 → up at Z 149.3 to Y 5265. Outside 904 / 347 / 200 / 374 / 835 vs 900 / 345 / 200 / 370 / 835.
* **D, M_T1 tie** (S3 plan, R 35): rectangle X 535–775 × Z −220…165 (outside 250 × 395 = B/C/D/E), both 135° hooks at the corbel-tip corner (570, −185), 60 mm diagonal tails.
* **L, shape 26 crank** (elevation): legs along segments 1125 / 365 / 8260; corners at Y 1154.6 / 1514.6, tangent 6.6 from the drawn straight ends.

## Concrete checks
* **Projections** (centre-line outside concrete): C 416 (420 drawn) · J 230 (235) · I and L 710 above the stepped top at Z = 100 (= 680 above 9095) · B1 128 of loop outside each side face. No other bar leaves the concrete ✅.
* **Min cover** (surface to surface): B 30, F 28, D 25, K 25, A1 26, E1 24, A 22, G 22. **E 19.1** = the corner E bars against the 40 mm notch slope (Z 130–140). This comes from the drawn geometry, not from me.

## ⚠️ Findings for the company (clashes in their model)
Dowel tubes N4 (Ø60, Y 25 → 1060, Z centre 100 **assumed** = the Z of the dowels they receive):
* **F bottom set**, evenly spread @83.1 as drawn: the bars at **X 363.4 and 945.0** pass through tubes X 355 / 955 with their U-back at Y 36 (≈ 25 mm deep). They would block the tube.
* **B1**, lowest 5 loops per side (Y 100–909): the Z 120 leg crosses the outer tubes X 150 / 1160 by 14 mm.
* H bottom: 2–3 mm graze at tube X 655 (noise level).
These need a site adjustment (shift bars), or the tubes aren't at Z 100. Ask the company / check M2 detail.

## Not done yet
* Bar-to-bar clash check (e.g. A at Z 34 r 4 vs E1 at Z 43.1 r 6 → 0.9 mm overlap from Revit rounding; need a tolerance).
* C bend radius assumed 2d (4d also passes the length check: 856.5).
