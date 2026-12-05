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
* ~~Bar-to-bar clash check~~ → done below.
* C bend radius assumed 2d (4d also passes the length check: 856.5).

## Bar-to-bar clash check (`src/clash.py`, added after the user spotted B/B1 crossing in the viewer)
Overlap = (d1+d2)/2 − centre-line distance, sampled every 3 mm. 540 bar pairs overlap > 1 mm; **70 overlap > 3 mm** (`clashes.json`, red markers in the viewer).

**Fix from this review:** B1's back is at centre-line X 4 / 1306 (S2 + S3 lines at X 0 / 8), not 8 / 1302. Now B1 = 940.8 vs BBS 950, still passes.

**B and B1 are drawn exactly as modelled:** S2 and S3 both show B with legs at Z 34 / 166, back X 74, R 36, and B1 with legs at Z 34 / **120**, back X 4, R 20. So B1's inner leg running *between* the faces (inside the B loop) is the design. They intersect only where their independent pitches (148.6 vs 197.2) bring them within one bar diameter in Y.

| Kind | Pairs | Overlap | Cause |
|---|---|---|---|
| Systematic, ≤ 2.5 mm | ~470 | 2.0–2.5 | Revit layer rounding: F legs at Z 42/158 vs T8 at Z 34/166 (needs 10, has 8); B bends wrap the corner E1 tightly. Not real. |
| A1 × B | 18 | 3.6–7.9 | both at Z 166, @149.8 vs @148.6 drift into each other around Y 6000–7000 |
| B × B1 | 9 | 4–8 | both legs at Z 34; their Y coincide at 4247, 4842, 5436, 6031, 6625, 7220 … |
| E × F, E1 × F | 15 | 3.4–10.6 | F legs (Z 158 / 42) in the same layer as the E / E1 verticals; at the top set, X drifts across E |
| C × G / E / I / F | 9 | 6.5–13.5 | C's 580 leg at Y 9017 runs through the tops of G, E, I and the top F caps (e.g. C at X 655 hits I at X 655) |
| corbel: A×K, E×K, A×J, D×J, D×E, A/A1×D | 17 | 3.2–12.3 | the corbel bars cut through the wall mesh where an A / E bar happens to sit (e.g. A at Y 4621 vs K's leg at Y 4620) |
| F × L, F × I | 2 | 4.9–12.4 | F caps vs the T20 dowels |

These are in the company's Revit model (drawn positions); I'm not moving bars to hide them. On site the fixer shifts a bar by ~10 mm. They don't change any count, length or weight.

## Code change (during PW-GF-02, 2026-12-05)
`build3d.py` is generic now: `python3 build3d.py PW-GF-01 out/PW-GF-01/bbs.json out/PW-GF-01`, with element data in `el_pwgf01.py`. Output is unchanged apart from the result lines. Those are now split into **TALLY** (count, length, weight: ✅ all pass) and **GEOMETRY FINDINGS** ⚠️ (B1, F, H: the tube clashes above). B1 and the corbel bars C / J are allowed to project, as before.
