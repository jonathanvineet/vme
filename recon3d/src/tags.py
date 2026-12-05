"""Step 3: read every rebar tag on an R sheet and link it to the BBS.

A tag is drawn as two MTEXTs on layer S-RBAR-IDEN, side by side on the same line:
    "E1"   +   "-(14)-T12@90 mm"   /  "-(14) -(T12)"  /  "-(2)-T16 Perimeter Bar"  /  "-(2)-T20 DOWEL"
Spacing "combs" next to the elevation carry only "T12 @90 mm" (no mark).
"""
import json
import re
import sys

import ezdxf

from views import mtext, view_of, views

BODY = re.compile(r"-?\s*\((\d+)\)\s*-?\s*\(?T(\d+)\s*([^)@]*?)\)?\s*(?:@\s*(\d+)\s*mm)?\s*$")


def read_tags(doc):
    vs = views(doc)
    ms = doc.modelspace()
    txt = [dict(x=e.dxf.insert.x, y=e.dxf.insert.y, t=mtext(e)) for e in ms.query('MTEXT TEXT[layer=="S-RBAR-IDEN"]')]
    marks = [t for t in txt if re.fullmatch(r"[A-Z]\d?", t["t"])]
    bodies = [t for t in txt if BODY.match(t["t"])]
    combs = [t for t in txt if re.fullmatch(r"T\d+ (U Bar )?@\s*\d+ mm", t["t"])]
    used, tags = set(), []
    for m in marks:
        cand = [b for b in bodies if abs(b["y"] - m["y"]) < 15 and 0 < b["x"] - m["x"] < 400 and id(b) not in used]
        if not cand:   # rotated tag: body text sits directly above the mark letter
            cand = [b for b in bodies if abs(b["x"] - m["x"]) < 15 and 0 < b["y"] - m["y"] < 400 and id(b) not in used]
        if not cand:
            tags.append(dict(mark=m["t"], view=view_of(m["x"], m["y"], vs), x=m["x"], y=m["y"], body=None))
            continue
        b = min(cand, key=lambda b: b["x"] - m["x"])
        used.add(id(b))
        q, dia, desc, sp = BODY.match(b["t"]).groups()
        tags.append(dict(mark=m["t"], view=view_of(m["x"], m["y"], vs), x=round(m["x"]), y=round(m["y"]), body=b["t"],
                         qty=int(q), dia=int(dia), desc=desc.strip(), spacing=int(sp) if sp else None))
    orphan = [b["t"] for b in bodies if id(b) not in used]
    return vs, tags, [dict(t=c["t"], view=view_of(c["x"], c["y"], vs), x=round(c["x"]), y=round(c["y"])) for c in combs], orphan


if __name__ == "__main__":
    doc = ezdxf.readfile(sys.argv[1])
    bbs = json.load(open(sys.argv[2]))
    vs, tags, combs, orphan = read_tags(doc)
    json.dump(dict(views=vs, tags=tags, combs=combs, orphan=orphan), open(sys.argv[3], "w"), indent=1)

    B = {}
    for t in bbs["tables"]:
        for r in t["rows"]:
            if "_total" not in r:
                B[r["Schedule Mark"]] = dict(dia=int(float(r["Bar Diameter"].split()[0])), qty=int(r["Quantity"]), shape=r["Shape"])

    print("VIEWS:", [v["name"] for v in vs])
    print(f"\n{len(tags)} tags, {len(combs)} spacing combs, {len(orphan)} orphan bodies {orphan}\n")
    fails = 0
    print("Per BBS mark: where it is tagged and whether qty/dia agree")
    for mk, b in B.items():
        ts = [t for t in tags if t["mark"] == mk]
        bad = [t for t in ts if t.get("dia") not in (None, b["dia"])]
        qtys = sorted({t.get("qty") for t in ts if t.get("qty")})
        ok = bool(ts) and not bad
        fails += not ok
        where = ", ".join(sorted({f"{t['view']}" for t in ts}))
        print(f"  {'OK ' if ok else 'FAIL'} {mk:3s} BBS T{b['dia']:<3d} x{b['qty']:<4d} {b['shape']:14s} tagged {len(ts)}x in [{where}]  tag qty {qtys}"
              + ("  <-- qty differs" if qtys and b["qty"] not in qtys else ""))
    extra = sorted({t["mark"] for t in tags} - set(B))
    if extra:
        fails += 1
        print("  FAIL tags with no BBS mark:", extra)
    print("\nPer view: sum of tag quantities (each tag = one SET of bars)  vs BBS qty")
    names = [v["name"] for v in vs]
    print("  mark  BBS  " + "  ".join(f"{n[-12:]:>14s}" for n in names))
    for mk, b in B.items():
        cells = []
        for n in names:
            q = [t.get("qty") or 0 for t in tags if t["mark"] == mk and t["view"] == n]
            cells.append(f"{'+'.join(map(str, q)) + '=' + str(sum(q)) if q else '-':>14s}")
        print(f"  {mk:4s} {b['qty']:4d}  " + "  ".join(cells))
    print("\nCHECK: for every mark, max over views of (sum of set qty) == BBS qty, and no view exceeds it")
    for mk, b in B.items():
        sums = {n: sum(t.get("qty") or 0 for t in tags if t["mark"] == mk and t["view"] == n) for n in names}
        full = [n for n, v in sums.items() if v == b["qty"]]
        over = [n for n, v in sums.items() if v > b["qty"]]
        ok = bool(full) and not over
        fails += not ok
        print(f"  {'OK ' if ok else 'FAIL'} {mk:3s} complete in: {full}" + (f"  EXCEEDS in {over}" if over else ""))
    print("\nSpacing combs:", sorted({(c['view'], c['t']) for c in combs}))
    print(f"\n{'ALL MARKS TAGGED, DIA AGREE' if not fails else f'{fails} PROBLEMS'}")
