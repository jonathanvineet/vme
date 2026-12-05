# Step 1: BBS arithmetic (how the company's numbers are calculated)

**Status: ✅ PASS** on PW-GF-01 and on all 12 MF schedule sheets (11 S sheets + the schedules on PW-GF-30(R2) and PW-GF-27(R2)).
Scripts: `src/bbs.py` (parse) → `src/check_bbs.py` (verify). Pilot report: `out/PW-GF-01/step1_check.txt`.

## How the tables are stored in the DWG
* Paper space `Layout1`. Every cell is a separate centre-aligned `MTEXT`, so there are **no AutoCAD table objects**.
* A table = a title `Rebar schedule for PW-GF-01(A)`, then a header row (`Schedule Mark | Bar Diameter | Shape | A … G | Bar Length | Total Bar Length | Quantity | Weight`), then one row per mark, then an unlabeled total row.
* Rows are rebuilt by Y, and each cell is assigned to the header with the nearest X.
* The leg columns present vary per table (A–E, A–G, A–C). A leg of `0 mm` means "not used".
* Quirks seen: a title typo `PW-GF-08(C` (no closing bracket); a leg written as `<varies>` (PW-GF-05 K3, a set of bars of varying length); `PW-GF-27(S)` holds only the shape-key legend, and its schedule is on `PW-GF-27(R2)`. Same for PW-GF-30 (no S sheet; the schedule is on R2).

## The formulas (all verified)
| Quantity | Formula | Verified |
|---|---|---|
| Total Bar Length | `Quantity × Bar Length` | exact, every row |
| Weight | `Total Bar Length [m] × unit weight`, rounded to 0.01 kg | every row within ±0.005 kg |
| **Unit weight** | **π/4 · d² · 7860 kg/m³** (8 mm → 0.39509, 10 → 0.61733, 12 → 0.88896, 16 → 1.58035, 20 → 2.46929 kg/m) | see below |
| Table total | Σ rows (length, quantity, weight) | exact |
| Summary per dia | Σ Total Bar Length of that dia, × unit weight, rounded once | exact |
| Grand total | Σ summary rows | exact |

**Why 7860, not the textbook d²/162 or 7850:** with d²/162 (= 7859.6 kg/m³) five PW-GF-01 rows were 0.01 kg off (A1, E, E1, and the T8/T12 summary rows). With 7850, errors were up to 0.16 kg. Solving back from the rows gives an 8 mm unit weight of 0.39508–0.39513 kg/m, which is exactly π/4·0.008²·7860 = 0.395093. Revit's rebar material density is evidently 7860 kg/m³. It fit **every** schedule (worst error 0.0050 kg = 2-decimal rounding).

## PW-GF-01 numbers (the target every later step must hit)
| Group | Marks | Bars | Length | Weight |
|---|---|---|---|---|
| (A) main cage | A, A1, B, B1, C, D, E, E1, F, G, H, I | 414 | 705 300 mm | 492.11 kg |
| (B) corbel bars | J, K | 5 | 10 500 mm | 25.93 kg |
| (C) cranked projecting bars | L | 2 | 19 500 mm | 48.15 kg |
| **Total** | 15 marks | **421** | **735 300 mm** | **566.19 kg** |

Per dia: T8 352 425 mm / 139.24 kg · T10 4 275 / 2.64 · T12 296 800 / 263.84 · T16 46 700 / 73.80 · T20 35 100 / 86.67.

## Open item → Step 2: bar length vs legs
Bar length is **not** simply the sum of the legs:

| Mark | Shape | Σ legs | Bar length | diff |
|---|---|---|---|---|
| A (T8) | M_00 straight | 1170 | 1175 | +5 |
| E1 (T12) | M_00 | 9035 | 9050 | +15 |
| I (T20) | M_00 | 1680 | 1700 | +20 |
| B (T8) | M_17 U | 940 | 900 | −40 |
| H (T16) | M_17 U | 2750 | 2675 | −75 |
| K (T20) | Shape 9 | 2650 | 2450 | −200 |
| L (T20) | 26 | 9750 | 9750 | 0 |

* Straight bars come out *longer* than the leg. That points to rounding **up** to a 25 mm or 50 mm step (1170→1175, 9035→9050, 1680→1700).
* Bent bars come out *shorter*. The legs are probably **outside** dimensions, and the bends deduct length (bend allowance depends on dia and bend radius).
* Hypothesis for step 2: cut length = centre-line length (with Revit's bend radius per dia), rounded up to 25 mm. I'll test this against all 298 marks in the 12 schedules, and against the actual arc radii drawn on the R sheet.
