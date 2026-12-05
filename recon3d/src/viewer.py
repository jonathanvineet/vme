"""Step 9: self-contained 3D viewer (three.js) for one element.

usage: python3 viewer.py <element e.g. PW-GF-02> <bbs.json> <out_dir>
reads <out_dir>/bars3d.json (step 8), writes <out_dir>/viewer.html
Concrete, inserts and camera views come from el_<element>.py VIEWER (frame X across, Y up, Z thickness).
"""
import importlib
import json
import math
import os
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


def main():
    E = importlib.import_module("el_" + sys.argv[1].lower().replace("-", ""))
    bbs = json.load(open(sys.argv[2]))
    out, title = sys.argv[3], E.TITLE
    rows, nbbs = {}, 0
    for t in bbs["tables"]:
        for r in t["rows"]:
            if "Schedule Mark" in r:
                rows[r["Schedule Mark"]] = {k: v for k, v in r.items() if v not in ("0 mm",)}
                nbbs += int(r["Quantity"])
    bars = json.load(open(f"{out}/bars3d.json"))
    V = E.VIEWER
    clashes = []
    for b in bars:  # one marker per bar whose surface enters a dowel tube (the element's own test, as in step 8)
        hit = [p for p in b["pts"] if E.in_tube(p, b["dia"])]
        if hit:
            p = hit[len(hit) // 2]
            clashes.append(dict(t=f"{b['mark']} x dowel tube", p=p))
    if os.path.exists(f"{out}/clashes.json"):  # bar-to-bar / bar-to-anchor clashes from clash.py, real ones only (> 3 mm)
        for r in json.load(open(f"{out}/clashes.json")):
            if r["overlap"] > 3 and r["ma"] != r["mb"]:  # same-mark pairs are laps modelled coincident (PW-GF-02 B), not clashes
                clashes.append(dict(t=f"{r['ma']} x {r['mb']} ({r['overlap']} mm)", p=r["at"]))
    data = dict(title=title, rows=rows, nbbs=nbbs, concrete=V["concrete"],
                bars=[dict(m=b["mark"], d=b["dia"], L=b["L"], p=simplify(b["pts"])) for b in bars],
                solids=V["solids"], lines=V["lines"], boxes=V["boxes"], discs=V["discs"], tubes=V["tubes"],
                anchors=V["anchors"], plates=V["plates"], views=V["views"], clashes=clashes)
    html = TEMPLATE.replace("__DATA__", json.dumps(data, separators=(",", ":"))).replace("__TITLE__", title)
    open(f"{out}/viewer.html", "w").write(html)
    print(f"wrote {out}/viewer.html ({len(html) / 1e6:.2f} MB, {len(data['bars'])} bars, {len(clashes)} clash markers)")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>__TITLE__ - 3D rebar</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{color-scheme:dark;--bg:#121315;--ink:#e6e4df;--mute:#8d8b86;--line:#2e3034;--panel:#1b1d20f2;--soft:#23262a;--hov:#2a2d32;--sel:#33373d}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--bg);color:var(--ink);font:13px/1.4 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}
#c{position:fixed;inset:0}
.panel{position:fixed;background:var(--panel);border:1px solid var(--line);border-radius:10px;box-shadow:0 4px 18px #00000066}
#side{top:12px;left:12px;width:318px;max-height:calc(100% - 24px);overflow:auto;padding:14px}
h1{font-size:15px;margin:0 0 2px}.sub{color:var(--mute);margin:0 0 12px;font-size:12px}
.tot{display:grid;grid-template-columns:1fr auto;gap:2px 10px;padding:8px 10px;background:var(--soft);border-radius:8px;margin-bottom:12px;font-variant-numeric:tabular-nums}
.tot b{text-align:right}.ok{color:#5fc27e}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
td,th{padding:3px 4px;text-align:right;white-space:nowrap}th{color:var(--mute);font-weight:500;font-size:11px;border-bottom:1px solid var(--line)}
td:first-child,th:first-child{text-align:left}
tr.m{cursor:pointer}tr.m:hover{background:var(--hov)}tr.m.off{opacity:.35}tr.m.sel{background:var(--sel)}
.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}
.row{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0 0}
button{font:inherit;font-size:12px;border:1px solid var(--line);background:var(--soft);border-radius:6px;padding:4px 8px;cursor:pointer;color:var(--ink)}
button:hover{background:var(--hov)}button.on{background:var(--ink);color:var(--bg);border-color:var(--ink)}
label{display:flex;align-items:center;gap:6px;margin-top:10px;color:var(--mute)}
#info{right:12px;top:12px;width:260px;padding:12px 14px;display:none}
#info h2{font-size:14px;margin:0 0 6px}#info dl{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;margin:0;font-variant-numeric:tabular-nums}#info dt{color:var(--mute)}#info dd{margin:0;text-align:right}
#hint{position:fixed;bottom:12px;right:12px;color:var(--mute);font-size:11px}
.warn{color:#ff6b5e}
</style>
<script type="importmap">{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}</script>
</head><body>
<canvas id="c"></canvas>
<div id="side" class="panel">
  <h1>__TITLE__</h1><p class="sub">Rebuilt from the R / M / S drawings · every bar from drawn positions</p>
  <div class="tot" id="tot"></div>
  <table id="tbl"><thead><tr><th>Mark</th><th>Bar</th><th>Qty</th><th>BBS L</th><th>3D L</th><th>kg</th></tr></thead><tbody></tbody></table>
  <div class="row"><button id="all">All</button><button id="none">None</button><button id="clash">Clashes</button></div>
  <div class="row" id="views"></div>
  <label>Concrete <input type="range" id="op" min="0" max="0.8" step="0.05" value="0.18"></label>
  <label><input type="checkbox" id="ins" checked> Anchors, tubes, pockets</label>
</div>
<div id="info" class="panel"></div>
<div id="hint">drag rotate · right-drag pan · scroll zoom · click a bar</div>
<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const D=__DATA__;
// Drawing frame (X right, Y up, Z away from the elevation viewer) is LEFT-handed; three.js is right-handed.
// Flip Z once here so the model is not a mirror image. Displayed coordinates are flipped back (drawing frame).
const F=z=>-z;
D.bars.forEach(b=>b.p.forEach(q=>q[2]=F(q[2])));D.solids.forEach(s=>s.poly=s.poly.map(([x,z])=>[x,F(z)]));
D.lines.forEach(l=>l.forEach(q=>q[2]=F(q[2])));D.boxes.forEach(b=>b.c[2]=F(b.c[2]));D.plates.forEach(b=>{b.z2=b.c[2];b.c[2]=F(b.c[2]);});D.discs.forEach(d=>{d.z2=d.z;d.z=F(d.z);});
D.tubes.forEach(t=>t.z=F(t.z));D.anchors.forEach(a=>{a.z2=a.z;a.z=F(a.z);a.dir[2]=F(a.dir[2]);});D.clashes.forEach(c=>c.p[2]=F(c.p[2]));
const COL={C1:'#d4a6c8',C2:'#86bcb6',I1:'#f1ce63',A:'#4e79a7',A1:'#76b7b2',B:'#59a14f',B1:'#8cd17d',C:'#b6992d',D:'#f28e2b',E:'#e15759',E1:'#ff9d9a',F:'#9c755f',G:'#7a4ea7',H:'#b07aa1',I:'#d37295',J:'#e8a33d',K:'#2f8f9d',L:'#c9c9c9'};
const UNIT=d=>Math.PI/4*(d/1000)**2*7860;
const canvas=document.getElementById('c');
const R=new THREE.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(devicePixelRatio);
const S=new THREE.Scene();S.background=new THREE.Color('#121315');
const cam=new THREE.PerspectiveCamera(35,1,10,100000);
const ctl=new OrbitControls(cam,canvas);ctl.enableDamping=true;
S.add(new THREE.HemisphereLight(0xffffff,0x3a3936,1.25));const dl=new THREE.DirectionalLight(0xffffff,1.4);dl.position.set(-3000,8000,-6000);S.add(dl);
const dl2=new THREE.DirectionalLight(0xffffff,.5);dl2.position.set(4000,2000,6000);S.add(dl2);

// ---- bars
const groups={},barMeshes=[];
for(const m of Object.keys(D.rows)){groups[m]=new THREE.Group();S.add(groups[m]);}
const mats={};for(const m in COL)mats[m]=new THREE.MeshStandardMaterial({color:COL[m],roughness:.55,metalness:.2});
D.bars.forEach((b,i)=>{
  const path=new THREE.CurvePath();
  for(let k=0;k<b.p.length-1;k++)path.add(new THREE.LineCurve3(new THREE.Vector3(...b.p[k]),new THREE.Vector3(...b.p[k+1])));
  const g=new THREE.TubeGeometry(path,Math.max(1,b.p.length-1),b.d/2,16,false);
  const mesh=new THREE.Mesh(g,mats[b.m]);mesh.userData={i,...b};groups[b.m].add(mesh);barMeshes.push(mesh);
});

// ---- concrete (same profile as notes/06)
const conc=new THREE.Group();S.add(conc);
const cmat=new THREE.MeshStandardMaterial({color:'#8e8a80',transparent:true,opacity:.18,depthWrite:false,side:THREE.DoubleSide,roughness:.9});
const emat=new THREE.LineBasicMaterial({color:'#a9a59b',transparent:true,opacity:.6});
function prism(poly,y0,y1){ // poly in (X,Z), extruded along +Y
  const sh=new THREE.Shape(poly.map(([x,z])=>new THREE.Vector2(x,-z)));
  const g=new THREE.ExtrudeGeometry(sh,{depth:y1-y0,bevelEnabled:false});
  g.rotateX(-Math.PI/2);g.translate(0,y0,0);return g;}
function add(g){conc.add(new THREE.Mesh(g,cmat));conc.add(new THREE.LineSegments(new THREE.EdgesGeometry(g,20),emat));}
for(const s of D.solids)add(prism(s.poly,s.y0,s.y1));
// groove etc.: drawn as lines
const gl=new THREE.LineBasicMaterial({color:'#a9a59b'});
for(const l of D.lines){const g=new THREE.BufferGeometry().setFromPoints(l.map(q=>new THREE.Vector3(...q)));conc.add(new THREE.Line(g,gl));}

// ---- inserts
const ins=new THREE.Group();S.add(ins);
const vmat=new THREE.MeshStandardMaterial({color:'#6f9fe6',transparent:true,opacity:.4,depthWrite:false});
const pmat=new THREE.MeshStandardMaterial({color:'#a19d94',transparent:true,opacity:.45,depthWrite:false});
const amat=new THREE.MeshStandardMaterial({color:'#c9a227',metalness:.6,roughness:.3});
for(const t of D.tubes){const g=new THREE.CylinderGeometry(t.r,t.r,t.y1-t.y0,24,1,true);const m=new THREE.Mesh(g,vmat);m.position.set(t.x,(t.y0+t.y1)/2,t.z);m.userData={info:{title:'N4 dowel tube',rows:{'Ø':'60','Y':t.y0+' → '+t.y1,'X':t.x,'Z':F(t.z)}}};ins.add(m);}
for(const b of D.boxes){const m=new THREE.Mesh(new THREE.BoxGeometry(...b.s),pmat);m.position.set(...b.c);m.userData={info:{title:'Shear-key pocket',rows:{size:b.s.join(' × ')+' mm'}}};ins.add(m);}
for(const d of D.discs){const g=new THREE.CylinderGeometry(d.r,d.r,d.h,48);g.rotateX(Math.PI/2);const m=new THREE.Mesh(g,pmat);m.position.set(d.x,d.y,d.z);m.userData={info:{title:'MF-face recess',rows:{'Ø':2*d.r,depth:d.h,X:d.x,Y:d.y}}};ins.add(m);}
for(const b of D.plates){const m=new THREE.Mesh(new THREE.BoxGeometry(...b.s),amat);m.position.set(...b.c);m.userData={info:{title:b.n.split(' ')[0]+' anchor plate',rows:{type:b.n.split(' ')[1],'plate':b.s.join(' × ')+' mm',X:b.c[0],'Y centre':b.c[1],'Z centre':b.z2}}};ins.add(m);}
for(const a of D.anchors){const g=new THREE.CylinderGeometry(7,7,a.L,12);const m=new THREE.Mesh(g,amat);
  const dir=new THREE.Vector3(...a.dir);m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),dir);
  m.position.set(a.x,a.y,a.z).addScaledVector(dir,a.L/2);m.userData={info:{title:a.n.split(' ')[0]+' anchor',rows:{type:a.n.split(' ')[1],X:a.x,Y:a.y,Z:a.z2}}};ins.add(m);}
// ---- clashes
const clash=new THREE.Group();S.add(clash);clash.visible=false;
const kmat=new THREE.MeshBasicMaterial({color:'#ff4d4d',wireframe:true});
for(const c of D.clashes){const m=new THREE.Mesh(new THREE.SphereGeometry(30,12,8),kmat);m.position.set(...c.p);m.userData={info:{title:'Clash',rows:{what:c.t,'X, Y, Z':[c.p[0],c.p[1],F(c.p[2])].map(v=>Math.round(v)).join(', ')}}};clash.add(m);}

// ---- side panel
const tb=document.querySelector('#tbl tbody');let totL=0,totKg=0,tot3=0,n=0;
for(const[m,r]of Object.entries(D.rows)){
  const bs=D.bars.filter(b=>b.m===m),d=parseInt(r['Bar Diameter']),Lb=parseInt(r['Bar Length']),q=parseInt(r.Quantity);
  const L3=Math.max(...bs.map(b=>b.L)),kg=parseFloat(r.Weight);totL+=Lb*q;totKg+=q*Lb/1000*UNIT(d);n+=bs.length;tot3+=bs.reduce((s,b)=>s+b.L,0)/1000*UNIT(d);
  const tr=document.createElement('tr');tr.className='m';tr.dataset.m=m;
  tr.innerHTML=`<td><span class="sw" style="background:${COL[m]}"></span>${m}</td><td>T${d}</td><td>${bs.length}/${q}</td><td>${Lb}</td><td class="${Lb-25<L3&&L3<=Lb?'ok':'warn'}">${L3.toFixed(0)}</td><td>${kg.toFixed(2)}</td>`;
  tr.onclick=e=>{if(e.shiftKey){selectMark(m);return;}groups[m].visible=!groups[m].visible;tr.classList.toggle('off',!groups[m].visible);};
  tr.ondblclick=()=>{for(const k in groups){groups[k].visible=k===m;document.querySelector(`tr[data-m="${k}"]`).classList.toggle('off',k!==m);}};
  tb.appendChild(tr);}
document.getElementById('tot').innerHTML=`<span>Bars</span><b>${n} / ${D.nbbs}</b><span>BBS length</span><b>${totL.toLocaleString()} mm</b><span>Weight (BBS lengths)</span><b class="ok">${totKg.toFixed(2)} kg</b><span>Weight (3D centre-lines)</span><b>${tot3.toFixed(2)} kg</b><span>Concrete</span><b>${D.concrete}</b>`;
const setAll=v=>{for(const k in groups){groups[k].visible=v;document.querySelector(`tr[data-m="${k}"]`).classList.toggle('off',!v);}};
document.getElementById('all').onclick=()=>setAll(true);document.getElementById('none').onclick=()=>setAll(false);
document.getElementById('clash').onclick=e=>{clash.visible=!clash.visible;e.target.classList.toggle('on',clash.visible);};
document.getElementById('op').oninput=e=>{cmat.opacity=+e.target.value;conc.visible=+e.target.value>0;};
document.getElementById('ins').onchange=e=>ins.visible=e.target.checked;

// ---- picking
const info=document.getElementById('info'),ray=new THREE.Raycaster(),mp=new THREE.Vector2();let hi=null;const himat=new THREE.MeshStandardMaterial({color:'#ffcc00',emissive:'#806000'});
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
// cameras: front = from the corbel side (Z<0 in drawing) like Elevation A; side = like Section 1 (corbel on the left); top = like Section 4
const V={};const vb=document.getElementById('views');
for(const[k,[label,p,t]]of Object.entries(D.views)){V[k]=[p,new THREE.Vector3(...t)];const b=document.createElement('button');b.className='view';b.dataset.v=k;b.textContent=label;vb.appendChild(b);}
function go(v){const[p,t]=V[v];cam.position.set(...p);ctl.target.copy(t);cam.up.set(0,1,0);if(v==='top')cam.up.set(0,0,-1);ctl.update();
  document.querySelectorAll('.view').forEach(b=>b.classList.toggle('on',b.dataset.v===v));}
document.querySelectorAll('.view').forEach(b=>b.onclick=()=>go(b.dataset.v));
const hv=new URLSearchParams(location.search).get('view');go(hv&&V[hv]?hv:'iso');
if(new URLSearchParams(location.search).has('clash')){clash.visible=true;}
function size(){R.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;const off=innerWidth>900?-165:0;cam.setViewOffset(innerWidth,innerHeight,off,0,innerWidth,innerHeight);cam.updateProjectionMatrix();}addEventListener('resize',size);size();
(function loop(){ctl.update();R.render(S,cam);requestAnimationFrame(loop);})();
</script></body></html>
"""

if __name__ == "__main__":
    main()
