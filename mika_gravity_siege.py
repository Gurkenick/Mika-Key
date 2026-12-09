import curses
import time
import math
import random
from mika_core.cell_guard import CellCheckpointGuard

BRUTAL_QUOTES = [
    "BRUTALTRUPP: 'Macht das Tor frei! ICH BIN DER BRUTALTRUPP!'",
    "BRUTALTRUPP: 'Ihr sucht den Brutaltrupp? Ihr seht ihn an. ICH BIN DER BRUTALTRUPP!'"
]

def generate_constellation(w, h, turn):
    cx, cy = w // 2, h // 2
    # Keine Schrift mehr auf den Planeten – reine schematische Koerper & Farben!
    bodies = [
        {"art": "●",     "col": 2, "mass": 1.1, "rx": w * 0.16, "ry": h * 0.18, "spd": 0.45, "z": 0.0},   # Venus
        {"art": "•",     "col": 3, "mass": 0.9, "rx": w * 0.24, "ry": h * 0.22, "spd": 0.32, "z": -1.0},  # Mars
        {"art": "(≡)",   "col": 2, "mass": 2.6, "rx": w * 0.32, "ry": h * 0.26, "spd": 0.18, "z": 1.0},   # Jupiter (Baender)
        {"art": "──●──", "col": 5, "mass": 2.1, "rx": w * 0.38, "ry": h * 0.28, "spd": 0.12, "z": 0.0}    # Saturn (10m-Ring)
    ]
    planets = []
    for idx, b in enumerate(bodies):
        ang = (turn * b["spd"]) + (idx * 1.55)
        px = int(round(cx + math.cos(ang) * b["rx"]))
        py = int(round(cy + math.sin(ang) * b["ry"] * 0.75))
        planets.append({"art": b["art"], "col": b["col"], "mass": b["mass"], "x": px, "y": py, "z": b["z"]})

    dist_js = math.hypot(planets[2]["x"] - planets[3]["x"], planets[2]["y"] - planets[3]["y"])
    if dist_js < w * 0.18:
        return planets, "KONJUNKTION (Gebündelter Gravitations-Sog)", 0.002
    return planets, "QUADRATUR (Gezeiten-Wirbel)", 0.006

