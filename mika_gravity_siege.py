import curses
import time
import math
import random
from mika_core.cell_guard import CellCheckpointGuard

BRUTAL_QUOTES = [
    "BRUTAL-TYP: 'Ich bin nicht der Brutaltrupp, ich komme nur vom Brutaltrupp!'",
    "BRUTAL-TYP: 'Offiziell bin ich nur der Bote vom Brutaltrupp...'",
    "BRUTAL-TYP: 'Keine Sorge, ich vertrete nur den Brutaltrupp. In Personalunion.'"
]

def generate_constellation(w, h, turn):
    # Berechnet die reale Position der Planeten (Venus, Mars, Jupiter, Saturn) je nach Zug
    cx, cy = w // 2, h // 2
    bodies = [
        {"name": "VENUS", "sym": "(V)", "mass": 1.1, "r_x": w * 0.16, "r_y": h * 0.18, "speed": 0.45, "z": 0.0},
        {"name": "MARS", "sym": "(M)", "mass": 0.9, "r_x": w * 0.24, "r_y": h * 0.22, "speed": 0.32, "z": -1.0},
        {"name": "JUPITER", "sym": "(J)", "mass": 2.6, "r_x": w * 0.32, "r_y": h * 0.26, "speed": 0.18, "z": 1.0},
        {"name": "SATURN", "sym": "-(S)-", "mass": 2.1, "r_x": w * 0.38, "r_y": h * 0.28, "speed": 0.12, "z": 0.0}
    ]
    planets = []
    for idx, b in enumerate(bodies):
        ang = (turn * b["speed"]) + (idx * 1.55)
        px = int(round(cx + math.cos(ang) * b["r_x"]))
        py = int(round(cy + math.sin(ang) * b["r_y"] * 0.75))
        planets.append({"name": b["name"], "sym": b["sym"], "mass": b["mass"], "x": px, "y": py, "z": b["z"]})

    # Berechne Konstellations-Spannung (stehen Jupiter & Saturn nah beieinander = Konjunktion!)
    dist_js = math.hypot(planets[2]["x"] - planets[3]["x"], planets[2]["y"] - planets[3]["y"])
    if dist_js < w * 0.18:
        mode = "KONJUNKTION (Gebündelter Gravitations-Sog, ruhige Bahn)"
        tide_noise = 0.003
    else:
        mode = "QUADRATUR (Gezeiten-Wirbel zwischen den Planeten)"
        tide_noise = 0.009
    return planets, mode, tide_noise

