"""Step 11: ONE self-contained 3D viewer (three.js) for ALL elements, with an element picker.

usage: python3 viewer.py            -> writes out/viewer.html
Data, all in out/model/ (one folder):
  <KEY>.bars3d.json / .clashes.json  rebar elements (build3d.py, clash.py); concrete, inserts, cameras from el_*.py VIEWER
  <KEY>.concrete.json                every other element: automatic concrete (concrete_auto.py), no rebar yet
Frame: X across, Y up, Z thickness (Z0 = erection face). URL: viewer.html?el=01_PW-GF-02&view=iso[&clash]
"""
import glob
import importlib
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def simplify(pts, tol=0.05):
    """drop points that are collinear with their neighbours (straight runs -> 2 points)."""
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = out[-1], pts[i], pts[i + 1]
        ab = [b[k] - a[k] for k in range(3)]
        bc = [c[k] - b[k] for k in range(3)]
        cr = [ab[1] * bc[2] - ab[2] * bc[1], ab[2] * bc[0] - ab[0] * bc[2], ab[0] * bc[1] - ab[1] * bc[0]]
        if math.sqrt(sum(v * v for v in cr)) / (math.sqrt(sum(v * v for v in ab)) * math.sqrt(sum(v * v for v in bc)) + 1e-9) > 1e-3:
            out.append(b)
    out.append(pts[-1])
    return out


PROJ = {"01": "MF Factory", "02": "Apollo", "03": "PW-01 (old job)"}
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MODEL = os.path.join(ROOT, "out", "model")


def bbs_rows(key):
    f = os.path.join(ROOT, "out", "bbs", f"{key}.json")
    if not os.path.exists(f):
        return None, 0
    rows, n = {}, 0
    for t in json.load(open(f))["tables"]:
        for r in t["rows"]:
            if "Schedule Mark" in r:
                rows[r["Schedule Mark"]] = {k: v for k, v in r.items() if v not in ("0 mm",)}
                n += int(r["Quantity"])
    return rows, n


def auto_views(W, H, T):
    d = 1.9 * max(W, H)  # 35° FOV: the whole height fits with a margin
    c = [round(W / 2), round(H / 2), round(-T / 2)]
    return dict(iso=["3D", [round(W / 2 - 0.45 * d), round(H / 2 + 0.3 * d), round(0.84 * d)], c],
                front=["Elevation", [c[0], c[1], round(d)], c],
                side=["Side", [round(-d), c[1], c[2]], c],
                top=["Plan (top)", [c[0], round(H + 4.5 * max(W, T)), c[2]], [c[0], round(H), c[2]]])


