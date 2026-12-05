"""Step 4a: recover straight bar segments in a view from the S-RBAR outline linework.

1. take S-RBAR LINEs inside the view box
2. merge collinear fragments (hidden-line removal cuts bars where others pass in front) - gap <= GAP
3. pair parallel merged lines whose separation == a bar diameter and that overlap -> one bar segment
   (centre-line, dia, extent)
"""
import collections
import json
import sys

import ezdxf

GAP = 25.0
DIAS = (8, 10, 12, 16, 20, 25)


def merged_lines(ms, box, layer="S-RBAR"):
    inb = lambda p: box[0] <= p.x <= box[2] and box[1] <= p.y <= box[3]
    groups = collections.defaultdict(list)  # (orient, coord) -> intervals
    for e in ms.query(f'LINE[layer=="{layer}"]'):
        s, t = e.dxf.start, e.dxf.end
        if not (inb(s) and inb(t)):
            continue
        if abs(s.y - t.y) < 0.01:
            groups[("H", round(s.y, 1))].append(tuple(sorted((s.x, t.x))))
        elif abs(s.x - t.x) < 0.01:
            groups[("V", round(s.x, 1))].append(tuple(sorted((s.y, t.y))))
    out = []
    for (o, c), iv in groups.items():
        iv.sort()
        cur = list(iv[0])
        for a, b in iv[1:]:
            if a <= cur[1] + GAP:
                cur[1] = max(cur[1], b)
            else:
                out.append((o, c, cur[0], cur[1]))
                cur = [a, b]
        out.append((o, c, cur[0], cur[1]))
    return out


def pair_bars(lines, min_len=20):
    """pair lines at distance == dia; greedy: nearest partner first, best overlap."""
    by = collections.defaultdict(list)
    for o, c, a, b in lines:
        if b - a >= min_len:
            by[o].append((c, a, b))
    bars = []
    for o, ls in by.items():
        ls.sort()
        used = set()
        for i, (c, a, b) in enumerate(ls):
            if i in used:
                continue
            best = None
            for j in range(i + 1, len(ls)):
                c2, a2, b2 = ls[j]
                sep = c2 - c
                if sep > max(DIAS) + 0.5:
                    break
                if j in used:
                    continue
                d = next((d for d in DIAS if abs(sep - d) < 0.3), None)
                if d is None:
                    continue
                ov = min(b, b2) - max(a, a2)
                if ov <= 0.6 * min(b - a, b2 - a2):
                    continue
                if best is None or ov > best[1]:
                    best = (j, ov, d, c2, a2, b2)
            if best:
                j, ov, d, c2, a2, b2 = best
                used.update((i, j))
                bars.append(dict(o=o, c=round((c + c2) / 2, 1), a=round(min(a, a2), 1), b=round(max(b, b2), 1), dia=d))
    return bars


if __name__ == "__main__":
    doc = ezdxf.readfile(sys.argv[1])
    vs = json.load(open(sys.argv[2]))["views"]
    view = sys.argv[3]
    box = next(v["box"] for v in vs if v["name"] == view)
    lines = merged_lines(doc.modelspace(), box)
    bars = pair_bars(lines)
    json.dump(bars, open(sys.argv[4], "w"), indent=0)
    print(f"{view}: {len(lines)} merged lines -> {len(bars)} bar segments")
    c = collections.Counter((b["o"], b["dia"], round(b["b"] - b["a"])) for b in bars)
    for k, v in sorted(c.items(), key=lambda kv: (kv[0][0], kv[0][1], -kv[1])):
        print(f"  {k[0]} T{k[1]:<3d} len {k[2]:6d}  x{v}")
