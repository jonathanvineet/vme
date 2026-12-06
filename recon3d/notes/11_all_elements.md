# Step 11: all elements, one combined model (started 2026-12-05, user: "do it for all … not each folder and each viewer")

## Data available
* All 111 DWGs converted to `out/dxf/<project>_<element>(<sheet>).dxf`.
* BBS parsed for 15 elements → `out/bbs/<key>.json` (MF PC-GF-01, PW-GF-01, 02, 05, 06, 07, 08, 09, 11, 18, 25, 26, 27, 30). Apollo (Excel BBS PDFs) and PW-01 not parsed yet.
* Rebar can only be built where an R sheet exists. MF 03, 04, 10, 12–17, 19–24, 28, 29, 31 and Apollo 29 have mould sheets only → concrete only.

## Concrete, automatic (`src/concrete_auto.py` → `out/model/<key>.concrete.json`, summary `out/model/concrete_summary.txt`)
Three-view hull: elevation outline ∩ plan profile ∩ side profile (per plan column, matched by depth, registered by model Y) + corbel blocks / S-BEAM corbels − dowel tubes. Pockets, recesses and grooves are not modelled, so a typical residual is **+0.4 … +1.2 %** (PW-GF-02's hand-counted pockets/recesses = 1.01 %).
* Within ±1.6 %: MF 01–04, 06, 07, 09–17, 19–24, 26–31.
* Open: **PW-GF-18 −12.6 %**, PW-GF-08 −3.1 %, PW-GF-25 +3.4 %, PW-GF-05 +2.2 %; **Apollo PW-GF-02 +27 %** (window openings are filled; need opening detection); Apollo 09 / 29 (plan sections don't close); PC-GF-01 (column) and SS-GF-01 (slab) need their own view logic.

## Not started
* Rebar for the 11 new elements with R + BBS (shapes T1/T10/17A/S30/S31 are new). Needs a BBS-first automatic locator with the per-mark tally gate.
* One combined viewer (element picker, one data folder), replacing the per-element `viewer.html` files.
