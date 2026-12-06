# 3D rebar reconstruction: plan and progress log

**Goal:** rebuild each precast element in 3D (concrete, every bar, inserts) so that **every bar and every kg
tallies with the company's bar bending schedule (BBS)**.

**Rules I follow**
1. One step at a time. Each step has a notes file (`notes/NN_*.md`) and a check script. A step is done only when its check passes (or each mismatch is explained) **and the user has confirmed**.
2. The BBS is the authority for *what* bars exist (mark, dia, shape, legs, length, qty, weight).
   The drawings (R, M) only say *where* they go. Every view is a different look at the **same** bars (M1/M2/M3 and R1/R2 are one element split over sheets), so nothing is ever counted twice.
3. Never adjust a number to make a check pass. A mismatch gets investigated and written down.
4. Pilot element: **MF PW-GF-01** (`library/01_MF-FACTORY_ESP24075/PW-GF-01`). It has M1, M2, R, S and all PDFs. Generalize only after the pilot tallies end-to-end.

## Steps

| # | Step | What gets checked | Status |
|---|---|---|---|
| 1 | **BBS arithmetic**: parse S-sheet tables, re-derive every number | qty×length, weights, table totals, per-dia summary, grand total | ✅ done, all 12 MF schedules pass (`01_bbs_arithmetic.md`) |
| 2 | **Bar shapes and cut length**: how legs A–G map to bar length (bend allowance, rounding) | recomputed cut length == BBS bar length for every mark | ✅ straight + 90° bends (210/298); hooks/cranks → step 4 (`02_cut_length.md`) |
| 3 | **R-sheet tags**: parse every tag `MARK -(qty)-Tdia@spacing`, link to BBS | every BBS mark is tagged; tag qty/dia == BBS | ✅ 15/15; tag qty = one SET (`03_tags.md`) |
| 4 | **R-sheet geometry, elevation**: bars drawn on `S-RBAR`, per mark: count, length, spacing, start/end | count == qty, drawn length ≈ leg lengths, spacing == tag spacing | ✅ all 15 marks / 421 bars located (`04_positions_elevation.md`); 5 open items |
| 5 | **R-sheet geometry, sections**: depth of each layer in the thickness (cover, layer order) | cover == 30 mm (wall) / 25 mm (corbel) per the notes | ✅ layer stack + Z frame (in `04_…`); cover 30 confirmed (A at 34, A1 at 166) |
| 6 | **Concrete shape from M1/M2**: outline, corbels, notches, grooves, shear keys | volume == Weight Schedule (2.27 m³ / 5675.97 kg) | ✅ 99.90 % (2.272696 vs 2.270388 m³), residual 5.8 kg = anchor recesses? (`06_concrete.md`) |
| 7 | **Inserts and projecting bars from M2**: anchors, dowel tubes, U/projecting/dowel bars (N-refs) | counts == Insert/U-bar/Projecting/Dowel schedules; N-bars map onto BBS marks | ✅ 14 anchors + 5 tubes located; N11=B1, N12=C, N15=I+L, N17=J (`07_inserts.md`) |
| 8 | **Assemble 3D**: every bar as a 3D polyline (centreline + diameter) | Σ length and Σ weight per mark == BBS; all bars inside the concrete with the right cover | ✅ 15/15 marks, 421 bars, 735 300 mm / 566.19 kg; ⚠️ F/B1 clash with dowel tubes (`08_assembly.md`) |
| 9 | **Viewer / export** | visual check against the PDFs | ✅ `out/PW-GF-01/viewer.html`; mirror (handedness) bug found and fixed (`09_viewer.md`) |
| 10 | Roll out to the other elements (and Apollo) | same checks per element | ⏳ all elements: see `11_all_elements.md` (concrete auto ✅ for 26/38; ONE combined viewer `out/viewer.html` ✅; rebar: PW-GF-07 ✅ 254/254 bars tally, ⚠️ D1 drawn once vs BBS 2, rebate and tube clashes (`12_PW-GF-07.md`); next 05, 06, 08, 09, 11, 18, 25, 26, 27, 30, PC-GF-01). PW-GF-02: steps 1–9 ✅ (concrete +3.0 kg / 0.11 %; 375/375 bars tally; ⚠️ rebate, tube and anchor clashes) (`10_PW-GF-02.md`); 03/04 lack a real R sheet ⚠️ |

## Layout
```
recon3d/
  notes/   ← these MD files (my working notes)
  src/     ← bbs.py (parse BBS tables), check_bbs.py (step 1 checks) …
  out/     ← DXF conversions, parsed JSON, check reports
```
