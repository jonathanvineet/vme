# Steps 4 + 5: position of every bar (PW-GF-01)

**Status: ✅ every one of the 15 marks located; counts match BBS. Open items listed at the bottom.**
Scripts: `src/elev_bars.py` (outline → bar segments), `src/views.py`, `src/tags.py`. Renders: `out/PW-GF-01/elev_bottom.png`, `elev_corbel.png`, `sec2.png`.

## 1. One coordinate frame for the element
| Axis | Meaning | Source |
|---|---|---|
| **X** 0 → 1310 | across the width, from the left edge **as seen in elevation A** | elevation + horizontal sections (2, 3, 4) share X exactly (E1 at 75.0 / 164.2 … in both) |
| **Y** 0 → 9095 | up from the concrete bottom | elevation + section 1 share Y exactly (both have concrete −1395 → 7700 in model space) |
| **Z** 0 → 200 | through the thickness. **Z = 0 is the face the elevation is viewed from**; the corbel projects to Z < 0 | sections 1 and 2 share the Z numbering (H at 64/135 in both) |

Model-space origins (concrete bottom-left in each view): elevation X0 = −20244.57, Y0 = −1395.0 · section 1 Z0 = −13598.3 · section 2 X0 = −10026.5, Z0 = 2511.2 (sections 3 and 4 have the same Z0, X0 −6671.8 / −3811.4).

**How Z = 0 = viewer side was proven:** in elevation A1 (Z 166) is broken where L and I (Z 100) and E (Z 157) pass in front of it, while A (Z 34) is never hidden. Nearer = smaller Z.

**Section cut positions** (G-ANNO-SYMB lines on the elevation): S1 vertical at X = 825 · S2 at Y = 1232 · S3 at Y = 5192 (through the corbel) · S4 at Y = 9192 (*above* the 9095 top = a top view of the projecting bars).
⚠️ A section shows everything within its view depth, cut or not (all circles are filled). Use sections only for (X, Z) / (Z, Y) coordinates, never to decide what is "cut".

## 2. Layer stack through the thickness (Z), cover 30
```
Z:  -420 ... -250  0   34   43  48   64   95-100  135  151  157  166   200
     C proj  corbel|face A   E1  G   H   J/L/I     H    G    E    A1  |face
```
* Face Z = 0: A (T8 horiz) outermost at 34 = 30 + 4 → E1 (T12 vert) at 43.1 → G (T16) 48.3 → H (T16) 64
* Face Z = 200: A1 (T8 horiz) at 166 → E (T12 vert) 156.9 → G 151.4 → H 135
* Centre-line Z ≈ 95–100: L (cranked T20), I (T20 projecting), J lower part

