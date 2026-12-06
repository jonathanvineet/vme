# Step 11: all elements, one combined model (user: "do it for all … not each folder and each viewer")

## Layout (one folder, one viewer)
* `out/model/` holds all model data:
  * `<KEY>.concrete.json` for every element (failure records too);
  * `<KEY>.bars3d.json` / `.inserts3d.json` / `.clashes.json` / `.step8_check.txt` for rebar elements;
  * `concrete_summary.txt`.
* `out/viewer.html` is ONE dark-mode viewer covering all 38 elements:
  * picker grouped by project; status per element in the picker;
  * URL `?el=01_PW-GF-02&view=iso[&clash]`.
* The per-element `viewer.html` files and the duplicate rebar data in `out/PW-GF-01/` and `out/PW-GF-02/` were removed. Those folders keep only step evidence (PNGs, step 1/3/6 checks).
  * Older notes (08, 09, 10) still name the old paths.
* Commands:
  * `python3 src/concrete_auto.py <KEY>…`
  * `cd src && python3 build3d.py PW-GF-02 ../out/bbs/01_PW-GF-02.json ../out/model && python3 clash.py ../out/model 01_PW-GF-02`
  * `python3 src/viewer.py`
* The rebuild of PW-GF-01/02 into `out/model` gave bars3d identical to step 8, the same tally (421/421, 375/375 ✅), and the same clash markers (80 / 71).

## Inventory (38 element keys from 111 DWGs)
* **Rebar built and BBS-tallied:** MF PW-GF-01, 02, 07 (`12_PW-GF-07.md`).
* **R sheet + parsed BBS, rebar not built:** MF 05, 06, 08, 09, 11, 18, 25, 26, 27, 30, PC-GF-01.
* **Mould sheets only (concrete is all there is):** MF 03, 04, 10, 12–17, 19–24, 28, 29, 31; Apollo PW-GF-29.
* **BBS not parsed (other format):** Apollo PW-GF-02, 09, 45, SS-GF-01; PW-01.

## Concrete, automatic (`src/concrete_auto.py`)
Method:
* Three-view hull: elevation ∩ plan ∩ side profile.
* The side profile is taken per plan column, matched by depth and registered by model Y.
* Corbels are added (INSERT blocks or S-BEAM linework), with the side view's Z shifted to the matched column.
* Dowel tubes are subtracted: deduplicated, with Z at the plan mid-thickness.
* Views are dropped when they never close or are isometric (> 30 % oblique line length).
* Pockets, recesses and grooves are NOT modelled. Expected residual is +0.4 … +1.2 % (PW-GF-02: hand pockets/recesses = 1.01 %).

Results:
* **Within −1 … +1.6 % (✅): 26 elements**
  * 03, 04 (+1.61), 06, 07, 09–17, 19–24, 26–31.
  * PW-GF-01 is −0.35 % auto against −0.0 % by hand; PW-GF-02 is +1.0 % auto against +0.11 % by hand.
* **Open:**
  * **PW-GF-18 −12.6 %.** The M1 side section shows the 400 wall column only 50 thick above Y 4435 ("UPSTAND 350|50"). Even a full 300×400 column + 1180×250×200 ledge gives ≈1.89 m³ vs 2.00 m³. Not understood yet.
  * PW-GF-08 −3.1 %, PW-GF-25 +3.4 %, PW-GF-05 +2.3 %.
  * **Apollo PW-GF-02 +27 %:** window openings are filled in; needs opening detection.
  * **No closed plan section:** Apollo 09, 29, 45, SS-GF-01 (slab), PW-01 and PC-GF-01 (column) need their own view logic.

## Not started
* Rebar for the 12 elements with R + BBS. The new shapes (T1/T10/17A/S30/S31) need a BBS-first automatic locator with the per-mark tally gate. Each element so far needed hand reading of its sections.
