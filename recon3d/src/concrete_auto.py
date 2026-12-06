"""Concrete for any element, automatically, from its mould sheets (M, M1, M2, M3).

Method (three-view hull):
  E(x, y)  face outline       - polygonized A-WALL lines of the elevation view (W x H)
  P(x, z)  plan profile       - polygonized A-WALL lines of the plan sections (W x T); the one with the largest area
  S(z, y)  side profile       - polygonized A-WALL lines of the side section(s) (T x H); the one with the largest area
  solid    = {(x,y,z): (x,y) in E, (x,z) in P, (z,y) in S}  + corbel blocks (M_Rectangular Corbel)  - dowel tubes
Volume is integrated over Y (2.5 mm bands) and compared with the Weight Schedule (kg / 2500).
Not modelled (small, element-specific, show up in the residual): shear-key pockets, MF recesses, grooves, anchor formers.
The hand-verified elements (PW-GF-01, PW-GF-02, notes/06 and 10) are the reference for this method.

usage: python3 concrete_auto.py <element key e.g. 01_PW-GF-05> [...]   -> out/model/<key>.concrete.json
"""
import glob
import json
import math
import os
import sys

import ezdxf
from ezdxf import bbox
from shapely.geometry import LineString, MultiPolygon, Polygon, box
from shapely.ops import polygonize, unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from views import views  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DXF = os.path.join(ROOT, "out", "dxf")
OUT = os.path.join(ROOT, "out", "model")


