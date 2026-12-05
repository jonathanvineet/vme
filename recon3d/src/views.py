"""Shared helpers: load a sheet DXF, list its views (viewport -> model-space box + title), find which view a point is in."""
import re

import ezdxf


def mtext(e):
    t = e.plain_text() if e.dxftype() == "MTEXT" else e.dxf.text
    return re.sub(r"\s+", " ", t).strip()


def views(doc):
    ps = doc.layouts.get("Layout1")
    titles = [(e.dxf.insert.x, e.dxf.insert.y, mtext(e)) for e in ps.query("MTEXT TEXT")]
    out = []
    for v in ps.query("VIEWPORT"):
        c, w, h = v.dxf.center, v.dxf.width, v.dxf.height
        if w < 20 or h < 10:
            continue
        sc = v.dxf.view_height / h
        vc = v.dxf.view_center_point
        box = (vc.x - w * sc / 2, vc.y - h * sc / 2, vc.x + w * sc / 2, vc.y + h * sc / 2)
        near = [t for t in titles if c.x - w / 2 - 20 < t[0] < c.x + w / 2 + 20 and c.y - h / 2 - 25 < t[1] < c.y - h / 2 + 5]
        kind = next((t[2] for t in near if re.search(r"ELEVATION|SECTION|VIEW|DETAIL|PLAN", t[2])), "?")
        num = next((t[2] for t in near if re.fullmatch(r"[A-Z0-9]", t[2])), "?")
        out.append(dict(name=f"{kind.replace(' ', '')}-{num}", kind=kind, num=num, scale=round(sc), box=box,
                        paper=(c.x, c.y, w, h)))
    return out


def view_of(x, y, vs):
    for v in vs:
        b = v["box"]
        if b[0] <= x <= b[2] and b[1] <= y <= b[3]:
            return v["name"]
    return None