def rebar_element(E):
    key = E.KEY
    rows, nbbs = bbs_rows(key)
    bars = json.load(open(f"{MODEL}/{key}.bars3d.json"))
    tally = open(f"{MODEL}/{key}.step8_check.txt").read()
    ok = "ALL MARKS PASS" in tally
    geo = re.search(r"GEOMETRY FINDINGS.*\): (.*)", tally).group(1)
    V = E.VIEWER
    clashes = []
    for b in bars:  # one marker per bar whose surface enters a dowel tube (the element's own test, as in step 8)
        hit = [p for p in b["pts"] if E.in_tube(p, b["dia"])]
        if hit:
            clashes.append(dict(t=f"{b['mark']} x dowel tube", p=hit[len(hit) // 2]))
    f = f"{MODEL}/{key}.clashes.json"
    if os.path.exists(f):  # bar-to-bar / bar-to-anchor, real ones only (> 3 mm); same-mark pairs are laps, not clashes
        for r in json.load(open(f)):
            if r["overlap"] > 3 and r["ma"] != r["mb"]:
                clashes.append(dict(t=f"{r['ma']} x {r['mb']} ({r['overlap']} mm)", p=r["at"]))
    return dict(key=key, title=E.TITLE, kind="rebar", rows=rows, nbbs=nbbs, concrete=V["concrete"] + " (hand, verified)",
                status=("rebar ✅ BBS tally" if ok else "rebar ❌ BBS tally") + (f" · ⚠️ {len(geo.split())} marks" if geo != "none" else ""),
                findings=geo,
                bars=[dict(m=b["mark"], d=b["dia"], L=b["L"], p=simplify(b["pts"])) for b in bars],
                solids=V["solids"], lines=V["lines"], boxes=V["boxes"], discs=V["discs"], tubes=V["tubes"],
                anchors=V["anchors"], plates=V["plates"], views=V["views"], clashes=clashes)


def concrete_element(key, has_r):
    rows, nbbs = bbs_rows(key)
    f = f"{MODEL}/{key}.concrete.json"
    why = ("R sheet + BBS, rebar not built yet" if rows else "R sheet, BBS not parsed yet") if has_r else "no R sheet (mould drawings only)"
    base = dict(key=key, title=key[3:], kind="concrete", rows={}, nbbs=nbbs, bars=[], lines=[], boxes=[], discs=[],
                anchors=[], plates=[], clashes=[], why=why)
    if not os.path.exists(f) or not json.load(open(f)).get("ok"):
        return dict(base, kind="none", concrete="not built", status="❌ concrete views not recognised", solids=[], tubes=[],
                    views=auto_views(1000, 3000, 200))
    c = json.load(open(f))
    pct = 100 * c["resid"] / c["target"]
    tubes = [dict(x=round(t["x"], 1), z=round(t["z"], 1), r=t["d"] / 2, y0=round(t["y0"], 1), y1=round(t["y1"], 1)) for t in c["tubes"]]
    flag = "✅" if -1.0 <= pct <= 1.6 else "⚠️"
    return dict(base, concrete=f"{c['vol']:.3f} m³ auto vs {c['target']:.3f} schedule ({pct:+.2f} %)",
                status=f"concrete {flag} {pct:+.1f} %", solids=c["solids"], tubes=tubes, views=auto_views(c["W"], c["H"], c["T"]))


def main():
    els = {}
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "el_*.py"))):
        E = importlib.import_module(os.path.basename(f)[:-3])
        if hasattr(E, "KEY") and os.path.exists(f"{MODEL}/{E.KEY}.bars3d.json"):
            els[E.KEY] = E
    keys = sorted({re.sub(r"\(.*", "", os.path.basename(f)) for f in glob.glob(os.path.join(ROOT, "out", "dxf", "*.dxf"))})
    ALL = {}
    for k in keys:
        has_r = bool(glob.glob(os.path.join(ROOT, "out", "dxf", f"{glob.escape(k)}(R*).dxf")))
        D = rebar_element(els[k]) if k in els else concrete_element(k, has_r)
        D["project"] = PROJ.get(k[:2], k[:2])
        ALL[k] = D
    html = TEMPLATE.replace("__DATA__", json.dumps(ALL, separators=(",", ":"), ensure_ascii=False))
    out = os.path.join(ROOT, "out", "viewer.html")
    open(out, "w").write(html)
    nb = sum(len(D["bars"]) for D in ALL.values())
    print(f"wrote {out} ({len(html) / 1e6:.2f} MB): {len(ALL)} elements, "
          f"{sum(D['kind'] == 'rebar' for D in ALL.values())} with rebar ({nb} bars), "
          f"{sum(D['kind'] == 'concrete' for D in ALL.values())} concrete only, {sum(D['kind'] == 'none' for D in ALL.values())} not built")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>VME precast · 3D models</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{color-scheme:dark;--bg:#121315;--ink:#e6e4df;--mute:#8d8b86;--line:#2e3034;--panel:#1b1d20f2;--soft:#23262a;--hov:#2a2d32;--sel:#33373d}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--bg);color:var(--ink);font:13px/1.4 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}
#c{position:fixed;inset:0}
.panel{position:fixed;background:var(--panel);border:1px solid var(--line);border-radius:10px;box-shadow:0 4px 18px #00000066}
#side{top:12px;left:12px;width:330px;max-height:calc(100% - 24px);overflow:auto;padding:14px}
h1{font-size:15px;margin:0 0 2px}.sub{color:var(--mute);margin:0 0 10px;font-size:12px}
select{width:100%;font:inherit;font-size:13px;color:var(--ink);background:var(--soft);border:1px solid var(--line);border-radius:6px;padding:6px 8px;margin:0 0 10px}
.tot{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;padding:8px 10px;background:var(--soft);border-radius:8px;margin-bottom:12px;font-variant-numeric:tabular-nums}
.tot b{text-align:right;font-weight:600}.ok{color:#5fc27e}.warn{color:#ff6b5e}.amb{color:#f1b04c}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
td,th{padding:3px 4px;text-align:right;white-space:nowrap}th{color:var(--mute);font-weight:500;font-size:11px;border-bottom:1px solid var(--line)}
td:first-child,th:first-child{text-align:left}
tr.m{cursor:pointer}tr.m:hover{background:var(--hov)}tr.m.off{opacity:.35}
.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}
.row{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0 0}
button{font:inherit;font-size:12px;border:1px solid var(--line);background:var(--soft);border-radius:6px;padding:4px 8px;cursor:pointer;color:var(--ink)}
button:hover{background:var(--hov)}button.on{background:var(--ink);color:var(--bg);border-color:var(--ink)}
label{display:flex;align-items:center;gap:6px;margin-top:10px;color:var(--mute)}
.note{color:var(--mute);font-size:12px;padding:8px 10px;border:1px dashed var(--line);border-radius:8px}
#info{right:12px;top:12px;width:270px;padding:12px 14px;display:none}
#info h2{font-size:14px;margin:0 0 6px}#info dl{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;margin:0;font-variant-numeric:tabular-nums}#info dt{color:var(--mute)}#info dd{margin:0;text-align:right}
#hint{position:fixed;bottom:12px;right:12px;color:var(--mute);font-size:11px}
</style>
<script type="importmap">{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}</script>
</head><body>
<canvas id="c"></canvas>
<div id="side" class="panel">
  <h1>VME precast · 3D models</h1><p class="sub">Rebuilt from the R / M / S drawings · checked against the company BBS and weight schedule</p>
  <select id="el"></select>
  <div class="tot" id="tot"></div>
  <div id="marks"></div>
  <div class="row" id="views"></div>
  <label>Concrete <input type="range" id="op" min="0" max="0.8" step="0.05" value="0.18"></label>
  <label><input type="checkbox" id="ins" checked> Anchors, tubes, pockets</label>
</div>
<div id="info" class="panel"></div>
<div id="hint">drag rotate · right-drag pan · scroll zoom · click a bar</div>
<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const ALL=__DATA__;
// Drawing frame (X right, Y up, Z away from the elevation viewer) is LEFT-handed; three.js is right-handed.
// Flip Z once per element so the model is not a mirror image. Displayed coordinates are flipped back (drawing frame).
const F=z=>-z;
function flip(D){if(D._f)return;D._f=1;
  D.bars.forEach(b=>b.p.forEach(q=>q[2]=F(q[2])));D.solids.forEach(s=>s.poly=s.poly.map(([x,z])=>[x,F(z)]));
  D.lines.forEach(l=>l.forEach(q=>q[2]=F(q[2])));D.boxes.forEach(b=>b.c[2]=F(b.c[2]));D.plates.forEach(b=>{b.z2=b.c[2];b.c[2]=F(b.c[2]);});D.discs.forEach(d=>{d.z2=d.z;d.z=F(d.z);});
  D.tubes.forEach(t=>t.z=F(t.z));D.anchors.forEach(a=>{a.z2=a.z;a.z=F(a.z);a.dir[2]=F(a.dir[2]);});D.clashes.forEach(c=>c.p[2]=F(c.p[2]));}
const PAL=['#4e79a7','#59a14f','#f28e2b','#e15759','#76b7b2','#edc948','#b07aa1','#ff9da7','#9c755f','#8cd17d','#d37295','#86bcb6','#f1ce63','#7a4ea7','#2f8f9d','#c9c9c9','#b6992d','#d4a6c8'];
const FIX={C1:'#d4a6c8',C2:'#86bcb6',I1:'#f1ce63',A:'#4e79a7',A1:'#76b7b2',B:'#59a14f',B1:'#8cd17d',C:'#b6992d',D:'#f28e2b',E:'#e15759',E1:'#ff9d9a',F:'#9c755f',G:'#7a4ea7',H:'#b07aa1',I:'#d37295',J:'#e8a33d',K:'#2f8f9d',L:'#c9c9c9'};
const col=(m,i)=>FIX[m]||PAL[i%PAL.length];
const UNIT=d=>Math.PI/4*(d/1000)**2*7860;
const canvas=document.getElementById('c');
const R=new THREE.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(devicePixelRatio);
const S=new THREE.Scene();S.background=new THREE.Color('#121315');
const cam=new THREE.PerspectiveCamera(35,1,10,200000);
const ctl=new OrbitControls(cam,canvas);ctl.enableDamping=true;
S.add(new THREE.HemisphereLight(0xffffff,0x3a3936,1.25));const dl=new THREE.DirectionalLight(0xffffff,1.4);dl.position.set(-3000,8000,-6000);S.add(dl);
const dl2=new THREE.DirectionalLight(0xffffff,.5);dl2.position.set(4000,2000,6000);S.add(dl2);
const cmat=new THREE.MeshStandardMaterial({color:'#8e8a80',transparent:true,opacity:.18,depthWrite:false,side:THREE.DoubleSide,roughness:.9});
const emat=new THREE.LineBasicMaterial({color:'#a9a59b',transparent:true,opacity:.6});
const gl=new THREE.LineBasicMaterial({color:'#a9a59b'});
const vmat=new THREE.MeshStandardMaterial({color:'#6f9fe6',transparent:true,opacity:.4,depthWrite:false});
const pmat=new THREE.MeshStandardMaterial({color:'#a19d94',transparent:true,opacity:.45,depthWrite:false});
const amat=new THREE.MeshStandardMaterial({color:'#c9a227',metalness:.6,roughness:.3});
const kmat=new THREE.MeshBasicMaterial({color:'#ff4d4d',wireframe:true});
const himat=new THREE.MeshStandardMaterial({color:'#ffcc00',emissive:'#806000'});
function prism(poly,y0,y1){ // poly in (X,Z), extruded along +Y
  const sh=new THREE.Shape(poly.map(([x,z])=>new THREE.Vector2(x,-z)));
  const g=new THREE.ExtrudeGeometry(sh,{depth:y1-y0,bevelEnabled:false});
  g.rotateX(-Math.PI/2);g.translate(0,y0,0);return g;}

// ---- element picker (grouped by project)
const sel=document.getElementById('el');const byP={};
for(const[k,D]of Object.entries(ALL))(byP[D.project]=byP[D.project]||[]).push(k);
for(const[p,ks]of Object.entries(byP)){const g=document.createElement('optgroup');g.label=p;
  for(const k of ks){const o=document.createElement('option');o.value=k;o.textContent=`${ALL[k].title} — ${ALL[k].status}`;o.disabled=ALL[k].kind==='none';g.appendChild(o);}
  sel.appendChild(g);}

let D,root,groups,mats,barMeshes,ins,clash,conc,V,hi=null;
function build(key){
  if(root){S.remove(root);root.traverse(o=>{if(o.geometry)o.geometry.dispose();});}
  for(const m in mats||{})mats[m].dispose();
  D=ALL[key];flip(D);root=new THREE.Group();S.add(root);groups={};mats={};barMeshes=[];hi=null;
  document.getElementById('info').style.display='none';
  // bars
  Object.keys(D.rows).forEach((m,i)=>{groups[m]=new THREE.Group();root.add(groups[m]);mats[m]=new THREE.MeshStandardMaterial({color:col(m,i),roughness:.55,metalness:.2});});
  D.bars.forEach((b,i)=>{
    const path=new THREE.CurvePath();
    for(let k=0;k<b.p.length-1;k++)path.add(new THREE.LineCurve3(new THREE.Vector3(...b.p[k]),new THREE.Vector3(...b.p[k+1])));
    const mesh=new THREE.Mesh(new THREE.TubeGeometry(path,Math.max(1,b.p.length-1),b.d/2,16,false),mats[b.m]);mesh.userData={i,...b};groups[b.m].add(mesh);barMeshes.push(mesh);});
  // concrete
  conc=new THREE.Group();root.add(conc);conc.visible=cmat.opacity>0;
  for(const s of D.solids){const g=prism(s.poly,s.y0,s.y1);conc.add(new THREE.Mesh(g,cmat));conc.add(new THREE.LineSegments(new THREE.EdgesGeometry(g,20),emat));}
  for(const l of D.lines)conc.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(l.map(q=>new THREE.Vector3(...q))),gl));
  // inserts
  ins=new THREE.Group();root.add(ins);ins.visible=document.getElementById('ins').checked;
  for(const t of D.tubes){const m=new THREE.Mesh(new THREE.CylinderGeometry(t.r,t.r,t.y1-t.y0,24,1,true),vmat);m.position.set(t.x,(t.y0+t.y1)/2,t.z);m.userData={info:{title:'Dowel tube',rows:{'Ø':2*t.r,'Y':t.y0+' → '+t.y1,'X':t.x,'Z':F(t.z)}}};ins.add(m);}
  for(const b of D.boxes){const m=new THREE.Mesh(new THREE.BoxGeometry(...b.s),pmat);m.position.set(...b.c);m.userData={info:{title:'Shear-key pocket',rows:{size:b.s.join(' × ')+' mm'}}};ins.add(m);}
  for(const d of D.discs){const g=new THREE.CylinderGeometry(d.r,d.r,d.h,48);g.rotateX(Math.PI/2);const m=new THREE.Mesh(g,pmat);m.position.set(d.x,d.y,d.z);m.userData={info:{title:'MF-face recess',rows:{'Ø':2*d.r,depth:d.h,X:d.x,Y:d.y}}};ins.add(m);}
  for(const b of D.plates){const m=new THREE.Mesh(new THREE.BoxGeometry(...b.s),amat);m.position.set(...b.c);m.userData={info:{title:b.n.split(' ')[0]+' anchor plate',rows:{type:b.n.split(' ')[1],'plate':b.s.join(' × ')+' mm',X:b.c[0],'Y centre':b.c[1],'Z centre':b.z2}}};ins.add(m);}
  for(const a of D.anchors){const m=new THREE.Mesh(new THREE.CylinderGeometry(7,7,a.L,12),amat);const dir=new THREE.Vector3(...a.dir);
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),dir);m.position.set(a.x,a.y,a.z).addScaledVector(dir,a.L/2);m.userData={info:{title:a.n.split(' ')[0]+' anchor',rows:{type:a.n.split(' ')[1],X:a.x,Y:a.y,Z:a.z2}}};ins.add(m);}
  // clashes
  clash=new THREE.Group();root.add(clash);clash.visible=false;
  for(const c of D.clashes){const m=new THREE.Mesh(new THREE.SphereGeometry(30,12,8),kmat);m.position.set(...c.p);m.userData={info:{title:'Clash',rows:{what:c.t,'X, Y, Z':[c.p[0],c.p[1],F(c.p[2])].map(v=>Math.round(v)).join(', ')}}};clash.add(m);}
  panel();views();
}

