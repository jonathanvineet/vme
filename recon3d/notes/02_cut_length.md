# Step 2: bar shapes and cut length

**Status: ✅ PASS for straight and 90°-bent bars (210 of 298 marks). Hooked and cranked shapes are deferred to step 4 (drawn geometry).**
Data: `out/all_marks.json` (all 298 marks from the 12 MF schedules).

## Rule 1: rounding
* Revit shows each **leg rounded to the nearest 5 mm**, and the **bar length rounded UP to the next 25 mm** (ceil25 of the true length).
* Straight bars (M_00): ceil25(leg) == bar length for **104/108**. The other 4 (1100→1125, 1050→1075, 1100→1125, 2050→2075) have a leg that's an exact multiple of 25: the true length is a fraction over the displayed leg, so it rounds up. With legs taken as ±2.5 mm, **108/108 fit**.
* **Consequence for the 3D check:** a reconstructed bar is correct if `BBS length − 25 < centre-line length ≤ BBS length` (allowing the ±2.5 display tolerance per leg).

## Rule 2: legs are OUTSIDE dimensions; length is measured along the centre-line
For 90° bends with inner bend radius r and bar dia d:
* U (M_17, legs B C D): `L = B + C + D − 4(r+d) + π(r + d/2)`
* L (M_17A, legs B C): `L = B + C − 2(r+d) + (π/2)(r + d/2)`

## Rule 3: bend radius is set per BAR TYPE, not just per diameter
Concentric arc pairs on PW-GF-01(R) (inner, outer = inner + d):

| Pair | dia | inner r |
|---|---|---|
| 16 / 24 | T8 | 16 = **2d** |
| 32 / 40 | T8 | 32 = **4d** |
| 24 / 36 | T12 | 24 = 2d |
| 30 / 40 | T10 | 30 = 3d (tie D) |
| 47.5 / 63.5 | T16 | 47.5 ≈ 3d |
| 70 / 90 | T20 | 70 = 3.5d |

Single arcs of radius 4/5/6/8/10 are d/2: bar-end caps and cut bars in section.

* T8 U-bars **140 mm across** (= 200 wall − 2 × 30 cover, the bars wrapping the full wall edge, e.g. PW-GF-01 **B**) need **r = 4d = 32** in every element. T8 U-bars 90 or 120 across (e.g. PW-GF-01 **B1** = the N11 projecting U-loops) need **r = 2d = 16**.
* With r ∈ {2d, 3d, 3.5d, 4d} as drawn: **102/102 M_17 + M_17A marks fit.** So there's no single universal formula; each bar's radius must come from its drawn geometry.

## Deferred to step 4 (need the drawn shape)
M_T1 / M_T10 (closed ties with 135° hooks, legs A and G = hook lengths), Rebar Shape 8 / 9 / 30 / 31 (cranked / Z / C shapes), shape 26 (crank). PW-GF-01 has D (M_T1), J (Shape 8), K (Shape 9), L (26).
Note: L (26): 1125 + 365 + 8260 = 9750 = bar length exactly. The crank legs here look like they're measured **along the segments**, not as outside dims.
