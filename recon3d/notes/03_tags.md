# Step 3: R-sheet tags ↔ BBS

**Status: ✅ PASS (PW-GF-01)** — `src/tags.py`, report `out/PW-GF-01/step3_check.txt`, data `out/PW-GF-01/tags.json`.

## How to read the views
`Layout1` has one VIEWPORT per view. Its model-space window = view centre ± (paper size × scale). Title text just below the viewport.

| View | Scale | Model-space box (x / y) |
|---|---|---|
| ELEVATION (REINF) A | 1:50 | −22025…−15885 / −2879…9919 |
| SECTION (REINF) 1 (vertical cut through thickness) | 1:50 | −15473…−11349 / −1788…8380 |
| SECTION (REINF) 2 (horizontal, near bottom) | 1:25 | −11021…−7744 / 2327…3031 |
| SECTION (REINF) 3 (horizontal, at corbel / mezzanine) | 1:25 | −7456…−4575 / 2014…3009 |
| SECTION (REINF) 4 (horizontal, near top) | 1:25 | −4290…−1438 / 2083…3241 |

Model space is 1:1 mm. Each view sits side by side, so each view has its **own local origin**. (Aligning the views to one 3D frame is step 4/5.)

## Tags
* Layer `S-RBAR-IDEN`. Mark letter and body are **separate MTEXTs**: body to the right of the mark (horizontal tags) or directly above it (rotated tags beside the elevation).
* Body forms: `-(14)-T12@90 mm`, `-(14) -(T12)`, `-(2)-T16 Perimeter Bar`, `-(2)-T20 DOWEL`, `-(61)-T8 U Bar@150 mm`, `-(1)-T20`.
* Spacing "combs" (no mark): `T12 @90 mm`, `T8 @150 mm`, `T8 @200 mm`, `T8 U Bar @150 mm`.

## KEY RULE: a tag's quantity is ONE SET, not the whole mark
A mark can be placed as several **sets** (one per face or end); the BBS quantity = Σ sets. The same set is tagged again in every view that shows it.

| Mark | BBS | Elevation A | S1 | S2 | S3 | S4 |
|---|---|---|---|---|---|---|
| A T8 | 62 | 62 | 62 | – | 62 | – |
| A1 T8 | 61 | 61 | 61 | – | 61 | – |
| B T8 U | 122 | 61+61 | – | 61+61 | – | – |
| B1 T8 U | 92 | 46+46 | – | – | 46+46 | 46 |
| C T8 L | 7 | 7 | 7 | – | – | 7 |
| D T10 tie | 3 | – | 3 | – | 3 | – |
| E T12 | 15 | 15 | 15 | – | 15 | – |
| E1 T12 | 14 | 14 | 14 | – | 14 | – |
| F T12 U | 27 | 14+13 | 14+13 | 14 | – | 13 |
| G T16 perimeter | 4 | 2+2 | – | 2+2 | – | – |
| H T16 perimeter U | 4 | 2+2 | 2+2 | 2 | – | 2 |
| I T20 | 3 | 1+1+1 | 1 | – | – | 1+1+1 |
| J T20 dowel (Shape 8) | 2 | – | 2 | – | 2 | – |
| K T20 (Shape 9) | 3 | – | 3 | – | 3 | – |
| L T20 cranked (26) | 2 | 1+1 | – | – | – | 1+1 |

**Check:** for each mark, at least one view's set-sum == BBS qty, and no view exceeds it → **15/15 OK**.
* Elevation A is complete for 12 marks. D, J and K (the corbel bars) are hidden inside the corbel in elevation and are complete in sections 1 and 3.
* A partial count in a section = only the sets that the cut passes through. That's **position evidence**: F's 14-set is at the bottom (section 2) and its 13-set at the top (section 4).