function panel(){
  const mk=document.getElementById('marks');let totL=0,totKg=0,tot3=0,n=0,h='';
  if(D.bars.length){
    h='<table><thead><tr><th>Mark</th><th>Bar</th><th>Qty</th><th>BBS L</th><th>3D L</th><th>kg</th></tr></thead><tbody>';
    Object.entries(D.rows).forEach(([m,r],i)=>{
      const bs=D.bars.filter(b=>b.m===m),d=parseInt(r['Bar Diameter']),Lb=parseInt(r['Bar Length']),q=parseInt(r.Quantity);
      const L3=Math.max(...bs.map(b=>b.L));totL+=Lb*q;totKg+=q*Lb/1000*UNIT(d);n+=bs.length;tot3+=bs.reduce((s,b)=>s+b.L,0)/1000*UNIT(d);
      h+=`<tr class="m" data-m="${m}"><td><span class="sw" style="background:${col(m,i)}"></span>${m}</td><td>T${d}</td><td>${bs.length}/${q}</td><td>${Lb}</td><td class="${Lb-25<L3&&L3<=Lb?'ok':'warn'}">${L3.toFixed(0)}</td><td>${parseFloat(r.Weight).toFixed(2)}</td></tr>`;});
    h+='</tbody></table><div class="row"><button id="all">All</button><button id="none">None</button><button id="clash">Clashes ('+D.clashes.length+')</button></div>';
  }else h=`<div class="note">Rebar: ${D.why}.${D.nbbs?` BBS lists ${D.nbbs} bars.`:''}</div>`;
  mk.innerHTML=h;
  const cls=D.status.includes('❌')?'warn':D.status.includes('⚠️')?'amb':'ok';
  document.getElementById('tot').innerHTML=`<span>Element</span><b>${D.title} · ${D.project}</b><span>Status</span><b class="${cls}">${D.status}</b>`+
    (D.bars.length?`<span>Bars</span><b>${n} / ${D.nbbs}</b><span>BBS length</span><b>${totL.toLocaleString()} mm</b><span>Weight (BBS)</span><b class="ok">${totKg.toFixed(2)} kg</b><span>Weight (3D)</span><b>${tot3.toFixed(2)} kg</b>`:'')+
    (D.findings&&D.findings!=='none'?`<span>Geometry ⚠️</span><b class="amb" title="bar outside the concrete, cover < 0, in a tube or pocket (drawn positions)">${D.findings}</b>`:'')+
    `<span>Concrete</span><b>${D.concrete}</b>`;
  if(!D.bars.length)return;
  mk.querySelectorAll('tr.m').forEach(tr=>{const m=tr.dataset.m;
    tr.onclick=e=>{if(e.shiftKey){selectMark(m);return;}groups[m].visible=!groups[m].visible;tr.classList.toggle('off',!groups[m].visible);};
    tr.ondblclick=()=>{for(const k in groups){groups[k].visible=k===m;mk.querySelector(`tr[data-m="${k}"]`).classList.toggle('off',k!==m);}};});
  const setAll=v=>{for(const k in groups){groups[k].visible=v;mk.querySelector(`tr[data-m="${k}"]`).classList.toggle('off',!v);}};
  document.getElementById('all').onclick=()=>setAll(true);document.getElementById('none').onclick=()=>setAll(false);
  document.getElementById('clash').onclick=e=>{clash.visible=!clash.visible;e.target.classList.toggle('on',clash.visible);};
}
document.getElementById('op').oninput=e=>{cmat.opacity=+e.target.value;conc.visible=+e.target.value>0;};
document.getElementById('ins').onchange=e=>ins.visible=e.target.checked;

