"""Step 1 check: is the BBS internally consistent?  Re-derive every number from its inputs.

C1  Total Bar Length  == Quantity x Bar Length                      (exact)
C2  Weight            == Total length [m] x unit weight              (to 0.01 kg)   - which unit-weight formula?
C3  table total row   == sum of its rows (length, qty, weight)
C4  summary per dia   == sum of all rows of that dia (length exact, weight to 0.01/row)
C5  grand total       == sum of everything
C6  Bar Length vs shape legs: observed only (bend allowance / rounding rule is investigated in a later step)
"""
import json
import math
import re
import sys
from collections import defaultdict

UNIT = {
    "d2/162": lambda d: d * d / 162.0,
    "steel 7850": lambda d: math.pi / 4 * (d / 1000) ** 2 * 7850,
    "steel 7860": lambda d: math.pi / 4 * (d / 1000) ** 2 * 7860,
}


def num(s):
    m = re.match(r"-?[\d.]+", s)
    return float(m.group(0)) if m else None   # e.g. "<varies>" = varying-length bar set


def main(path):
    bbs = json.load(open(path))
    rows = []
    for t in bbs["tables"]:
        grp = re.search(r"\((\w)\)?\s*$", t["title"]).group(1)
        for r in t["rows"]:
            if "_total" in r:
                continue
            legs = {k: num(v) for k, v in r.items() if re.fullmatch(r"[A-K]", k)}
            rows.append(dict(group=grp, mark=r["Schedule Mark"], dia=num(r["Bar Diameter"]), shape=r["Shape"],
                             legs=legs, length=num(r["Bar Length"]), total=num(r["Total Bar Length"]),
                             qty=int(r["Quantity"]), weight=num(r["Weight"])))
    fails = 0
    print(f"{len(rows)} bar marks in {len(bbs['tables'])} tables\n")

    print("C1  total = qty x length")
    for r in rows:
        ok = abs(r["qty"] * r["length"] - r["total"]) < 0.5
        fails += not ok
        print(f"   {'OK ' if ok else 'FAIL'} {r['mark']:3s} {r['qty']:4d} x {r['length']:7.0f} = {r['qty']*r['length']:9.0f}  (BBS {r['total']:.0f})")

    print("\nC2  weight = total[m] x unit weight   (which formula fits?)")
    best = None
    for name, f in UNIT.items():
        err = max(abs(r["total"] / 1000 * f(r["dia"]) - r["weight"]) for r in rows)
        print(f"   {name:11s} worst error {err:.4f} kg")
        if best is None or err < best[1]:
            best = (name, err)
    f = UNIT[best[0]]
    print(f"   -> using {best[0]}")
    for r in rows:
        w = r["total"] / 1000 * f(r["dia"])
        ok = abs(w - r["weight"]) <= 0.0051
        fails += not ok
        print(f"   {'OK ' if ok else 'FAIL'} {r['mark']:3s} {r['total']/1000:8.3f} m x {f(r['dia']):.4f} = {w:7.3f} kg  (BBS {r['weight']:.2f})")

    print("\nC3  table totals")
    for t in bbs["tables"]:
        grp = re.search(r"\((\w)\)?\s*$", t["title"]).group(1)
        tot = [r["_total"] for r in t["rows"] if "_total" in r]
        mine = [r for r in rows if r["group"] == grp]
        L, Q, W = sum(r["total"] for r in mine), sum(r["qty"] for r in mine), sum(r["weight"] for r in mine)
        if not tot:
            print(f"   ??   ({grp}) no total row found;  sums would be {L:.0f} mm, {Q}, {W:.2f} kg")
            continue
        tot = tot[0]
        ok = abs(L - num(tot["Total Bar Length"])) < 0.5 and Q == int(tot["Quantity"]) and abs(W - num(tot["Weight"])) <= 0.01 * len(mine)
        fails += not ok
        print(f"   {'OK ' if ok else 'FAIL'} ({grp}) {L:.0f} mm / {Q} bars / {W:.2f} kg   (BBS {tot['Total Bar Length']} / {tot['Quantity']} / {tot['Weight']})")

    print("\nC4  summary per diameter")
    by = defaultdict(list)
    for r in rows:
        by[r["dia"]].append(r)
    s = bbs["summary"]
    for sr in s["rows"]:
        mine = by.get(sr["dia"], [])
        L, W = sum(r["total"] for r in mine), sum(r["weight"] for r in mine)
        Wf = L / 1000 * f(sr["dia"])
        ok = abs(L - sr["length"]) < 0.5 and abs(Wf - sr["weight"]) <= 0.0051
        fails += not ok
        print(f"   {'OK ' if ok else 'FAIL'} T{sr['dia']:<3.0f} {L:8.0f} mm  {Wf:7.2f} kg (sum of rounded rows {W:.2f})   (BBS {sr['length']:.0f} / {sr['weight']:.2f})")
    missing = set(by) - {sr["dia"] for sr in s["rows"]}
    if missing:
        fails += 1
        print("   FAIL diameters in tables but not in summary:", missing)

    print("\nC5  grand total")
    L, W = sum(r["total"] for r in rows), sum(sr["weight"] for sr in s["rows"])
    ok = abs(L - s["total"]["length"]) < 0.5 and abs(W - s["total"]["weight"]) <= 0.011
    fails += not ok
    print(f"   {'OK ' if ok else 'FAIL'} {L:.0f} mm  {W:.2f} kg   (BBS {s['total']['length']:.0f} / {s['total']['weight']:.2f})"
          f"   bars: {sum(r['qty'] for r in rows)}")

    print("\nC6  bar length vs sum of legs (observation, not a pass/fail)")
    for r in rows:
        legs = [v for v in r["legs"].values() if v]
        vary = ' <varies>' if None in r['legs'].values() else ''
        print(f"   {r['mark']:3s} T{r['dia']:<3.0f} {r['shape']:14s} legs {'+'.join(f'{v:.0f}' for v in legs):28s} = {sum(legs):6.0f}"
              f"   bar length {r['length']:6.0f}   diff {r['length']-sum(legs):+5.0f}{vary}")

    print(f"\n{'ALL CHECKS PASS' if not fails else f'{fails} FAILURES'}")
    return fails


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