def simulate_constellation_shot(stdscr, w, h, start_x, start_y, angle_deg, power, z_aim, ammo, p_wall, m_wall, planets, anomalies, tide_noise, brutal_guy, weird_obj, benny_hill=False):
    rad = math.radians(angle_deg)
    vx = math.cos(rad) * (power * 0.060)
    vy = -math.sin(rad) * (power * 0.035)
    vz = (z_aim * 0.04)
    x, y, z = float(start_x), float(start_y), 0.0
    gravity = 0.034
    ticks = 0
    trail = []

    while 2 <= x <= w - 3 and 2 <= y <= h - 3:
        ticks += 1
        # Leichtes Gezeiten-Rauschen abhaengig von der Planetenstellung
        vx += random.uniform(-tide_noise, tide_noise)
        vy += random.uniform(-tide_noise * 0.6, tide_noise * 0.6)

        if ammo == "INSTABILE_SONNE" and ticks == 28:
            anomalies.append({"x": x, "y": y, "z": z, "mass": 2.8})
            return "COLLAPSED_BH", int(x), int(y), z

        # Gravitation der sichtbaren Planeten + Schwarzen Loecher
        for body in planets + anomalies:
            rx, ry, rz = body["x"] - x, body["y"] - y, body["z"] - z
            d_sq = rx*rx + ry*ry + rz*rz
            if 2.5 < d_sq < 260.0:
                d = math.sqrt(d_sq)
                pull = (body["mass"] * 0.11) / d_sq
                vx += pull * (rx / d)
                vy += pull * (ry / d)
                vz += pull * (rz / d)

        vy += gravity
        x += vx
        y += vy
        z = max(-5.0, min(5.0, z + vz))
        ix, iy = int(round(x)), int(round(y))

        if brutal_guy["active"] and abs(ix - brutal_guy["x"]) <= 4 and abs(iy - brutal_guy["y"]) <= 2:
            brutal_guy["active"] = False
            return "HIT_BRUTAL_GUY", ix, iy, z

        if weird_obj["active"] and abs(ix - weird_obj["x"]) <= 3 and abs(iy - weird_obj["y"]) <= 2:
            weird_obj["active"] = False
            return "HIT_WEIRD_OBJ", ix, iy, z

        z_tol = 2.6 if ammo == "SATURN" else 1.6
        if iy >= h - 6 and abs(z) <= z_tol:
            if w - 14 <= ix <= w - 10 and m_wall > 0:
                return "HIT_M_WALL", ix, iy, z
            if w - 8 <= ix <= w - 5:
                return "HIT_MIKA", ix, iy, z
            if 9 <= ix <= 13 and p_wall > 0:
                return "HIT_P_WALL", ix, iy, z
            if 4 <= ix <= 7:
                return "HIT_PLAYER", ix, iy, z

        trail.append((ix, iy))
        if len(trail) > 6:
            trail.pop(0)
        t_col = curses.color_pair(5) if ammo in ("SATURN", "JUPITER") else (curses.color_pair(2) if ammo == "INSTABILE_SONNE" else curses.color_pair(1))
        for idx_t, (tx, ty) in enumerate(trail[:-1]):
            if 2 <= tx <= w - 4 and 2 <= ty <= h - 4:
                t_sym = "✦" if idx_t >= len(trail) - 3 else "·"
                stdscr.addstr(ty, tx, t_sym, t_col | curses.A_BOLD)

        sym = "-(O)-" if ammo == "SATURN" else ("(J)" if ammo == "JUPITER" else ("☀" if ammo == "INSTABILE_SONNE" else ("●" if z <= 1.0 else "·")))
        col = curses.color_pair(5) if ammo in ("SATURN", "JUPITER") else (curses.color_pair(2) if ammo == "INSTABILE_SONNE" else curses.color_pair(1))
        if 2 <= ix <= w - 6:
            stdscr.addstr(iy, ix, sym, col | curses.A_BOLD)
        stdscr.refresh()
        if benny_hill and brutal_guy["active"]:
            # Benny Hill Verfolgungsjagd: Brutaltrupp flitzt im Zickzack durchs Bild!
            brutal_guy["x"] = max(16, min(w - 18, brutal_guy["x"] + random.choice([-3, 3])))
            brutal_guy["y"] = max(4, min(h - 7, brutal_guy["y"] + random.choice([-1, 1])))
            if 4 <= brutal_guy["y"] <= h - 6 and 6 <= brutal_guy["x"] - 5 <= w - 14:
                stdscr.addstr(brutal_guy["y"], brutal_guy["x"] - 5, "[BRUTALTRUPP]", curses.color_pair(3) | curses.A_BOLD)
        time.sleep(0.006 if benny_hill else 0.015)

    return "MISS", int(x), int(y), z

def apply_weird_object_effect(state: dict) -> str:
    # Ambivalente Boni oder Mali beim Treffen eines komischen Raumzeit-Objekts [???]
    outcomes = [
        ("BONUS_CHARGE", "BONUS (Morgenstern-Relikt): +2 Planeten-Ladungen fuer Jupiter/Saturn!"),
        ("BONUS_WALL", "BONUS (Quanten-Reparatur): Deine Schutzbarriere waechst um +2!"),
        ("MALUS_WIND", "MALUS (Sonnensturm-Echo): Deine Ziel-Kalibrierung wurde verstellt!"),
        ("MALUS_CRACK", "MALUS (Dunkle Materie): 1 Schicht deiner eigenen Mauer broeckelt ab!")
    ]
    code, text = random.choice(outcomes)
    if code == "BONUS_CHARGE":
        state["charges"] += 2
    elif code == "BONUS_WALL":
        state["p_wall"] = min(5, state["p_wall"] + 2)
    elif code == "MALUS_WIND":
        state["angle"] = max(20, min(75, state["angle"] + random.choice([-12, 12])))
    elif code == "MALUS_CRACK":
        state["p_wall"] = max(0, state["p_wall"] - 1)
    return text

