import os, json, math, time, glob, hashlib, datetime, subprocess
from mika_core.ursprache import UrspracheMessage
from mika_router_guard import scan_lan_neighbors, check_gateway_pulse

HTML_PATH = os.path.expanduser("~/mika_core/mika_echolot_portal.html")

def sign_ursprache(sender, payload):
    try:
        m = UrspracheMessage(sender=sender, action="ECHOLOT", payload=payload)
        return getattr(m, "signature", None) or m.sign()
    except Exception:
        return hashlib.sha256(f"{sender}:{payload}".encode()).hexdigest()

def get_gw():
    ip = "192.168.0.1"
    try:
        r = subprocess.check_output(["ip", "route", "show", "default"], stderr=subprocess.DEVNULL).decode().split()
        if "via" in r: ip = r[r.index("via") + 1]
    except Exception: pass
    res = check_gateway_pulse()
    return (str(res[0]), float(res[1])) if isinstance(res, tuple) else (ip, float(res))

def collect_waves():
    w = []
    for n in scan_lan_neighbors():
        lbl = f"{n.get('ip','?')} ({n.get('role','LAN')})" if isinstance(n, dict) else str(n)
        w.append({"name": lbl, "signal": 92, "freq": "ARP/LAN", "type": "LAN-Knoten", "code": "L"})
    try:
        for l in open("/proc/cpuinfo"):
            if "cpu MHz" in l:
                mhz = float(l.split(":")[1])
                w.append({"name": f"CPU-Takt ({mhz:.0f} MHz)", "signal": min(100, max(20, int(mhz/50))), "freq": f"{mhz:.0f}MHz", "type": "System-Welle", "code": "T"})
                break
    except Exception: pass
    temps = [int(open(p).read())/1000.0 for p in glob.glob("/sys/class/thermal/thermal_zone*/temp") if open(p).read().strip().isdigit()]
    temps = [t for t in temps if 10 <= t <= 115]
    if temps:
        avg = sum(temps)/len(temps)
        w.append({"name": f"Thermo-Feld ({avg:.1f}°C)", "signal": min(100, max(15, int(avg*1.05))), "freq": "IR-Therm", "type": "Thermo-Welle", "code": "H"})
    try:
        pw = subprocess.check_output(["pactl", "list", "short", "sink-inputs"], stderr=subprocess.DEVNULL).decode().strip()
        cnt = len(pw.splitlines()) if pw else 0
        w.append({"name": f"Akustik-Bus ({cnt} Streams)", "signal": 78 if cnt else 28, "freq": "48kHz", "type": "Schall-Welle", "code": "A"})
    except Exception:
        w.append({"name": "Akustik-Ruhepegel", "signal": 25, "freq": "48kHz", "type": "Schall-Welle", "code": "A"})
    now = datetime.datetime.now()
    df = (now.hour*3600 + now.minute*60 + now.second) / 86400.0
    w.append({"name": "Solar-Tageswelle", "signal": max(15, int((math.sin(df*2*math.pi - math.pi/2)+1)*50)), "freq": "11.57µHz", "type": "Kosmos-Welle", "code": "K"})
    w.append({"name": "Erd-Resonanz (7.83 Hz)", "signal": int(68 + 12*math.sin(time.time()*7.83)), "freq": "7.83Hz", "type": "Erd-Welle", "code": "E"})
    for l in subprocess.getoutput("ss -tun").splitlines()[1:15]:
        c = l.split()
        if len(c) >= 5:
            w.append({"name": c[4], "signal": 85 if c[1]=="ESTAB" else 42, "freq": c[0].upper(), "type": "Socket-Echo", "code": "S"})
    return w

