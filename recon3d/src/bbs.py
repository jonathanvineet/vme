"""Step 1: parse the bar bending schedule tables out of an S sheet (or any sheet carrying them).

Tables are loose MTEXT cells, centre-aligned under their header text.
We rebuild them by:  title "Rebar schedule for X(G)"  ->  header row ("Schedule Mark" ...)
-> data rows below, each cell assigned to the header column with the nearest X.
"""
import json
import re
import sys

import ezdxf


def texts(doc):
    out = []
    for lay in doc.layouts:
        if lay.name == "Model":
            continue
        for e in lay.query("TEXT MTEXT"):
            t = e.plain_text() if e.dxftype() == "MTEXT" else e.dxf.text
            t = re.sub(r"\s+", " ", t).strip()
            if t:
                out.append(dict(x=e.dxf.insert.x, y=e.dxf.insert.y, t=t))
    return out


def group_rows(cells, tol=1.0):
    rows = []
    for c in sorted(cells, key=lambda c: -c["y"]):
        if rows and abs(rows[-1][0]["y"] - c["y"]) <= tol:
            rows[-1].append(c)
        else:
            rows.append([c])
    return [sorted(r, key=lambda c: c["x"]) for r in rows]


def mm(s):
    m = re.fullmatch(r"(-?[\d.]+) ?mm", s)
    return float(m.group(1)) if m else None


def parse_tables(ts):
    tables = []
    titles = [t for t in ts if re.match(r"Rebar schedule for", t["t"], re.I)]
    for ti in titles:
        # header row: "Schedule Mark" cell closest below the title, roughly same horizontal span
        heads = [t for t in ts if t["t"] == "Schedule Mark" and 0 < ti["y"] - t["y"] < 20]
        if not heads:
            continue
        h0 = min(heads, key=lambda t: ti["y"] - t["y"])
        hdr = [t for t in ts if abs(t["y"] - h0["y"]) < 3.5 and t["x"] >= h0["x"] - 5]
        # header cells may be two-line ("Total Bar\nLength") -> keep by x, merge
        cols = {}
        for c in hdr:
            k = round(c["x"], 0)
            cols.setdefault(k, []).append(c["t"])
        known = {"Schedule Mark", "Bar Diameter", "Shape", "Bar Length", "Total Bar Length", "Quantity", "Weight"}
        cols = {k: v for k, v in cols.items() if " ".join(v) in known or re.fullmatch(r"[A-K]", " ".join(v))}
        colx = sorted(cols)
        names = [" ".join(cols[k]) for k in colx]
        # restrict horizontal span to the header extent
        x0, x1 = colx[0] - 12, colx[-1] + 12
        below = [t for t in ts if x0 <= t["x"] <= x1 and h0["y"] - 150 < t["y"] < h0["y"] - 2.5]
        rows = []
        for r in group_rows(below):
            row = {}
            for c in r:
                j = min(range(len(colx)), key=lambda j: abs(colx[j] - c["x"]))
                if abs(colx[j] - c["x"]) < 6:
                    row[names[j]] = c["t"]
            if "Schedule Mark" not in row:
                # first row without a mark = the table total row -> stop
                if rows and any(k.startswith("Total") for k in row):
                    rows.append({"_total": row})
                break
            rows.append(row)
        tables.append(dict(title=ti["t"], columns=names, rows=rows))
    return tables


def parse_summary(ts):
    s = [t for t in ts if t["t"] == "Summary Schedule"]
    if not s:
        return None
    s = s[0]
    near = [t for t in ts if abs(t["x"] - s["x"]) < 40 and s["y"] - 60 < t["y"] < s["y"]]
    out, total = [], None
    for r in group_rows(near):
        v = [c["t"] for c in r]
        if len(v) == 3 and re.fullmatch(r"\d+ mm", v[0]) and v[2].endswith("kg"):
            out.append(dict(dia=mm(v[0]), length=mm(v[1]), weight=float(v[2].split()[0])))
        elif len(v) == 2 and v[0].endswith("mm") and v[1].endswith("kg") and out:
            total = dict(length=mm(v[0]), weight=float(v[1].split()[0]))
            break
    return dict(rows=out, total=total)


if __name__ == "__main__":
    doc = ezdxf.readfile(sys.argv[1])
    ts = texts(doc)
    res = dict(tables=parse_tables(ts), summary=parse_summary(ts))
    json.dump(res, open(sys.argv[2], "w"), indent=1)
    for t in res["tables"]:
        print(t["title"], "|", t["columns"])
        for r in t["rows"]:
            print("   ", r)
    print("SUMMARY", res["summary"])