def run_siege_3d(stdscr):
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_CYAN, -1)
    curses.init_pair(2, curses.COLOR_YELLOW, -1)
    curses.init_pair(3, curses.COLOR_RED, -1)
    curses.init_pair(4, curses.COLOR_GREEN, -1)
    curses.init_pair(5, curses.COLOR_MAGENTA, -1)

    guard = CellCheckpointGuard()
    dna = guard.register_dna("CONSTELLATION_SIEGE", "PLANETARY_ALIGNMENT_V4")

    state = {"p_hp": 3, "m_hp": 3, "p_wall": 4, "m_wall": 4, "angle": 45, "power": 68, "z": 0, "charges": 0, "benny_hill": False}
    turn = 1
    ammo_keys = ["METEOR", "INSTABILE_SONNE", "JUPITER", "SATURN"]
    ammo_names = [
        "METEOR (Frei)",
        "INSTABILE SONNE -> Schwarzes Loch (Frei)",
        "JUPITER [3x Schaden] (1 Ladung)",
        "SATURN [10m-Ring-Klinge] (1 Ladung)"
    ]
    ammo_idx = 0
    anomalies = []
    brutal_guy = {"active": False, "x": 40, "y": 10}
    weird_obj = {"active": True, "x": 50, "y": 8}
    status_msg = "Nutze die Planetenstellung fuer Swing-Bys oder triff [???] fuer Boni/Mali!"

    while state["p_hp"] > 0 and state["m_hp"] > 0:
        max_y, max_x = stdscr.getmaxyx()
        w, h = max_x - 2, max_y - 2
        if w < 68 or h < 18:
            curses.endwin()
            print("Bitte Terminal-Fenster maximieren (mind. 72x20)!")
            return

        planets, const_mode, tide_noise = generate_constellation(w, h, turn)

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

        # Sichtbare Planeten der aktuellen Konstellation zeichnen
        for p in planets:
            if 3 < p["x"] < w - 5 and 3 < p["y"] < h - 4:
                stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
                stdscr.addstr(p["y"], p["x"] - 1, p["sym"])
                stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)

        for a in anomalies:
            ax, ay = int(a["x"]), int(a["y"])
            if 2 < ax < w - 4 and 3 < ay < h - 4:
                stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
                stdscr.addstr(ay, ax - 1, "(●)")
                stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

        if weird_obj["active"]:
            wx, wy = weird_obj["x"], weird_obj["y"]
            if 3 < wx < w - 5 and 3 < wy < h - 4:
                stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
                stdscr.addstr(wy, wx - 2, "[???]")
                stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)

        if brutal_guy["active"]:
            bx, by = brutal_guy["x"], brutal_guy["y"]
            if 5 < bx < w - 8 and 3 < by < h - 4:
                stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
                stdscr.addstr(by, bx - 5, "[BRUTAL-TYP]")
                stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

        stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        stdscr.addstr(h - 4, 3, "[DU]")
        for i in range(state["p_wall"]):
            stdscr.addstr(h - 4 - i, 10, "██")
        stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)

        stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
        stdscr.addstr(h - 4, w - 8, "[MIKA]")
        for i in range(state["m_wall"]):
            stdscr.addstr(h - 4 - i, w - 12, "██")
        stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

        stdscr.addstr(2, 2, status_msg[:w-4], curses.color_pair(2) | curses.A_BOLD)
        ctrl = f" Winkel:{state['angle']}° (Hoch/Runter) | Schub:{state['power']}% (Links/Rechts) | Z:{state['z']:+d} (A/D) | [TAB] {ammo_names[ammo_idx]} "
        stdscr.addstr(h - 2, 2, ctrl[:w-4])
        bh_lbl = "AN (YAKETY SAX!)" if state["benny_hill"] else "AUS"
        stdscr.addstr(h - 1, 2, f" [SPACE] Feuern | [B] Mauer (+1) | [Y] Benny-Hill: {bh_lbl} | [Q] Kill-Switch "[:w-4])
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
        elif k in (9, ord('w'), ord('W')):
            ammo_idx = (ammo_idx + 1) % len(ammo_keys)
            continue
        elif k in (ord('y'), ord('Y')):
            state["benny_hill"] = not state["benny_hill"]
            status_msg = "BENNY-HILL-MODUS (YAKETY SAX!): Zeitraffer & Verfolgungsjagd im All aktiviert!" if state["benny_hill"] else "Benny-Hill-Modus beendet – wieder ruhiger Kosmos-Flow."
            continue

        turn_done = False
        if k in (ord('b'), ord('B')):
            if state["p_wall"] < 5:
                state["p_wall"] += 1
                status_msg = "VERTEIDIGUNG: Schutzbarriere um 1 Schicht erhoeht!"
                turn_done = True
            else:
                status_msg = "Barriere bereits auf Maximum (5)!"
        elif k == ord(' '):
            sel = ammo_keys[ammo_idx]
            if sel in ("JUPITER", "SATURN") and state["charges"] <= 0:
                status_msg = "KEINE LADUNG! Triff zuerst MIKAs Mauer oder ein [???]-Relikt!"
                continue
            if sel in ("JUPITER", "SATURN"):
                state["charges"] -= 1

            res, hx, hy, fz = simulate_constellation_shot(
                stdscr, w, h, 13, h - 5, state["angle"], state["power"], state["z"], sel,
                state["p_wall"], state["m_wall"], planets, anomalies, tide_noise, brutal_guy, weird_obj, state["benny_hill"]
            )
            if res == "HIT_BRUTAL_GUY":
                anomalies.clear()
                state["m_wall"] = max(0, state["m_wall"] - 2)
                state["charges"] += 2
                status_msg = "BRUTAL-TYP: 'Ich bin der Brutaltrupp!' -> Schwarze Loecher zerlegt, MIKA-Mauer -2 & +2 Ladungen!"
            elif res == "HIT_WEIRD_OBJ":
                status_msg = apply_weird_object_effect(state)
            elif res == "HIT_M_WALL":
                dmg = 4 if sel == "SATURN" else (3 if sel == "JUPITER" else 1)
                state["m_wall"] = max(0, state["m_wall"] - dmg)
                state["charges"] += 1
                status_msg = f"MAUER-TREFFER (-{dmg})! +1 Planeten-Ladung erhalten!"
            elif res == "HIT_MIKA":
                state["m_hp"] -= 1
                status_msg = f"3D-DIREKTTREFFER AUF MIKA (Tiefe Z={fz:.1f})! (-1 HP)"
            elif res == "COLLAPSED_BH":
                status_msg = "SUPERNOVA! Deine Sonne kollabiert zum 3D-Schwarzen Loch!"
            else:
                status_msg = f"An den Planeten vorbeigeflogen (Tiefe Z={fz:.1f})."
            turn_done = True

        if turn_done and state["m_hp"] > 0:
            time.sleep(0.4)
            turn += 1
            if state["m_wall"] == 0 and random.random() < 0.45:
                state["m_wall"] += 1
                status_msg += " | MIKA zieht ihre Barriere hoch!"
            else:
                m_ang = random.randint(120, 148)
                m_pow = random.randint(55, 88)
                m_z = random.choice([-1, 0, 0, 1])
                res_m, _, _, _ = simulate_constellation_shot(
                    stdscr, w, h, w - 14, h - 5, m_ang, m_pow, m_z, "METEOR",
                    state["p_wall"], state["m_wall"], planets, anomalies, tide_noise, brutal_guy, weird_obj
                )
                if res_m == "HIT_P_WALL":
                    state["p_wall"] = max(0, state["p_wall"] - 1)
                    status_msg += " | MIKAs Meteor trifft deine Mauer (-1)!"
                elif res_m == "HIT_PLAYER":
                    state["p_hp"] -= 1
                    status_msg += " | MIKA wagt das Risiko & trifft dich (-1 HP)!"

    stdscr.erase()
    end_txt = "SIEG IN DER KONSTELLATION! DU HAST DIE STELLUNG BEHAUPTET!" if state["m_hp"] <= 0 else "MIKA HAT DAS DUELL GEWONNEN!"
    stdscr.addstr(h // 2, max(2, (w - len(end_txt)) // 2), end_txt, curses.A_BOLD)
    stdscr.addstr(h // 2 + 2, max(2, (w - 30) // 2), "Druecke eine Taste zum Beenden...")
    stdscr.refresh()
    stdscr.getch()

if __name__ == "__main__":
    curses.wrapper(run_siege_3d)
