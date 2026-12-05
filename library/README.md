# VME precast drawings: organized library and reading guide

Everything the company supplied, de-duplicated and sorted by **project → element → sheet**.
These are *copies*. The original folders (`DRAWINGS/`, `Ground Floor/`, the `.rar`/`.zip` archives and the loose root `.dwg` files) were left untouched.

```
library/
├── README.md                     ← this guide
├── INDEX.csv                     ← one row per file (project, element, sheet, status, rev, concrete volume/weight, original source file)
├── 01_MF-FACTORY_ESP24075/       ← 32 elements, 99 DWG + 95 PDF
├── 02_APOLLO-GIRLS-HOSTEL-RIGHT-WING_ESP25087/   ← 5 elements, 11 DWG + 10 PDF
├── 03_PW-01_ESP22077/            ← 1 element (older 2022–24 job)
├── _not_from_company/            ← files that were inside DRAWINGS/ but NOT company deliverables
└── tools/read_dwg.py             ← dumps the title block, schedules and layers of any sheet
```

---

## 1. Who and what

| | |
|---|---|
| **Contractor / precaster** | VME Precast Products (Chennai, later Sriperumbudur) |
| **Structural consultant / drafter** | ES Structural Consultant, Tirunelveli. Job numbers are theirs (`ESP…`) |
| **Authoring tool** | Autodesk **Revit**, exported to DWG (AutoCAD 2010 format, `AC1024`). Block names like `M_Rebar Tag`, `Rebar Bar - Part…`, `…-Elevation Front Copy 1` and the AIA layer names give this away |

### The three projects

| Folder | Project | Job no. | Dates | Status | Notes |
|---|---|---|---|---|---|
| `01_MF-FACTORY_ESP24075` | **MF Factory** | ESP24075 | Apr–Aug 2025 | FOR APPROVAL (rev 0–2) | Ground-floor precast walls (`PW-GF-01…31`) and one precast column `PC-GF-01`. Tall wall panels (~9 m) running from EGL −1200 to roof +8000, with a mezzanine at +4000 carried on **corbels**. Concrete M40, steel Fe500 |
| `02_APOLLO-GIRLS-HOSTEL-RIGHT-WING_ESP25087` | **Apollo Girls Hostel Building (Right Wing), Chittoor** | ESP25087 | May 2026 | **FOR PRODUCTION** | Multi-storey (B1, GF, 1F…7F). Each GF drawing is *typical* for the same wall on every floor. Concrete M40, steel **Fe550**, stripping M20, lifting/transport/erection M35. Also includes a solid slab `SS-GF-01` |
| `03_PW-01_ESP22077` | PW-01 (older job, project name blank on sheet) | ESP22077 | Aug 2022 – Mar 2024 | FOR APPROVAL rev 7 | Single wall `PW-01`, cover 40 mm, M40/Fe500 |

> ⚠️ **The MF Factory and Apollo projects reuse the same element numbers.** `PW-GF-02`, `PW-GF-09` and `PW-GF-29` exist in **both** projects and are different walls.
> The original `DRAWINGS/` folder mixed them together: the Apollo DWGs overwrote the MF ones, while the MF PDFs stayed. So `DRAWINGS/PW-GF-29(M1).dwg` (Apollo, 2026) sits next to `DRAWINGS/PW-GF-29(M1).pdf` (MF, 2025). In the original folders the Apollo PDFs are the ones with a space before `.pdf`, e.g. `PW-GF-02(M1) .pdf`. This library separates them.

---

## 2. Naming code

`PW-GF-01(M1)`, read left to right:

| Part | Meaning |
|---|---|
| `PW` | element type: **P**recast **W**all. `PC` = **P**recast **C**olumn, `SS` = **S**olid **S**lab |
| `GF` | level: **G**round **F**loor (`B1` basement, `1F`…`7F` upper floors, `MZ` mezzanine) |
| `01` | element number on that level (also its erection mark) |
| `(M1)` | sheet type and sheet number: see below |