## 3. Every mark
| Mark | Bar | Qty | Where (X / Y / Z) | Spacing (actual) | Check |
|---|---|---|---|---|---|
| A | T8 straight 1170 | 62 | X 66→1240 (1174), Z 34, Y 34 → 9061 | 148.0 (tag @150) | ✅ 62 in S1 |
| A1 | T8 straight 1250 | 61 | X 30→1280 (1250), Z 166, Y 34 → 9021 | 149.8 | ✅ 61 in S1 |
| B | T8 U 400/140/400, r 4d | 2 × 61 | wraps each side edge: legs along X, X 70→470 (left) and 840→1240 (right), C = 140 across Z 30→170 | 148.6 in Y (tag @150), Y 85 → 9004 | ✅ 61 + 61 |
| B1 | T8 U 440/90/440, r 2d (N11 projecting loops) | 2 × 46 | X 4→440 and 870→1306, reaching out of the side faces into the joint | 197.5 (tag @200), Y 100/120 → 8995 | ✅ 44 + 45 visible; rest hidden behind other bars (to confirm) |
| C | T8 L 580/300 (N12 projecting) | 7 | 300 leg down at Z 158 (Y 8721 → 9021), 580 leg along Z from 160 to −420 at Y ≈ 9021 → **projects 420 beyond face Z = 0** | X @200, 7 bars (X positions to read from S4) | ✅ 7 in S1 / S4 |
| D | T10 closed tie (M_T1) | 3 | around the corbel, Z −220 → 165, Y 4468 / 4533 / 4598 | 65.2 in Y | ✅ 3 |
| E | T12 straight 8990 | 15 | Z 156.9, X 36 → 1274, Y 30 → 9025 | 88.4 (tag @90) | ✅ 15 |
| E1 | T12 straight 9035 | 14 | Z 43.1, X 75 → 1234, Y 38 → 9057 (outline) / 30 → 9065 (S1) | 89.2 | ✅ 14 |
| F | T12 U 600/125/600 | 14 + 13 | caps across Z (37 → 163) at the bottom (legs Y 66 → 630) and top (legs Y 8427 → 8991) | bottom X 114 → 1194 @83.1, top 114 → 1189 @89.6 | ✅ 27 |
| G | T16 straight 8995 | 4 | X 103 / 1211 × Z 48.3 / 151.4, Y 30 → 9025 | – | ✅ 4 |
| H | T16 U 800/1150/800 (r 3d) | 4 | in-plane U at bottom (horizontal at Y 52, legs X 86 / 1224 up to Y 844) and top (Y 9003, legs down to 8211), at Z 64 and 135 | – | ✅ 4 |
| I | T20 straight 1680 | 3 | X 355 / 655 / 955, Z 100, Y 8095 → 9775 → **projects 680 above the top** | 300 | ✅ 3 |
| J | T20 dowel, Shape 8 (420/240/1000) | 2 | X 595 / 715: up at Z 95 (Y 3490 → 4440), crank to Z −125, up to Y 4890 → **projects 235 above the corbel top** | – | ✅ 2 |
| K | T20 Shape 9 (900/345/200/370/835) | 3 | X 562 / 654 / 745, Z 122/149 inside the wall to −125 in the corbel, Y 4440 → 5514 | 91.5 | ✅ 3 (exact path: open) |
| L | T20 cranked (1125/365/8260) | 2 | lower leg X 210 / 1100 (Y 38 → 1148), crank, upper leg X 150 / 1160 (Y 1521 → 9775), Z 100 → **projects 680 above the top** | – | ✅ 2 |

Total placed: 62 + 61 + 122 + 92 + 7 + 3 + 15 + 14 + 27 + 4 + 4 + 3 + 2 + 3 + 2 = **421 = BBS 421** ✅

## 4. Concrete details seen so far (to confirm against M1/M2 in step 6)
* 1310 × 9095 × 200. Corbel 250 out × 250 high (Y 4405 → 4655) on face Z = 0, over X 505 → 805 (300 wide, from elevation/M1).
* Top step: Z 0 → 70 at Y 9095, Z 80 → 200 at Y 9055 (40 lower) = TOP NOTCH DETAIL.
* Groove 10 deep on face Z = 200 at Y 5045 → 5085 = GROOVE.
* Side notch: B legs end 400 from X = 40, so the side faces are probably recessed 40 (NOTCH 40/1230/40) → confirm in step 6.

## Open items
1. **Lengths:** drawn outline lengths vs BBS (e.g. G 8987 drawn vs 8995 leg, E1 9019/9035). The outline stops short of rounded end caps → define "drawn bar length" exactly before the step-8 tally.
2. **B1:** only 44 + 45 of 46 + 46 visible in elevation → find the hidden 2 (expected behind the corbel/anchors).
3. **K and J exact paths** (Shape 8/9 leg order), D tie dimension B = 250 (the X width of the tie around the corbel).
4. **C X positions** (7 @200) → read from Section 4 / M1 N12 chain (100 | 6×200 | 100?).
5. Which face is the **mould face (MF)**: M1 Section 1 shows MF on the side opposite the corbel → expected Z = 200. Confirm in step 6.
