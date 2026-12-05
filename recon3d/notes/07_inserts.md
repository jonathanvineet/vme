# Step 7: inserts and N-bars (PW-GF-01)

**Status: ✅ every schedule row on M2 located and counted; every N-bar maps onto a BBS mark with equal count.**
Frame as in `04_positions_elevation.md`: X 0–1310 across, Y 0–9095 up, Z 0–200 (Z = 0 corbel face, Z = 200 = MF).
Sources: anchor INSERT blocks (`RR spread anchor face based - RR-SA-…`) in M1 elevation / Section 1, M2 Sections 2 and 4; R Section 4 for C.

## Insert schedule (M2)
| Ref | Item | Sched | Found | Position (X / Y / Z) | Role |
|---|---|---|---|---|---|
| N1 | RR-SA-5.0-240 | 2 | 2 ✅ | X 270.5 / 1039.5, on the lowered top (Y 9055), Z ≈ 100; head up to Y 9117 | main lifting (top) |
| N2 | RR-SA-1.4-160 | 8 | 8 ✅ | X 270 / 1040 × Y 945 / 3600 / 5495 / 8150, in face Z = 0 | lift from the mould, face up (MF = Z 200 down) |
| N3 | RR-SA-2.5-200 | 4 | 4 ✅ | right side face X = 1270 (notch), Z ≈ 105, Y 945 / 3600 / 5495 / 8150 | turning / erection |
| N4 | Ø60 dowel tube | 5 | 5 ✅ | X 150 / 355 / 655 / 955 / 1160, Y 25 → 1060, from the bottom shear-key pockets | receive N15 dowels of the element below |

* Anchor levels Y 945 / 3600 / 5495 / 8150 are symmetric about mid-height 4547.5 (gaps 2655 / 1895 / 2655). X 270 / 1040 is symmetric about 655 (gap 770).
* N1 sits in the 40 mm top step (Z 80–200). The gaps in M2 Section 4's Z = 80 edge line at X 262.5–277.5 and 1032.5–1047.5 are these anchors.

## N-bars ↔ BBS
| Ref | Schedule | BBS mark | BBS qty | Position | Check |
|---|---|---|---|---|---|
| N11 U-bar 8 mm | 92 | **B1** T8 U 440/90/440 | 92 | 46 per side, Y 120 → 8995 @197.2 (left) and 100 → 8995 @197.7 (right); legs at Z ≈ 34 and ≈ 120; loop end at X = 4 / 1306 → **36 mm out of the notch faces** into the joint | ✅ 46 + 46. Elevation draws 44 + 45; the hidden ones are at left Y 6628, 7220 and right Y 495 (gaps in the even spacing) |
| N12 projecting 8 mm | 7 | **C** T8 L 580/300 | 7 | X 100 / 285 / 470 / 655 / 840 / 1025 / 1210 (**@185**, tag "@200" = max); 300 leg down at Z 158 (Y 8721 → 9021); 580 leg along Z 158 → −420 → **projects 420 out of face Z = 0** at the top | ✅ 7 |
| N15 dowel 20 mm | 5 | **I** (3) + **L** (2) | 3 + 2 | I at X 355 / 655 / 955, L upper legs at X 150 / 1160; all Z 100, up to Y 9775 → **680 above the top** | ✅ 5; the X positions equal the N4 tube X: the next element's tubes receive them |
| N17 dowel 20 mm | 2 | **J** Shape 8 | 2 | X 595 / 715, Z −125 above the corbel, up to Y 4890 → **235 above the corbel top** (4655) | ✅ 2 |

**All 8 schedule rows ✅.** Bars that leave the concrete (for clash and assembly checks in step 8): B1 (sides, 36), C (face Z = 0, 420), I + L (top, 680), J (corbel top, 235).

## Open
* Anchor embedment (anchor length 240 / 160 / 200 into the concrete) is known from the type name only. Model them as cylinders of that length for clash checks in step 8.