| Sheet code | Sheet | What's on it | Who uses it |
|---|---|---|---|
| **M**, M1, M2, M3 | **Mould (formwork) drawing** | Concrete shape only: elevation, sections, every dimension, notches, grooves, corbels, shear keys, and where each cast-in item sits. M2/M3 add detail views, a 3D view and the schedules | Mould shop / casting bed |
| **R**, R1, R2 | **Reinforcement drawing** | Rebar cage: elevation (A) and sections (1, 2, 3…) with a tag on every bar | Rebar yard / cage assembly |
| **S** | **Bar bending schedule (BBS)** | Tables only: every bar mark with diameter, shape code, leg lengths A–G, cut length, quantity and weight | Cutting and bending |
| `(BBS)` *(Apollo only)* | Excel-printed BBS | A separate BBS in spreadsheet layout (S.No / description / shape / spacing / dia / nos / A–F / length / weight) | See §7: origin needs confirming |

An element can have several sheets of one type (M1 + M2, R1 + R2) because one A3 sheet wasn't enough.

---

## 3. Anatomy of one sheet (A3 landscape)

Every DWG has **one paper-space layout (`Layout1`)**, an A3 sheet measured in mm. On it:

* **Right-hand title block** (layer `G-ANNO-TTLB`): project, general notes (concrete/steel grade, cover), legends, contractor, consultant, the **revision schedule** (Rev | Date | Description | Chkd | Appd), drawing title, job no, element no, dwg no, drawn by, sheet size, rev no, scale and level.
* **Viewports**: windows onto model space at **1:50** (elevations) or **1:25 / 1:20** (sections and details).
* **Schedules** (layer `G-ANNO-SCHD`) are plain text placed on the sheet. They are not AutoCAD TABLE objects, so you read them by grouping the text by its Y coordinate. `tools/read_dwg.py` does this.

**Model space** holds the actual drawing: **2D only (z = 0), at 1:1 in millimetres** (`$INSUNITS = 4`). Each view (elevation A, section 1, section 2…) sits side by side at true size. A 9095 mm tall wall really is 9095 units tall in model space. The "3D VIEW" is just a 2D projection made of lines; there is no solid or mesh geometry.

### Layers (Revit's AIA mapping)

| Layer | Holds |
|---|---|
| `A-WALL` | concrete outline of the element |
| `A-WALL-HDLN`, `*-HDLN` | hidden (dashed) lines |
| `S-RBAR` | rebar geometry. Each bar is drawn as its outline (two parallel lines + arcs at bends); cut bars in sections are circles or hatches |
| `S-RBAR-IDEN` | rebar tags (R sheets only), e.g. `E1 -(14)-T12@90 mm` |
| `S-BEAM` | corbels (Revit models them as beams) |
| `S-COLS` | column body (PC-GF-01) |
| `A-GENM` | generic models = cast-in hardware: lifting anchors, dowel tubes, sleeves, wire-loop boxes |
| `A-DETL*` | detail linework (shear keys, chamfers, notch details) |
| `A-ANNO-DIMS`, `G-ANNO-DIMS` | dimensions (real `DIMENSION` entities; measurements are in mm) |
| `G-ANNO-SYMB` | section heads/tails, view numbers, level markers |
| `G-ANNO-TEXT` | notes and legends |
| `G-ANNO-TTLB`, `G-ANNO-SCHD` | title block, schedules |
| `G-ANNO-REVC*` | revision clouds (the "revised as per clouded" changes) |

---

## 4. How to read a **mould drawing (M)**

**M1** = **Elevation A** (looking at the face) plus **Section 1** (through the thickness).

* **Dimension chains are labelled on the right**: `LENGTH`, `NOTCH`, `CORBEL`, `GROOVE`, `UPSTAND`, `N1`, `N2`, `N15`… Each labelled chain gives the positions of *that* feature across the element. `N1 270 | 770 | 270`, for example, puts the two N1 anchors 270 mm in from each edge.
* **Levels** (MF): `EGL −1200`, `MEZZANINE LEVEL 4000`, `ROOF LEVEL 8000`.
* **Erection mark △**: shows which way the element is installed.
* **Ⓜ︎F = Mould Face**: the face cast against the steel mould (smooth). The other face is the trowelled top. `RF` on the slab sheets marks the opposite face, probably the rough (trowelled) face.

