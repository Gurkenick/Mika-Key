import os, json, math, time, hashlib

BASE = os.path.expanduser("~/mika_core")
HTML_3D = os.path.join(BASE, "mika_3d_sonar.html")

LAYERS = [
    ("E1_Oberflaeche",  "L1",  45.0, 0.25),
    ("E2_Thermokline",  "L2",  10.0, 0.50),
    ("E3_Leuchtturm",   "L3", -25.0, 0.75),
    ("E4_Tiefsee",      "L4", -65.0, 0.95),
]

def map_3d_volume() -> list[dict]:
    now = time.time()
    nodes, seen = [], set()
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in (".git", ".venv")]
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            if not os.path.isfile(fp): continue
            st = os.stat(fp)
            if st.st_ino in seen: continue
            seen.add(st.st_ino)
            age_h = (now - st.st_mtime) / 3600.0
            if fn.endswith((".mika", ".gz", ".onnx")):
                lvl = LAYERS[3]
            elif st.st_nlink > 1 or fn.endswith(".pyc"):
                lvl = LAYERS[2]
            elif age_h > 6.0:
                lvl = LAYERS[1]
            else:
                lvl = LAYERS[0]
            az = (sum(ord(c) for c in fn) * 19) % 360
            el = max(-85.0, min(85.0, lvl[2] + ((st.st_size % 17) - 8)))
            r = lvl[3]
            az_r, el_r = math.radians(az), math.radians(el)
            x = round(r * math.cos(el_r) * math.cos(az_r), 3)
            y = round(r * math.sin(el_r), 3)
            z = round(r * math.cos(el_r) * math.sin(az_r), 3)
            nodes.append({"name": fn[:26], "layer": lvl[0], "code": lvl[1], "az": az, "el": round(el, 1), "x": x, "y": y, "z": z, "kb": round(st.st_size/1024, 1)})
    return nodes

def build_3d_portal(nodes: list[dict], seal: str):
    pts_json = json.dumps(nodes[:140])
    html = f"""<!doctype html><html><body style='background:#04080d;color:#aef;font-family:monospace;padding:16px'>
    <h3>🌐 MIKA 3D-ECHOLOT & KUENSTLICHE TIEFENEBENEN | Siegel [{seal}]</h3>
    <p>Ziehe mit der Maus zum Drehen der 3D-Achsen (Azimut / Elevation) | Knoten: {len(nodes)}</p>
    <canvas id='c' width='640' height='460' style='border:1px solid #0e4a5c;background:#06111a;cursor:grab'></canvas>
    <script>
    const pts={pts_json},c=document.getElementById('c'),x=c.getContext('2d');let ry=0.4,rx=0.35,drag=false,lx=0,ly=0;
    c.onmousedown=e=>{{drag=true;lx=e.clientX;ly=e.clientY}};window.onmouseup=()=>drag=false;
    window.onmousemove=e=>{{if(!drag)return;ry+=(e.clientX-lx)*0.01;rx+=(e.clientY-ly)*0.01;lx=e.clientX;ly=e.clientY}};
    const col={{L1:'#00ffc8',L2:'#00b4d8',L3:'#ffbe0b',L4:'#ff595e'}};
    function rot(p){{let x1=p.x*Math.cos(ry)-p.z*Math.sin(ry),z1=p.x*Math.sin(ry)+p.z*Math.cos(ry);
      let y2=p.y*Math.cos(rx)-z1*Math.sin(rx),z2=p.y*Math.sin(rx)+z1*Math.cos(rx);return {{x:x1,y:y2,z:z2}};}}
    function draw(){{x.clearRect(0,0,640,460);[-0.6,-0.2,0.2,0.6].forEach(lvl=>{{x.strokeStyle='rgba(0,220,255,0.16)';x.beginPath();
      for(let a=0;a<=6.3;a+=0.2){{let q=rot({{x:Math.cos(a)*0.85,y:lvl,z:Math.sin(a)*0.85}});let sx=320+q.x*210,sy=230-q.y*180;a===0?x.moveTo(sx,sy):x.lineTo(sx,sy)}}x.stroke()}});
      pts.map(p=>({{...p,...rot(p)}})).sort((a,b)=>a.z-b.z).forEach(p=>{{let sc=1/(1.6-p.z*0.5),sx=320+p.x*210*sc,sy=230-p.y*180*sc;
      x.fillStyle=col[p.code]||'#0ff';x.beginPath();x.arc(sx,sy,3.5*sc,0,6.29);x.fill();
      if(sc>0.72)x.fillText(p.code+':'+p.name.slice(0,12),sx+5,sy+3)}});
      if(!drag)ry+=0.004;requestAnimationFrame(draw)}}draw();
    </script></body></html>"""
    open(HTML_3D, "w", encoding="utf-8").write(html)

if __name__ == "__main__":
    t0 = time.perf_counter()
    nodes = map_3d_volume()
    seal = hashlib.sha256(str(len(nodes)).encode()).hexdigest()[:10]
    build_3d_portal(nodes, seal)
    counts = {l[0]: sum(1 for n in nodes if n["layer"] == l[0]) for l in LAYERS}
    print("=" * 78 + f"\n 🌐 MIKA 3D-SONAR-VOLUMEN & KUENSTLICHE EBENEN | [{seal}]\n" + "=" * 78)
    for k, v in counts.items():
        print(f"  {k:<18} : {v:>4} Knoten im 3D-Raum")
    print("-" * 78)
    for n in nodes[:8]:
        print(f"  • [{n['code']}] {n['name']:<26} | Az:{n['az']:>3}° El:{n['el']:>+5.1f}° | XYZ:({n['x']:+.2f},{n['y']:+.2f},{n['z']:+.2f})")
    print("-" * 78 + f"\n  3D-Browser-Ansicht : {HTML_3D} ({(time.perf_counter()-t0)*1000:.1f} ms)\n" + "=" * 78)