// ---- picking
const info=document.getElementById('info'),ray=new THREE.Raycaster(),mp=new THREE.Vector2();
function showInfo(title,rows){info.style.display='block';info.innerHTML=`<h2>${title}</h2><dl>${Object.entries(rows).map(([k,v])=>`<dt>${k}</dt><dd>${v}</dd>`).join('')}</dl>`;}
function selectMark(m){const r=D.rows[m];showInfo('Mark '+m,Object.fromEntries(Object.entries(r).filter(([k])=>k!=='Schedule Mark')));}
let down=null;canvas.addEventListener('pointerdown',e=>down=[e.clientX,e.clientY]);
canvas.addEventListener('pointerup',e=>{if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>4)return;
  mp.set(e.clientX/innerWidth*2-1,-e.clientY/innerHeight*2+1);ray.setFromCamera(mp,cam);
  const objs=[...barMeshes.filter(m=>m.parent.visible),...(ins.visible?ins.children:[]),...(clash.visible?clash.children:[])];
  const h=ray.intersectObjects(objs,false)[0];if(hi){hi.material=mats[hi.userData.m];hi=null;}
  if(!h){info.style.display='none';return;}const o=h.object;
  if(o.userData.info){showInfo(o.userData.info.title,o.userData.info.rows);return;}
  hi=o;o.material=himat;const r=D.rows[o.userData.m],p=o.userData.p;
  showInfo(`Bar ${o.userData.m} · #${o.userData.i}`,{Shape:r.Shape,'Ø':r['Bar Diameter'],'BBS length':r['Bar Length'],'3D centre-line':o.userData.L.toFixed(1)+' mm',
    'Check':(parseInt(r['Bar Length'])-25<o.userData.L&&o.userData.L<=parseInt(r['Bar Length']))?'<span class="ok">within 25 mm ✓</span>':'<span class="warn">out of band</span>',
    'Mark qty':r.Quantity,'Mark weight':r.Weight,'Start (X,Y,Z)':[p[0][0],p[0][1],F(p[0][2])].map(v=>Math.round(v)).join(', '),'End (X,Y,Z)':(q=>[q[0],q[1],F(q[2])])(p[p.length-1]).map(v=>Math.round(v)).join(', ')});});