**M2/M3** = more sections (2, 3, 4…), a **3D VIEW**, standard details (typical shear key, groove, chamfer, notch, recess) and the **schedules**:

| Schedule | Meaning |
|---|---|
| **Weight Schedule** | concrete volume (m³) and weight (kg) = volume × 2500 kg/m³. Use it for crane and lifting checks |
| **Insert Schedule** | cast-in hardware by `N`-ref. `RR-SA-5.0-240` = **RR spread anchor**, 5.0 t capacity, 240 mm long (lifting anchors). `60 mm dowel tube` / `50 DIA SLEEVE` = grout sleeves for the connections. `12.9Ø lifting insert` on the column |
| **U-bar Schedule** | `N11`: U-bars projecting from the edges (wet-joint loops) |
| **Projecting Bar Schedule** | `N12`, `N6`: bars that stick out of the concrete to tie into the in-situ concrete |
| **Dowel Bar Schedule** | `N15`, `N17`, `N7`: dowels that go into the dowel tubes of the element below |
| **Loop Bar Schedule** | wire-loop boxes (`loopbox down bent` block) |
| **Typical Schedule For …** *(Apollo)* | the list of actual element IDs that this one drawing covers |

In MF Factory the `N`-numbers are used consistently: N1–N3 lifting anchors, N4 dowel tube, N11 U-bar, N12 projecting bar, N15/N17 dowel bar.

---

## 5. How to read a **reinforcement drawing (R)**

Same views as the mould drawing, but showing the cage. Each bar group has a **tag**:

```
 E1 -(14)-T12@90 mm
 │    │    │   └── spacing (centre to centre)
 │    │    └────── T = high-yield TMT bar, 12 = diameter in mm
 │    └─────────── quantity of bars
 └──────────────── bar MARK → look it up in the BBS (S sheet)
```

Other forms: `G -(2)-T16 Perimeter Bar`, `J -(2)-T20 DOWEL`, `B -(61)-T8 U Bar@150 mm`, and in Apollo `4 -T16 CRACK BAR` (diagonal bars at opening corners).
Next to the elevation, the hatched "comb" lines with `T8 @150 mm` show how the spacing of each layer is distributed.

Apollo R sheets also carry a **summary schedule** (total length and weight per diameter) and a **"REINFORCEMENT TYPICAL FOR"** note listing every floor's copy of the element.

---

## 6. How to read a **bar bending schedule (S)**

* **Summary Schedule**: total bar length and weight per diameter, with a grand total = the steel for one element.
* **Rebar schedule for PW-GF-xx (A) / (B) / (C)**: the cage split into sub-assemblies. In PW-GF-01, for example, (A) is the main wall mesh and perimeter bars, (B) the corbel bars and (C) the cranked projecting bars.
  Columns: `Schedule Mark | Bar Diameter | Shape | A B C D E (G) | Bar Length | Total Bar Length | Quantity | Weight`.
* **Shape-code key** (right-hand side of the S sheet): `M_00` straight, `M_17` U-bar, `M_17A` L-bar, `M_T1` closed link/stirrup with hooks, and `Rebar Shape 8 / 9 / 26 / 30 / 31` custom cranked or hooked shapes (each drawn with its A/B/C… legs).
* Unit weight = d² / 162 kg/m (8 mm → 0.395, 10 → 0.617, 12 → 0.889, 16 → 1.580, 20 → 2.469, 25 → 3.858).

The **mark letters tie the R sheet to the S sheet**. Tag `E1 -(14)-T12@90` on the R sheet is row `E1 | 12 mm | M_00 | … | 14 |` in the S sheet.

---

## 7. Element-by-element

Weight = concrete weight from the Weight Schedule. **"Rebar from"** says where the reinforcement is detailed: many MF walls have no R/S sheets and their M2 sheet says *"FOR REINFORCEMENT DETAILS REFER PW-GF-xx"*.

