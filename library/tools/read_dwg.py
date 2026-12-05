#!/usr/bin/env python3
"""Print what is inside a VME precast DWG sheet.

Usage:
    python3 tools/read_dwg.py "01_MF-FACTORY_ESP24075/PW-GF-01/PW-GF-01(R).dwg"
    python3 tools/read_dwg.py <file.dwg> --model      # also dump model-space labels

Needs: `dwg2dxf` (brew install libredwg) and `pip install ezdxf`.
The DWG is converted to a temporary DXF; the original is never modified.
"""
import collections
import os
import re
import subprocess
import sys
import tempfile

import ezdxf


def to_dxf(path):
    if path.lower().endswith(".dxf"):
        return path, None
    tmp = tempfile.mkdtemp()
    out = os.path.join(tmp, "sheet.dxf")
    subprocess.run(["dwg2dxf", "-y", "-o", out, path], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out, tmp


def text_of(e):
    t = e.plain_text() if e.dxftype() == "MTEXT" else e.dxf.text
    return re.sub(r"\s+", " ", t).strip()


def rows(texts, tol=1.2):
    """Group paper-space texts into table rows (same Y within tol)."""
    out = []
    for t in sorted(texts, key=lambda t: -t[1]):
        if out and abs(out[-1][0] - t[1]) <= tol:
            out[-1][1].append(t)
        else:
            out.append([t[1], [t]])
    return [[c[2] for c in sorted(r[1], key=lambda c: c[0])] for r in out]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    dxf, tmp = to_dxf(path)
    doc = ezdxf.readfile(dxf)
    msp = doc.modelspace()

    paper = []
    for lay in doc.layouts:
        if lay.name == "Model":
            continue
        for e in lay.query("TEXT MTEXT"):
            s = text_of(e)
            if s:
                paper.append((e.dxf.insert.x, e.dxf.insert.y, s, e.dxf.layer))

    print(f"== {os.path.basename(path)}  (DXF version {doc.dxfversion})")
    print("\n-- Model space entities:")
    print("  ", dict(collections.Counter(e.dxftype() for e in msp).most_common()))
    print("-- Layers used in model space:")
    for lay, n in collections.Counter(e.dxf.layer for e in msp).most_common():
        print(f"   {lay:24s} {n}")

    print("\n-- Sheet text, row by row (title block, notes, schedules):")
    for r in rows(paper):
        print("   " + " | ".join(r))

    if "--model" in sys.argv:
        print("\n-- Model-space labels (rebar tags, view symbols):")
        for e in msp.query("TEXT MTEXT"):
            s = text_of(e)
            if s:
                print(f"   {e.dxf.layer:14s} {e.dxf.insert.x:9.0f} {e.dxf.insert.y:9.0f}  {s}")

    if tmp:
        os.remove(dxf)
        os.rmdir(tmp)


if __name__ == "__main__":
    main()