// ---- views
function views(){V={};const vb=document.getElementById('views');vb.innerHTML='';
  for(const[k,[label,p,t]]of Object.entries(D.views)){V[k]=[p,new THREE.Vector3(...t)];const b=document.createElement('button');b.className='view';b.dataset.v=k;b.textContent=label;b.onclick=()=>go(k);vb.appendChild(b);}}
function go(v){const[p,t]=V[v];cam.position.set(...p);ctl.target.copy(t);cam.up.set(0,1,0);if(v==='top')cam.up.set(0,0,-1);ctl.update();
  document.querySelectorAll('.view').forEach(b=>b.classList.toggle('on',b.dataset.v===v));}
const q=new URLSearchParams(location.search);
function pick(k,v){sel.value=k;build(k);go(v&&V[v]?v:'iso');const u=new URL(location);u.searchParams.set('el',k);history.replaceState(null,'',u);}
sel.onchange=()=>pick(sel.value);
pick(ALL[q.get('el')]&&ALL[q.get('el')].kind!=='none'?q.get('el'):Object.keys(ALL).find(k=>ALL[k].kind==='rebar'),q.get('view'));
if(q.has('clash'))clash.visible=true;
function size(){R.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;const off=innerWidth>900?-170:0;cam.setViewOffset(innerWidth,innerHeight,off,0,innerWidth,innerHeight);cam.updateProjectionMatrix();}addEventListener('resize',size);size();
(function loop(){ctl.update();R.render(S,cam);requestAnimationFrame(loop);})();
</script></body></html>
"""

if __name__ == "__main__":
    main()