### 01 MF Factory (ESP24075)

| Element | Sheets | Vol m³ | Weight kg | Rebar from |
|---|---|---|---|---|
| PC-GF-01 (column) | M, R | 0.86 | 2139 | own |
| PW-GF-01 | M1 M2 R S | 2.27 | 5676 | own |
| PW-GF-02 | M1 M2 R S | 1.11 | 2784 | own |
| PW-GF-03 | M1 M2 | 3.97 | 9928 | PW-GF-02(R) ⚠️ per M2 note, but can't be (3.5× volume, 10 tubes vs 3) |
| PW-GF-04 | M1 M2 | 3.98 | 9939 | PW-GF-02(R) ⚠️ per M2 note, but can't be (3.5× volume, 10 tubes vs 3) |
| PW-GF-05 | M1 M2 M3 R1 R2 S | 2.02 | 5054 | own |
| PW-GF-06 | M1 M2 R S | 1.40 | 3493 | own |
| PW-GF-07 | M1 M2 R S | 2.20 | 5490 | own |
| PW-GF-08 | M1 M2 R1 R2 S | 2.44 | 6096 | own |
| PW-GF-09 | M1 M2 M3 R1 R2 S | 1.82 | 4548 | own |
| PW-GF-10 | M1 M2 | 4.07 | 10181 | PW-GF-30 |
| PW-GF-11 | M1 M2 R1 R2 S | 4.30 | 10754 | own |
| PW-GF-12 | M1 M2 | 4.07 | 10179 | PW-GF-30 |
| PW-GF-13 | M1 M2 | 4.30 | 10757 | PW-GF-11 |
| PW-GF-14 | M1 M2 | 4.07 | 10184 | PW-GF-30 |
| PW-GF-15 | M1 M2 | 2.93 | 7325 | PW-GF-30 |
| PW-GF-16 | M1 M2 | 2.93 | 7331 | PW-GF-30 |
| PW-GF-17 | M1 M2 | 2.93 | 7320 | PW-GF-30 |
| PW-GF-18 | M1 M2 R S | 2.00 | 5008 | own |
| PW-GF-19 | M1 M2 | 2.09 | 5224 | PW-GF-07 |
| PW-GF-20 | M1 M2 | 2.10 | 5238 | PW-GF-07 |
| PW-GF-21 | M1 M2 *(no PDF)* | 2.09 | 5227 | PW-GF-07 |
| PW-GF-22 | M1 M2 | 2.08 | 5199 | PW-GF-07 |
| PW-GF-23 | M1 M2 (+ older single sheet **M**, rev 0 only, no PDF) | 1.97 | 4915 | PW-GF-26 |
| PW-GF-24 | M1 M2 | 2.21 | 5529 | PW-GF-25 |
| PW-GF-25 | M1 M2 R S | 1.69 | 4230 | own |
| PW-GF-26 | M1 M2 R S (+ older single sheet **M**, no PDF) | 1.65 | 4123 | own |
| PW-GF-27 | M1 M2 R1 R2 S | 1.76 | 4411 | own |
| PW-GF-28 | M1 M2 | 3.19 | 7973 | PW-GF-30 |
| PW-GF-29 | M1 M2 | 3.19 | 7973 | PW-GF-30 |
| PW-GF-30 | M1 M2 R1 R2 (BBS is on R2) | 3.19 | 7973 | own |
| PW-GF-31 | M1 M2 | 3.18 | 7961 | PW-GF-30 |

`PW-GF-23(M)` and `PW-GF-26(M)` are earlier single-sheet versions (21-04-25) that were later split into M1 + M2 (rev 1, 26-05-25). Treat M1/M2 as current.

### 02 Apollo Girls Hostel, Right Wing (ESP25087), FOR PRODUCTION, May 2026