def predict_trajectory_hint(w, h, start_x, start_y, angle_deg, power, z_aim, planets, anomalies):
    # Leichte Bahnstruktur: Berechnet die ersten 18 Schritte als feine Orientierungs-Kurve
    rad = math.radians(angle_deg)
    vx = math.cos(rad) * (power * 0.060)
    vy = -math.sin(rad) * (power * 0.035)
    vz = z_aim * 0.04
    x, y, z = float(start_x), float(start_y), 0.0
    points = []
    for step in range(18):
        for body in planets + anomalies:
            rx, ry, rz = body["x"] - x, body["y"] - y, body["z"] - z
            d_sq = rx*rx + ry*ry + rz*rz
            if 2.5 < d_sq < 260.0:
                d = math.sqrt(d_sq)
                pull = (body["mass"] * 0.11) / d_sq
                vx += pull * (rx / d)
                vy += pull * (ry / d)
        vy += 0.034
        x += vx
        y += vy
        if step % 2 == 0 and 2 <= int(x) <= w - 4 and 3 <= int(y) <= h - 4:
            points.append((int(round(x)), int(round(y))))
    return points
            print("Bitte Terminal-Fenster maximieren (mind. 72x20)!")
            return

        planets, const_mode, tide_noise = generate_constellation(w, h, turn)
        hint_pts = predict_trajectory_hint(w, h, 13, h - 5, state["angle"], state["power"], state["z"], planets, anomalies)

        if not brutal_guy["active"] and random.random() < 0.25:
            brutal_guy = {"active": True, "x": random.randint(w // 3, (w * 2) // 3), "y": random.randint(5, h - 8)}
            status_msg = random.choice(BRUTAL_QUOTES)

        if not weird_obj["active"] and random.random() < 0.45:
            weird_obj = {"active": True, "x": random.randint(w // 4, (w * 3) // 4), "y": random.randint(4, h - 7)}

        stdscr.erase()
        hdr = f" ZUG {turn} | {const_mode} | DU:{state['p_hp']}HP (Mauer:{state['p_wall']}) vs MIKA:{state['m_hp']}HP (Mauer:{state['m_wall']}) "
        stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
        stdscr.addstr(0, 1, hdr[:w-2])
        stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)

        stdscr.addstr(1, 2, f"Planeten-Ladung: {state['charges']} | 3D-Tiefe Z: {state['z']:+d} ([A]/[D]) | DNA:[{dna[:8]}]")
        stdscr.addstr(h - 3, 2, "═" * (w - 4))

        for hx, hy in hint_pts:
            stdscr.addstr(hy, hx, "·", curses.color_pair(1) | curses.A_DIM)

        for p in planets:
            if 4 < p["x"] < w - 6 and 3 < p["y"] < h - 4:
                stdscr.attron(curses.color_pair(p["col"]) | curses.A_BOLD)
                stdscr.addstr(p["y"], p["x"] - len(p["art"]) // 2, p["art"])
                stdscr.attroff(curses.color_pair(p["col"]) | curses.A_BOLD)

        for a in anomalies:
            ax, ay = int(a["x"]), int(a["y"])
            if 4 < ax < w - 6 and 3 < ay < h - 4:
                sym = "((◉))" if a.get("type") == "SMBH" else "(●)"
                stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
                stdscr.addstr(ay, ax - len(sym) // 2, sym)
                stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

        if weird_obj["active"] and 3 < weird_obj["x"] < w - 5 and 3 < weird_obj["y"] < h - 4:
            stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
            stdscr.addstr(weird_obj["y"], weird_obj["x"] - 1, "✦?✦")
            stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)

        if brutal_guy["active"] and 6 < brutal_guy["x"] < w - 9 and 3 < brutal_guy["y"] < h - 4:
            stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
            stdscr.addstr(brutal_guy["y"], brutal_guy["x"] - 6, "[BRUTALTRUPP]")
            stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

        stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        stdscr.addstr(h - 4, 4, "◢■◣")
        for i in range(state["p_wall"]):
            stdscr.addstr(h - 4 - i, 10, "║║")
        stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)

        stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
        stdscr.addstr(h - 4, w - 8, "◢■◣")
        for i in range(state["m_wall"]):
            stdscr.addstr(h - 4 - i, w - 12, "║║")
        stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

        stdscr.addstr(2, 2, status_msg[:w-4], curses.color_pair(2) | curses.A_BOLD)
        ctrl = f" Winkel:{state['angle']}° (Hoch/Runter) | Schub:{state['power']}% (Links/Rechts) | Z:{state['z']:+d} (A/D) | [TAB] {ammo_names[ammo_idx]} "
        stdscr.addstr(h - 2, 2, ctrl[:w-4])
        bh_lbl = "AN" if state["benny_hill"] else "AUS"
        stdscr.addstr(h - 1, 2, f" [SPACE] Feuern | [B] Mauer (+1) | [Y] Benny-Hill:{bh_lbl} | [Q] Kill-Switch "[:w-4])
        stdscr.refresh()

        k = stdscr.getch()
        if k in (ord('q'), ord('Q'), 27):
            return
        elif k == curses.KEY_UP:
            state["angle"] = min(82, state["angle"] + 3)
            continue
        elif k == curses.KEY_DOWN:
            state["angle"] = max(15, state["angle"] - 3)
            continue
        elif k == curses.KEY_RIGHT:
            state["power"] = min(98, state["power"] + 3)
            continue
        elif k == curses.KEY_LEFT:
            state["power"] = max(25, state["power"] - 3)
            continue
        elif k in (ord('a'), ord('A')):
            state["z"] = max(-4, state["z"] - 1)
            continue
        elif k in (ord('d'), ord('D')):
            state["z"] = min(4, state["z"] + 1)
            continue
        elif k in (ord('y'), ord('Y')):
            state["benny_hill"] = not state["benny_hill"]
            status_msg = "BENNY-HILL-ZEITRAFFER AKTIVIERT!" if state["benny_hill"] else "Wieder ruhiger Kosmos-Flow."
            continue
        elif k in (9, ord('w'), ord('W')):
            ammo_idx = (ammo_idx + 1) % len(ammo_keys)
            continue

        turn_done = False
        if k in (ord('b'), ord('B')):
            if state["p_wall"] < 5:
                state["p_wall"] += 1
                status_msg = "VERTEIDIGUNG: Schutzschild um 1 Schicht verstaerkt!"
                turn_done = True
            else:
                status_msg = "Schutzschild bereits auf Maximum (5)!"
        elif k == ord(' '):
            sel = ammo_keys[ammo_idx]
            if sel in ("JUPITER", "SATURN") and state["charges"] <= 0:
                status_msg = "KEINE LADUNG! Triff zuerst MIKAs Schild oder ein ✦?✦-Relikt!"
                continue
            if sel in ("JUPITER", "SATURN"):
                state["charges"] -= 1

            res, hx, hy, fz = simulate_constellation_shot(
                stdscr, w, h, 13, h - 5, state["angle"], state["power"], state["z"], sel,
                state["p_wall"], state["m_wall"], planets, anomalies, tide_noise, brutal_guy, weird_obj, state["benny_hill"]
            )
            if res == "HIT_BRUTAL":
                anomalies.clear()
                state["m_wall"] = max(0, state["m_wall"] - 2)
                state["charges"] += 2
                status_msg = "BRUTALTRUPP: 'ICH BIN DER BRUTALTRUPP!' -> Alle Singularitaeten bereinigt & +2 Ladungen!"
            elif res == "HIT_WEIRD":
                status_msg = apply_weird_effect(state)
            elif res.startswith("HIT_M_WALL"):
                used = res.split(":")[1]
                dmg = 4 if used == "SATURN" else (3 if used in ("JUPITER", "NEUTRONEN_JET") else 1)
                state["m_wall"] = max(0, state["m_wall"] - dmg)
                state["charges"] += 1
                status_msg = f"SCHILD-TREFFER (-{dmg})! +1 Planeten-Ladung freigeschaltet!"
            elif res == "HIT_MIKA":
                state["m_hp"] -= 1
                status_msg = f"3D-DIREKTTREFFER AUF MIKA (Tiefe Z={fz:.1f})! (-1 HP)"
            elif res == "EVOLVED_SMBH":
                status_msg = "KOLLAPS! Deine Sonnenmasse wurde zu einem SUPERMASSEREICHEN SCHWARZEN LOCH ((◉))!"
            elif res == "EVOLVED_DWARF":
                status_msg = "VERGLUEHT: Deine Sonnenmasse endete friedlich als Weisser Zwerg."
            else:
                status_msg = f"An den Bahnen vorbeigeflogen (Tiefe Z={fz:.1f})."
            turn_done = True

        if turn_done and state["m_hp"] > 0:
            time.sleep(0.35)
            turn += 1
            if state["m_wall"] == 0 and random.random() < 0.45:
                state["m_wall"] += 1
                status_msg += " | MIKA zieht ihren Schild wieder hoch!"
            else:
                m_ang = random.randint(120, 148)
                m_pow = random.randint(55, 88)
                m_z = random.choice([-1, 0, 0, 1])
                res_m, _, _, _ = simulate_constellation_shot(
                    stdscr, w, h, w - 14, h - 5, m_ang, m_pow, m_z, "METEOR",
                    state["p_wall"], state["m_wall"], planets, anomalies, tide_noise, brutal_guy, weird_obj, state["benny_hill"]
                )
                if res_m == "HIT_P_WALL":
                    state["p_wall"] = max(0, state["p_wall"] - 1)
                    status_msg += " | MIKAs Komet trifft deinen Schild (-1)!"
                elif res_m == "HIT_PLAYER":
                    state["p_hp"] -= 1
                    status_msg += " | MIKA wagt das Risiko & trifft dich (-1 HP)!"

    stdscr.erase()
    end_txt = "SIEG IM SCHEMATISCHEN KOSMOS!" if state["m_hp"] <= 0 else "MIKA HAT DAS DUELL GEWONNEN!"
    stdscr.addstr(h // 2, max(2, (w - len(end_txt)) // 2), end_txt, curses.A_BOLD)
    stdscr.addstr(h // 2 + 2, max(2, (w - 30) // 2), "Druecke eine Taste zum Beenden...")
    stdscr.refresh()
    stdscr.getch()

if __name__ == "__main__":
    curses.wrapper(run_siege_3d)
