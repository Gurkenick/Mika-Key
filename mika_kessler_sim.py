import curses, time, math, random
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.celestrak_feed import fetch_live_space_debris

def create_debris(cx, cy, vx1, vy1, vx2, vy2, count=18):
    # Impulserhaltung & Streuung der Bruchstücke nach dem Zusammenprall
    avg_vx, avg_vy = (vx1 + vx2) * 0.5, (vy1 + vy2) * 0.5
    fragments = []
    for i in range(count):
        spread_ang = random.uniform(0, 2 * math.pi)
        impulse = random.uniform(0.08, 0.38)
        fx = avg_vx + math.cos(spread_ang) * impulse
        fy = avg_vy + math.sin(spread_ang) * impulse * 0.65
        fragments.append({
            "id": f"F-{i+1:02d}",
            "x": cx, "y": cy,
            "vx": fx, "vy": fy,
            "status": "ORBIT",  # ORBIT, BURNED, ESCAPED
            "trail": []
        })
    return fragments

def step_orbital_body(body, earth_x, earth_y, gm=14.0, atm_barrier_p=5.2):
    if body["status"] != "ORBIT":
        return
    rx, ry = earth_x - body["x"], earth_y - body["y"]
    # Aspekt-Korrektur fuer Terminal-Zeichen (Zeichen sind doppelt so hoch wie breit)
    dist = math.sqrt(rx * rx + (ry * 2.0) ** 2)

    if dist <= atm_barrier_p:
        body["status"] = "BURNED"  # Verglueht an der Atmosphaeren-Membran p!
        return
    if dist > 48.0:
        body["status"] = "ESCAPED" # Fluchtgeschwindigkeit ins tiefe All!
        return

    accel = gm / (dist * dist)
    body["vx"] += accel * (rx / dist)
    body["vy"] += accel * (ry / dist) * 0.5
    # Leichte Atmosphaeren-Reibung in 400 km Hoehe nahe Membran p
    if dist < 11.0:
        body["vx"] *= 0.996
        body["vy"] *= 0.996
    body["x"] += body["vx"]
    body["y"] += body["vy"]

