# Step 9: 3D viewer (PW-GF-01)

**Status: ✅ built and visually checked against the R PDF.** `python3 src/viewer.py out/PW-GF-01/bbs.json out/PW-GF-01 "MF PW-GF-01"` → `out/PW-GF-01/viewer.html` (0.11 MB, self-contained data; three.js 0.160 from unpkg, so it needs internet the first time).

## What it shows
* All 421 bars as tubes at true diameter, coloured by mark (data `bars3d.json` from step 8, straight runs simplified to end points).
* Concrete (translucent, slider): plan profile with the 40 notch / slopes / chamfers, top step, corbel, groove lines. Built from the same numbers as the step 6 volume.
* Inserts: 5 dowel tubes (blue, Z 100 assumed), 31 side and 5 bottom shear-key pockets, 14 anchors (gold rods, length = type embedment).
* "Clashes" button: red markers at the F and B1 crossings of the dowel tubes (step 8).
* Table: per mark qty / BBS L / 3D L (green = within the 25 mm band) / kg. Click = toggle, double-click = solo, shift-click = BBS row.
* Click a bar → shape, Ø, BBS length, 3D centre-line, pass/fail, start/end in the DRAWING frame.
* Views: 3D · Elevation A · Section 1 · Top (= Section 4) · Corbel · Bottom. URL `?view=front&clash` opens directly.

## ⚠️ Handedness (important for every later element)
The drawing frame (X right, Y up, Z away from the elevation viewer) is **left-handed**. Fed straight into three.js (right-handed), the model is a **mirror image**: Elevation A showed X increasing to the left. Fix: flip Z once at load (`F = z => -z`) and flip it back for displayed coordinates. Verified: front camera from the corbel side → X right as in Elevation A; side camera → corbel on the left with C projecting left at the top, as in R Section 1.

## Visual check vs R PDF (`out/PW-GF-01/compare.png`)
* Elevation: 5 projecting T20 at the top (I ×3, L ×2) at the same X; L cranks near the bottom; corbel bars at mid-height ✓
* Section 1: corbel left, J dowels above it, C projecting left at the top, H/F caps at the ends ✓
* Bottom view: tubes over the bottom pockets, the B1 loops and F caps crossing them (the clash) ✓

## Screenshots (headless)
`"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --window-size=1500,1000 --virtual-time-budget=15000 --screenshot=out.png "file://…/viewer.html?view=iso"`

## User review 2026-12-05: "U-bars going into the purple bar"
* Drawing check (R Section 2, DXF + PDF crop `pdf_s2_left.png`): **G (T16) is detailed seated inside the bend of B**. B's inner bend radius is 32, centred (X 110, Z 70); G is at (103, 48.3) r 8 → **1.2 mm gap** in the drawing itself. That's the corner bar the U wraps around (standard detailing). E1's corner bar (X 75) overlaps the outside of the same bend by 1.9 mm in the drawing.
* The "going into" look was my rendering: 10 mm chords on bends cut the inside of the arc, and 8-sided tubes. **Fixed:** arcs now ≤ 3 mm chords (build3d.py), 16-sided tubes (viewer.py). B×G max overlap went 0.8 → 0.3 mm (contact). Lengths unchanged (3D weight 564.29 kg).
* New "Edge close-up" view (`?view=edge`): B wrapping both G bars, B1 loops projecting into the notch.

## Dark mode (user request, 2026-12-05)
The template in `src/viewer.py` is now dark: background #121315, dark panels, light text, lighter concrete edges, L recoloured from near-black to light grey (#c9c9c9) so it shows. It applies to every viewer `viewer.py` generates. PW-GF-01's viewer was regenerated; `view_iso.png` / `view_front.png` / `view_edge.png` were re-shot.

## Generic viewer (2026-12-05, with PW-GF-02)
`python3 src/viewer.py <element> <bbs.json> <out_dir>`; element data in `el_<element>.py` → `VIEWER`. PW-GF-01's tube-clash markers now come from its `in_tube` test (15 bars: B1 ×10, F ×3, H ×2) instead of the hand-typed list; same-mark clash pairs are skipped.