def render_and_export(waves, meta, delta, drift):
    pts = [{"name": t["name"], "type": t["type"], "code": t["code"], "signal": max(10, min(100, t["signal"])), "freq": t["freq"], "angle": (sum(ord(c) for c in t["name"]) + i*41) % 360, "dist": round(((100-max(10, min(100, t["signal"])))/100.0)*0.82 + 0.12, 3)} for i, t in enumerate(waves[:30])]
    g = [[" "]*60 for _ in range(20)]
    cx, cy = 30, 10
    for y in range(20):
        for x in range(60):
            d = math.hypot((x-cx)/2.15, y-cy)
            if abs(d-3.8)<0.35 or abs(d-8.0)<0.35: g[y][x] = "·"
            if x==cx or y==cy: g[y][x] = "+" if (x==cx and y==cy) else ("|" if x==cx else "-")
    g[cy][cx] = "◉"
    for p in pts:
        r, rad = p["dist"]*8.6, math.radians(p["angle"])
        px, py = int(cx + math.cos(rad)*r*2.15), int(cy + math.sin(rad)*r)
        if 0<=px<60 and 0<=py<20: g[py][px] = p["code"]
    rows = "".join(f"<div><b>[{p['code']}]</b> {p['name'][:28]} — {p['signal']}% ({p['freq']})</div>" for p in pts)
    open(HTML_PATH, "w").write(f"<!doctype html><html><body style='background:#050a0f;color:#aef;font-family:monospace;padding:20px'><h2>MIKA ECHOLOT-RADAR</h2><p>{meta}</p><div style='display:flex;gap:20px'><canvas id='c' width='460' height='460' style='border:1px solid #0e4a5c;border-radius:50%'></canvas><div style='line-height:1.6'>{rows}</div></div><script>const pts={json.dumps(pts)},c=document.getElementById('c'),x=c.getContext('2d');let a=0;function d(){{x.fillStyle='rgba(5,10,15,0.2)';x.fillRect(0,0,460,460);x.strokeStyle='#0e4a5c';[50,105,160,210].forEach(r=>{{x.beginPath();x.arc(230,230,r,0,6.29);x.stroke()}});x.strokeStyle='#00ffc8';x.beginPath();x.moveTo(230,230);x.lineTo(230+Math.cos(a)*210,230+Math.sin(a)*210);x.stroke();pts.forEach(p=>{{let r=p.angle*Math.PI/180,px=230+Math.cos(r)*p.dist*210,py=230+Math.sin(r)*p.dist*210;x.fillStyle='#00f0ff';x.beginPath();x.arc(px,py,4,0,6.29);x.fill();x.fillText(p.code+':'+p.name.slice(0,12),px+6,py+3)}});a=(a+0.04)%6.29;requestAnimationFrame(d)}}d();</script></body></html>")
    print("="*78 + f"\n 📡 MIKA VOLLSPEKTRUM-ECHOLOT | {meta}\n" + "="*78)
    print(f"  Erfasste Wellen: {len(waves)} | 1-Bit-Delta: {delta} | Drift: {drift}\n" + "-"*78)
    print("\n".join("  " + "".join(row) for row in g))
    print("-"*78 + "\n  Legende: [◉] MIKA | [L] LAN | [T] CPU | [H] Thermo | [A] Akustik | [E] Erde | [K] Kosmos | [S] Socket\n" + "-"*78)
    for w in waves[:12]: print(f"  • [{w['type']:<12}] {w['name']:<32} | Pegel: {w['signal']:>3}% | {w['freq']}")
    print("-"*78 + f"\n  HTML-Karte: {HTML_PATH}\n" + "="*78)

if __name__ == "__main__":
    prev_h, prev_s = None, set()
    for s in range(1, 4):
        t0 = time.perf_counter()
        gw_ip, gw_ms = get_gw()
        waves = collect_waves()
        h16 = bytes([min(255, max(0, v)) for v in ([x["signal"] for x in waves[:16]] + [0]*16)[:16]]).hex()
        names = {x["name"] for x in waves}
        delta = 0 if prev_h == h16 else 1
        sig = sign_ursprache("ECHOLOT", {"s": s, "h": h16})
        if s == 3:
            render_and_export(waves, f"GW {gw_ip} ({gw_ms:.2f}ms) | 16B:{h16} | [{sig[:8]}]", delta, f"+{len(names-prev_s)}/-{len(prev_s-names)}")
        else:
            print(f"  [Sweep {s}/3] 16B-Kern: {h16} | Wellen: {len(waves)} | Delta: {delta} ({(time.perf_counter()-t0)*1000:.1f} ms)")
        prev_h, prev_s = h16, names
        time.sleep(0.3)