def run_kessler_sim(scr):
    curses.curs_set(0); curses.start_color(); curses.use_default_colors()
    for i, c in enumerate([curses.COLOR_CYAN, curses.COLOR_YELLOW, curses.COLOR_RED, curses.COLOR_GREEN], 1):
        curses.init_pair(i, c, -1)

    dna = CellCheckpointGuard().register_dna("KESSLER_CASCADE", "ORBITAL_DEBRIS_V1")
    live_feed = fetch_live_space_debris(limit=12)
    real_debris_alt = live_feed["objects"][-1]["altitude_km"] if live_feed["objects"] else 789.0
    my, mx = scr.getmaxyx()
    w, h = max(76, mx - 2), max(22, my - 2)
    ex, ey = w // 2, h // 2

    # Zwei Satelliten auf gegenlaeufigem Kollisionskurs
    sat1 = {"x": float(ex - 11), "y": float(ey - 2), "vx": 0.38, "vy": -0.44, "status": "ORBIT"}
    sat2 = {"x": float(ex + 11), "y": float(ey - 2), "vx": -0.22, "vy": -0.44, "status": "ORBIT"}
    collided = False
    debris = []
    impact_alt_km = 0
    tick = 0
    sig = "---"

    while True:
        my, mx = scr.getmaxyx(); w, h = mx - 2, my - 2
        if w < 70 or h < 18: curses.endwin(); print("Bitte Terminal maximieren!"); return
        ex, ey = w // 2, h // 2
        tick += 1

        scr.nodelay(True)
        k = scr.getch()
        if k in (ord('q'), ord('Q'), 27): return
        elif k in (ord('r'), ord('R')):
            sat1 = {"x": float(ex - 20), "y": float(ey - 6), "vx": 0.24, "vy": -0.30, "status": "ORBIT"}
            sat2 = {"x": float(ex + 20), "y": float(ey - 5), "vx": -0.14, "vy": -0.36, "status": "ORBIT"}
            collided, debris, tick = False, [], 0

        if not collided:
            step_orbital_body(sat1, ex, ey)
            step_orbital_body(sat2, ex, ey)
            # Pruefung auf Zusammenprall!
            if math.hypot(sat1["x"] - sat2["x"], (sat1["y"] - sat2["y"]) * 2.0) < 3.0:
                collided = True
                cx, cy = (sat1["x"] + sat2["x"]) / 2.0, (sat1["y"] + sat2["y"]) / 2.0
                impact_dist = math.hypot(cx - ex, (cy - ey) * 2.0)
                impact_alt_km = int(max(380, min(420, 400 + (impact_dist - 9.0) * 15)))
                debris = create_debris(cx, cy, sat1["vx"], sat1["vy"], sat2["vx"], sat2["vy"], count=22)
                sig = UrspracheMessage("KESSLER", "IMPACT_DETECTED", "ORBIT_LEO", f"FRAGMENTS:{len(debris)}", is_delta=True).signature
                curses.flash(); curses.beep()
        else:
            for f in debris:
                if f["status"] == "ORBIT":
                    f["trail"].append((int(round(f["x"])), int(round(f["y"]))))
                    f["trail"] = f["trail"][-5:]
                    step_orbital_body(f, ex, ey)

        scr.erase()
        in_orb = sum(1 for f in debris if f["status"] == "ORBIT")
        burned = sum(1 for f in debris if f["status"] == "BURNED")
        escaped = sum(1 for f in debris if f["status"] == "ESCAPED")

        sim_min = tick * 2
        orbit_num = 1 + (sim_min // 92)
        hdr = f" KRITISCHES FENSTER: T+{sim_min:03d}/270 Min (Orbit {orbit_num}/3) | AKTIVER SCHROTT: {in_orb:02d} | VERGLUEHT (p): {burned:02d} "
        scr.addstr(0, 1, hdr[:w-2], curses.color_pair(4) | curses.A_BOLD)
        scr.addstr(1, 2, f"Feed: {live_feed['source']} ({live_feed['count']} Obj | Real-Debris: {real_debris_alt}km) | Sig:[{sig}] | [R] Neustart")

        # Erde & Atmosphaeren-Membran p zeichnen
        scr.addstr(ey, ex - 2, "( ♁ )", curses.color_pair(1) | curses.A_BOLD)
        for ang_deg in range(0, 360, 15):
            rad = math.radians(ang_deg)
            ax, ay = int(round(ex + math.cos(rad) * 5.2)), int(round(ey + math.sin(rad) * 2.6))
            if 2 <= ax <= w - 3 and 2 <= ay <= h - 3:
                scr.addstr(ay, ax, "·", curses.color_pair(1) | curses.A_DIM)

        if not collided:
            for s, lbl, col in [(sat1, "[SAT-A]", 2), (sat2, "[SAT-O]", 3)]:
                sx, sy = int(round(s["x"])), int(round(s["y"]))
                if 2 <= sx <= w - 8 and 2 <= sy <= h - 3:
                    scr.addstr(sy, sx - 3, lbl, curses.color_pair(col) | curses.A_BOLD)
            scr.addstr(h - 2, 2, "STATUS: Zwei Satelliten auf Kollisionskurs – MIKA ueberwacht die Orbit-Tangenten...", curses.color_pair(2))
        else:
            for f in debris:
                if f["status"] == "ORBIT":
                    for tx, ty in f["trail"]:
                        if 2 <= tx <= w - 3 and 2 <= ty <= h - 3:
                            scr.addstr(ty, tx, "·", curses.color_pair(2) | curses.A_DIM)
                    fx, fy = int(round(f["x"])), int(round(f["y"]))
                    if 2 <= fx <= w - 3 and 2 <= fy <= h - 3:
                        scr.addstr(fy, fx, "✦", curses.color_pair(3) | curses.A_BOLD)
            scr.addstr(h - 2, 2, f"KOLLISION IN {impact_alt_km} KM HOEHE! MIKA trackt {in_orb} Orbit-Truemmer & {burned} vergluehte Teile.", curses.color_pair(3) | curses.A_BOLD)

        if collided and sim_min >= 270:
            scr.addstr(h - 2, 2, f"FENSTER ABGESCHLOSSEN (3 Orbits / 270 Min): {in_orb} Teile im kritischen Korridor, {burned} verglueht. [R] Neu | [Q] Ende", curses.color_pair(4) | curses.A_BOLD)
            scr.refresh()
            scr.nodelay(False)
            ans = scr.getch()
            if ans in (ord('q'), ord('Q'), 27): return
            sat1 = {"x": float(ex - 11), "y": float(ey - 2), "vx": 0.38, "vy": -0.44, "status": "ORBIT"}
            sat2 = {"x": float(ex + 11), "y": float(ey - 2), "vx": -0.22, "vy": -0.44, "status": "ORBIT"}
            collided, debris, tick = False, [], 0
            continue
        scr.refresh()
        time.sleep(0.06)

if __name__ == "__main__":
    curses.wrapper(run_kessler_sim)