def segs(ms, bx, layer="A-WALL"):
    inb = lambda x, y: bx[0] <= x <= bx[2] and bx[1] <= y <= bx[3]
    out = []
    for e in ms.query(f'LINE ARC LWPOLYLINE[layer=="{layer}"]'):
        if e.dxftype() == "LINE":
            s, t = e.dxf.start, e.dxf.end
            if inb(s.x, s.y) and inb(t.x, t.y):
                out.append([(s.x, s.y), (t.x, t.y)])
        elif e.dxftype() == "ARC":
            c = e.dxf.center
            if inb(c.x, c.y):
                a0, a1 = math.radians(e.dxf.start_angle), math.radians(e.dxf.end_angle)
                if a1 < a0:
                    a1 += 2 * math.pi
                n = max(2, int((a1 - a0) / 0.1))
                pts = [(c.x + e.dxf.radius * math.cos(a0 + (a1 - a0) * k / n), c.y + e.dxf.radius * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
                out.append(pts)
        else:
            pts = [(p[0], p[1]) for p in e.get_points()]
            if pts and inb(*pts[0]):
                out.append(pts + ([pts[0]] if e.closed else []))
    return out


def outline(sg, gap=6.0):
    """outer boundary of the linework, closing gaps < 2*gap (edges broken where bars/inserts cross them):
    thicken every line by `gap` (mitred), take the outer ring, shrink back by `gap`. Coordinates relative to the min corner."""
    x0 = min(p[0] for s in sg for p in s)
    y0 = min(p[1] for s in sg for p in s)
    lines = [LineString([(p[0] - x0, p[1] - y0) for p in s]) for s in sg if len(s) > 1]
    u = unary_union([ln.buffer(gap, join_style=2, cap_style=3) for ln in lines])
    if isinstance(u, MultiPolygon):
        u = max(u.geoms, key=lambda g: g.area)
    if u.is_empty:
        return None, (x0, y0)
    shell = Polygon(u.exterior).buffer(-gap, join_style=2)
    if isinstance(shell, MultiPolygon):
        shell = max(shell.geoms, key=lambda g: g.area)
    if shell.is_empty:
        return None, (x0, y0)
    shell = shell.simplify(0.05)
    bx0, by0 = shell.bounds[:2]  # re-anchor at the true min corner (lines may start inside after shrinking)
    from shapely.affinity import translate
    return translate(shell, -bx0, -by0), (x0 + bx0, y0 + by0)


DROP = []


def collect(key):
    """all views of all mould sheets of an element, classified by shape"""
    files = sorted(glob.glob(os.path.join(DXF, f"{key}(M*).dxf")))
    if any(f.endswith("(M).dxf") for f in files) and any("(M1)" in f for f in files):
        files = [f for f in files if not f.endswith("(M).dxf")]  # (M) duplicates M1/M2 on 23 / 26
    V = []
    for f in files:
        doc = ezdxf.readfile(f)
        ms = doc.modelspace()
        for v in views(doc):
            if "3DVIEW" in v["name"] or "DETAIL" in v["name"]:
                continue
            vis = segs(ms, v["box"])
            sg = vis + segs(ms, v["box"], "A-WALL-HDLN")  # hidden edges close outlines (e.g. behind a corbel)
            if len(sg) < 3:
                continue
            # the closed outline must span the linework; if a wider gap (> 2 x gap) breaks it, retry wider, then fall back to the bbox
            if not vis:
                continue
            # isometric 3D views (unlabelled ones too): mostly non-orthogonal lines
            tot = obl = 0.0
            for q in vis:
                for (ax, ay), (bx_, by_) in zip(q[:-1], q[1:]):
                    L = math.hypot(bx_ - ax, by_ - ay)
                    tot += L
                    if min(abs(bx_ - ax), abs(by_ - ay)) > 0.02 * L:
                        obl += L
            if tot and obl / tot > 0.3:
                DROP.append((os.path.basename(f), v["name"], f"isometric {obl / tot:.2f}"))
                continue
            rx0 = min(p[0] for q in vis for p in q); rx1 = max(p[0] for q in vis for p in q)
            ry0 = min(p[1] for q in vis for p in q); ry1 = max(p[1] for q in vis for p in q)
            poly = None
            for gap in (6.0, 15.0, 30.0):
                poly, org = outline(sg, gap)
                if poly is not None and poly.bounds[2] > rx1 - rx0 - 20 and poly.bounds[3] > ry1 - ry0 - 20:
                    break
                poly = None
            if poly is None:
                DROP.append((os.path.basename(f), v["name"], "outline never closes"))
                continue  # outline never closes (partial detail views): don't guess
            x0, y0, x1, y1 = poly.bounds
            V.append(dict(sheet=os.path.basename(f), name=v["name"], box=v["box"], org=org, poly=poly, w=x1 - x0, h=y1 - y0, ms=ms))
    if not V:
        return None
    named = [v for v in V if "ELEVATION" in v["name"] or "SECTION" in v["name"]] or V
    H = max(v["h"] for v in named)
    W = max(v["w"] for v in V if 0.5 * H < v["h"] < H + 30)  # PW-GF-01's elevation is unlabelled
    V = [v for v in V if v["h"] < H + 30 and v["w"] < W + 30]  # unlabelled 3D/detail views larger than the element
    elev = [v for v in V if abs(v["h"] - H) < 60 and v["w"] > 0.8 * W]
    side = [v for v in V if v["h"] > 0.4 * H and v["w"] < 500]
    plan = [v for v in V if v["h"] < 500 and v["w"] > 0.8 * W]
    return dict(H=H, W=W, elev=elev, side=side, plan=plan)


def corbels(ev, sv):
    """M_Rectangular Corbel blocks: X/Y from the elevation instance, Z from the side-view instance at the same Y."""
    out = []

    def inst(v):
        bx = v["box"]
        r = []
        for e in v["ms"].query("INSERT"):
            if "Corbel" not in e.dxf.name:
                continue
            b = bbox.extents(e.virtual_entities())
            c = b.center
            if bx[0] <= c.x <= bx[2] and bx[1] <= c.y <= bx[3]:
                r.append((b.extmin.x - v["org"][0], b.extmin.y - v["org"][1], b.extmax.x - v["org"][0], b.extmax.y - v["org"][1], id(v)))
        return r
    def lines(v):  # corbels drawn as S-BEAM linework (PW-GF-01) instead of a block
        sg = segs(v["ms"], v["box"], "S-BEAM")
        if not sg:
            return []
        ox, oy = v["org"]
        u = unary_union([LineString(q).buffer(3, join_style=2, cap_style=3) for q in sg if len(q) > 1])
        r = []
        for g in getattr(u, "geoms", [u]):
            sh = Polygon(g.exterior).buffer(-3, join_style=2)
            if not sh.is_empty and sh.area > 2000:
                x0, y0, x1, y1 = sh.bounds
                r.append((x0 - ox, y0 - oy, x1 - ox, y1 - oy, id(v)))
        return r
    E = inst(ev) or lines(ev)
    S = [s for v in sv for s in (inst(v) or lines(v))]
    for x0, y0, x1, y1, _ in E:
        m = [s for s in S if abs(s[1] - y0) < 2 and abs(s[3] - y1) < 2]
        if m:
            out.append(dict(x0=x0, x1=x1, y0=y0, y1=y1, z0=m[0][0], z1=m[0][2], view=m[0][4]))
        else:
            out.append(dict(x0=x0, x1=x1, y0=y0, y1=y1, z0=None, z1=None))
    return out


def tubes(ev):
    """dowel tubes: pairs of hidden vertical lines 50-60 apart in the elevation, starting at the bottom, ~1 m long"""
    bx, (x0, y0) = ev["box"], ev["org"]
    vl = []
    for e in ev["ms"].query('LINE[layer=="A-WALL-HDLN"]'):
        s, t = e.dxf.start, e.dxf.end
        if bx[0] <= s.x <= bx[2] and bx[1] <= s.y <= bx[3] and abs(s.x - t.x) < 0.05:
            ya, yb = sorted((s.y - y0, t.y - y0))
            if ya < 40 and 800 < yb < 1300:
                vl.append((s.x - x0, ya, yb))
    vl.sort()
    out, used = [], set()
    for i, a in enumerate(vl):
        for j, b in enumerate(vl):
            if j > i and i not in used and j not in used and 45 < b[0] - a[0] < 65 and abs(a[2] - b[2]) < 2:
                x = (a[0] + b[0]) / 2
                if all(abs(x - o["x"]) > 5 for o in out):  # Revit often draws the hidden edge twice
                    out.append(dict(x=x, d=round(b[0] - a[0]), y0=max(a[1], b[1]), y1=a[2]))
                used |= {i, j}
    return out


def intervals(poly, coord, axis):
    """intervals of the polygon along the other axis at a fixed coordinate (axis=1: horizontal line y=coord)"""
    x0, y0, x1, y1 = poly.bounds
    ln = LineString([(x0 - 1, coord), (x1 + 1, coord)]) if axis == 1 else LineString([(coord, y0 - 1), (coord, y1 + 1)])
    g = poly.intersection(ln)
    parts = getattr(g, "geoms", [g])
    out = []
    for p in parts:
        if p.is_empty or p.geom_type != "LineString":
            continue
        cs = [c[0] if axis == 1 else c[1] for c in p.coords]
        out.append((min(cs), max(cs)))
    return sorted(out)


def build(key, target_kg=None):
    C = collect(key)
    if not C or not C["elev"] or not C["plan"]:
        return dict(key=key, ok=False, why="no elevation / plan section found")
    ev = max(C["elev"], key=lambda v: v["poly"].area)
    P = max(C["plan"], key=lambda v: v["poly"].area)
    E, PP = ev["poly"], P["poly"]
    H, T = E.bounds[3], PP.bounds[3]
    # side views, registered to the elevation by model Y (Revit keeps the height coordinate across vertical views)
    sides = []
    for v in C["side"]:
        if v["h"] < 0.3 * H:
            continue
        yo = v["org"][1] - ev["org"][1]
        if not (-5 <= yo <= H - v["h"] + 5):
            yo = 0.0
        sides.append(dict(v=v, yo=yo))
    # plan columns: between plan-vertex X breakpoints the Z-extent is constant; each column takes the side profile
    # whose width matches its depth (a 400 thickened part and the 200 wall have different side sections)
    xs = sorted({0.0, round(PP.bounds[2], 1)} | {round(c[0], 1) for c in PP.exterior.coords})
    groups, ZLO = [], {}
    for a, b in zip(xs[:-1], xs[1:]):
        if b - a < 0.5:
            continue
        zi = intervals(PP, (a + b) / 2, 0)
        if not zi:
            continue
        zlo, zhi = zi[0][0], zi[-1][1]
        m = [sd for sd in sides if abs(sd["v"]["w"] - (zhi - zlo)) < 15]
        S = None
        if m:
            sd = max(m, key=lambda q: q["v"]["poly"].area)
            from shapely.affinity import translate
            S = translate(sd["v"]["poly"], zlo, sd["yo"])
        if m:
            ZLO[id(sd["v"])] = zlo
        if groups and groups[-1]["S"] is S and groups[-1]["b"] == a:
            groups[-1]["b"] = b
        else:
            groups.append(dict(a=a, b=b, S=S, side=f'{sd["v"]["sheet"]}:{sd["v"]["name"]}' if m else None))

    def section(y, g):
        xi = [(max(p, g["a"]), min(q, g["b"])) for p, q in intervals(E, y, 1) if min(q, g["b"]) > max(p, g["a"])]
        zi = intervals(g["S"], y, 1) if g["S"] is not None else [(-1e4, 1e4)]
        if not xi or not zi:
            return None
        clip = unary_union([box(p, c, q, d) for p, q in xi for c, d in zi])
        return PP.intersection(clip)
    vol, dy = 0.0, 2.5
    solids = []
    for g in groups:
        y = dy / 2
        while y < H:
            sct = section(y, g)
            if sct is not None:
                vol += sct.area * dy
            y += dy
        ys = {round(c[1], 1) for c in E.exterior.coords} | ({round(c[1], 1) for c in g["S"].exterior.coords} if g["S"] is not None else set())
        ys = sorted(y for y in ys if 0 <= y <= H)
        for a, b in zip(ys[:-1], ys[1:]):
            if b - a < 0.5:
                continue
            sct = section((a + b) / 2, g)
            if sct is None or sct.is_empty:
                continue
            for q in getattr(sct, "geoms", [sct]):
                if q.geom_type == "Polygon" and q.area > 1:
                    solids.append(dict(poly=[(round(x, 1), round(z, 1)) for x, z in list(q.exterior.coords)[:-1]], y0=a, y1=b))
    cb = corbels(ev, C["side"])
    for c in cb:
        if c["z0"] is not None:  # side-view Z is relative to that view's own zero: shift by the plan column it was matched to
            dz = ZLO.get(c.pop("view"), 0.0)
            c["z0"] += dz
            c["z1"] += dz
            vol += (c["x1"] - c["x0"]) * (c["y1"] - c["y0"]) * (c["z1"] - c["z0"])
            solids.append(dict(poly=[(c["x0"], c["z0"]), (c["x1"], c["z0"]), (c["x1"], c["z1"]), (c["x0"], c["z1"])], y0=c["y0"], y1=c["y1"]))
    tb = tubes(ev)
    for t in tb:  # tube Z: middle of the plan section at that X (no section shows it generally)
        zi = intervals(PP, t["x"], 0)
        t["z"] = (zi[0][0] + zi[-1][1]) / 2 if zi else T / 2
        vol -= math.pi / 4 * t["d"] ** 2 * (t["y1"] - t["y0"])
    res = dict(key=key, ok=True, W=round(E.bounds[2], 1), H=round(H, 1), T=round(T, 1),
               views=dict(elev=f'{ev["sheet"]}:{ev["name"]}', plan=f'{P["sheet"]}:{P["name"]}', side=sorted({g["side"] or "-" for g in groups})),
               columns=[(g["a"], g["b"], g["side"]) for g in groups],
               plan=[(round(x, 1), round(z, 1)) for x, z in list(PP.exterior.coords)[:-1]],
               corbels=cb, tubes=tb, vol=vol / 1e9, solids=solids)
    if target_kg:
        res["target"] = target_kg / 2500
        res["resid"] = res["vol"] - res["target"]
    return res


def targets():
    import csv
    t = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "..", "library", "INDEX.csv"))):
        if r["weight_kg"]:
            t[r["project"][:2] + "_" + r["element"]] = float(r["weight_kg"])
    return t


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    T = targets()
    for key in sys.argv[1:]:
        r = build(key, T.get(key))
        json.dump(r, open(os.path.join(OUT, f"{key}.concrete.json"), "w"))  # failures too, so no stale result survives
        if not r["ok"]:
            print(f"{key:14s} ❌ {r['why']}")
            continue
        tgt = f"target {r['target']:.4f}  resid {r['resid']:+.4f} m³ ({100 * r['resid'] / r['target']:+.2f} %)" if "target" in r else "no target"
        print(f"{key:14s} {r['W']:6.0f}×{r['H']:5.0f}×{r['T']:3.0f}  corbels {len(r['corbels'])} tubes {len(r['tubes'])}  vol {r['vol']:.4f}  {tgt}   [{r['views']['plan']} | {r['views']['side']}]")