| Element | Sheets | Vol m³ | Weight kg | Typical for / rebar from |
|---|---|---|---|---|
| PW-GF-02 | M1 M2 R + BBS | 1.37 | 3420 | rebar typical for PW-GF-02, PW-1F-02 … PW-7F-02. Wall with a window opening and diagonal crack bars |
| PW-GF-09 | M1 M2 R + BBS | 1.52 | 3789 | rebar typical for PW-GF-09, PW-1F-09 … PW-7F-09 |
| PW-GF-29 | M1 M2 *(no PDF)* | 1.27 | 3177 | mould typical for PW-GF-25/29, PW-1F-25/29, PW-2F-25/29. Rebar: PW-GF-45(R) |
| PW-GF-45 | R only *(no PDF)* | – | – | rebar typical for PW-(B1/GF/1F/2F)-10, -17, -18, -25, -29, plus PW-GF/1F/2F-45 and -53 |
| SS-GF-01 (solid slab) | M R | 1.93 | 4814 | rebar typical for SS-GF-01, SS-GF-06, SS-1F/2F/3F-01/04/07/09 |

### 03 PW-01 (ESP22077)

`PW-01(R).dwg` + PDFs of the R and S sheets. Seven approval revisions (Aug 2022 → "revised as per clouded" Mar 2024).

---

## 8. Things to know / open questions

1. **`PW-GF-02(BBS).pdf` and `PW-GF-09(BBS).pdf` (Apollo)** were printed from Excel ("Microsoft Print to PDF") on **17-07-2026**, after the drawings were issued. Their totals **don't match** the drawing summary schedules: 318.96 kg vs 369.24 kg on PW-GF-02(R). Please confirm whether the company sent these or someone made them.
2. **`_not_from_company/`**:
   * `PW-01-PW-01_BBS_2750x3200*.pdf`: generated on 20-07-2026 by our earlier code ("reconstructed from shop drawing"). Not a company document.
   * `SS-GF-01(M).dxf`: a DXF conversion we made of the DWG.
   * `missing.txt`: your own notes ("complete the dotted lines, corbel missing, bending in the corners, double layers, corrugated pipes").
3. **Missing PDFs**: MF PW-GF-21 (M1, M2), PW-GF-23(M), PW-GF-26(M); Apollo PW-GF-29 (M1, M2) and PW-GF-45(R). The DWG is the only copy.
4. The archives are the cleanest sources: `Ground Floor.rar` = the complete MF set (97 DWG + 93 PDF). `DRAWINGS.zip` / `DRAWINGS.rar` = the 8 Apollo files for PW-GF-02, PW-GF-09 and SS-GF-01. The 8 loose `.dwg` files in the repo root are re-saves of those Apollo DWGs, with identical content.

---

## 9. Reading a DWG yourself

DWG is AutoCAD's closed binary format. The practical route is **DWG → DXF (open text format) → parse with Python**.

```bash
brew install libredwg          # provides dwg2dxf / dwgread
pip install ezdxf pymupdf

# quick look at any sheet: title block, revisions, schedules, layers
python3 tools/read_dwg.py "01_MF-FACTORY_ESP24075/PW-GF-01/PW-GF-01(S).dwg"
python3 tools/read_dwg.py "01_MF-FACTORY_ESP24075/PW-GF-01/PW-GF-01(R).dwg" --model   # + every rebar tag
```

Things worth knowing when parsing:

* **Paper space (`Layout1`)** = the sheet: title block, notes, schedules. **Model space** = the geometry at 1:1 mm.
* Schedules are loose `MTEXT` cells, not tables. Group them by Y to rebuild rows.
* Rebar tags are `MTEXT` on `S-RBAR-IDEN`. The mark letter and the `-(qty)-Tdia@spacing` text are often **two separate texts** placed side by side.
* Dimensions are `DIMENSION` entities: `dim.get_measurement()` gives the true mm value.
* Lifting anchors, corbels and rebar in the 3D views are `INSERT`s of named blocks (`RR spread anchor…`, `M_Rectangular Corbel`, `Rebar Bar - Part…`).
* The PDFs are vector prints of the same sheets, so their text is extractable with PyMuPDF (`fitz`). They are the quickest way to *see* a sheet.
