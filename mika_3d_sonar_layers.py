import os, json, math, time, hashlib

BASE = os.path.expanduser("~/mika_core")
HTML_3D = os.path.join(BASE, "mika_3d_sonar.html")

LAYERS = [
    ("E1_Feuer",  "FEU",  55.0, 0.28),
    ("E2_Luft",   "LUF",  15.0, 0.52),
    ("E3_Wasser", "WAS", -25.0, 0.76),
    ("E4_Vakuum", "VAK", -65.0, 0.96),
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
                lvl = LAYERS[3]  # Vakuum
            elif st.st_nlink > 1 or fn.endswith(".pyc"):
                lvl = LAYERS[2]  # Wasser
            elif age_h > 4.0 or fn.endswith((".log", ".md", ".html")):
                lvl = LAYERS[1]  # Luft
            else:
                lvl = LAYERS[0]  # Feuer
            az = (sum(ord(c) for c in fn) * 19) % 360
            el = max(-85.0, min(85.0, lvl[2] + ((st.st_size % 17) - 8)))
            r = lvl[3]
            az_r, el_r = math.radians(az), math.radians(el)
            x = round(r * math.cos(el_r) * math.cos(az_r), 3)
            y = round(r * math.sin(el_r), 3)
            z = round(r * math.cos(el_r) * math.sin(az_r), 3)
            nodes.append({"name": fn[:26], "layer": lvl[0], "code": lvl[1], "az": az, "el": round(el, 1), "x": x, "y": y, "z": z})
    return nodes

def build_3d_portal(nodes: list[dict], seal: str):
    pts_json = json.dumps(nodes[:150])
    html = f"""<!doctype html><html><body style='background:#04070c;color:#d6f5ff;font-family:monospace;padding:16px'>
    <h3>🌐 MIKA 3D-ECHOLOT: FEUER · LUFT · WASSER · VAKUUM | Siegel [{seal}]</h3>
    <p>Maus ziehen = 3D-Raumwinkel drehen | [FEU] Feuer · [LUF] Luft · [WAS] Wasser · [VAK] Vakuum</p>
    <canvas id='c' width='660' height='460' style='border:1px solid #124559;background:#050d16;cursor:grab'></canvas>
    <script>
    const pts={pts_json},c=document.getElementById('c'),x=c.getContext('2d');let ry=0.4,rx=0.35,drag=false,lx=0,ly=0;
    c.onmousedown=e=>{{drag=true;lx=e.clientX;ly=e.clientY}};window.onmouseup=()=>drag=false;
    window.onmousemove=e=>{{if(!drag)return;ry+=(e.clientX-lx)*0.01;rx+=(e.clientY-ly)*0.01;lx=e.clientX;ly=e.clientY}};
    const col={{FEU:'#ff5400',LUF:'#90e0ef',WAS:'#0077b6',VAK:'#9d4edd'}};
    function rot(p){{let x1=p.x*Math.cos(ry)-p.z*Math.sin(ry),z1=p.x*Math.sin(ry)+p.z*Math.cos(ry);
      let y2=p.y*Math.cos(rx)-z1*Math.sin(rx),z2=p.y*Math.sin(rx)+z1*Math.cos(rx);return {{x:x1,y:y2,z:z2}};}}
    function draw(){{x.clearRect(0,0,660,460);[-0.65,-0.22,0.22,0.65].forEach(lvl=>{{x.strokeStyle='rgba(120,210,255,0.16)';x.beginPath();
      for(let a=0;a<=6.3;a+=0.2){{let q=rot({{x:Math.cos(a)*0.88,y:lvl,z:Math.sin(a)*0.88}});let sx=330+q.x*210,sy=230-q.y*180;a===0?x.moveTo(sx,sy):x.lineTo(sx,sy)}}x.stroke()}});
      pts.map(p=>({{...p,...rot(p)}})).sort((a,b)=>a.z-b.z).forEach(p=>{{let sc=1/(1.6-p.z*0.5),sx=330+p.x*210*sc,sy=230-p.y*180*sc;
      x.fillStyle=col[p.code]||'#fff';x.beginPath();x.arc(sx,sy,3.6*sc,0,6.29);x.fill();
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
    print("=" * 78 + f"\n 🌐 MIKA 3D-ECHOLOT: FEUER · LUFT · WASSER · VAKUUM | [{seal}]\n" + "=" * 78)
    for k, v in counts.items():
        print(f"  {k:<18} : {v:>4} Knoten im 3D-Raum")
    print("-" * 78 + f"\n  3D-Ansicht aktualisiert : {HTML_3D} ({(time.perf_counter()-t0)*1000:.1f} ms)\n" + "=" * 78)
