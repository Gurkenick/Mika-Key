import curses
import time
import math
import random
from mika_core.cell_guard import CellCheckpointGuard

def simulate_cosmic_shot(stdscr, w, h, start_x, start_y, angle_deg, power, ammo_type, p_wall, m_wall, anomalies):
    # Flugbahn-Berechnung mit Zeitstadien (Sonne -> Kollaps -> Schwarzes Loch / Neutronenstern)
    rad = math.radians(angle_deg)
    vx = math.cos(rad) * (power * 0.045)
    vy = -math.sin(rad) * (power * 0.032)
    x, y = float(start_x), float(start_y)
    gravity = 0.038
    flight_ticks = 0
    stage = "STABIL"

    while 2 <= x <= w - 3 and 2 <= y <= h - 3:
        flight_ticks += 1

        # Sternen-Evolution waehrend des Flugs!
        if ammo_type == "INSTABILE_SONNE" and flight_ticks == 22:
            stage = "SUPERNOVA -> SCHWARZES LOCH"
            anomalies.append({"x": x, "y": y, "mass": 2.4, "type": "BH"})
            return "COLLAPSED_BH", int(x), int(y), stage
        elif ammo_type == "NEUTRONEN_KERN" and flight_ticks == 18:
            stage = "PULSAR-BESCHLEUNIGUNG"
            vx *= 1.35

        # Einfluss bestehender Schwarzer Loecher im All
        for a in anomalies:
            rx, ry = a["x"] - x, a["y"] - y
            dist_sq = rx * rx + ry * ry
            if 1.5 < dist_sq < 180.0:
                dist = math.sqrt(dist_sq)
                pull = (a["mass"] * 0.12) / dist_sq
                vx += pull * (rx / dist)
                vy += pull * (ry / dist)

        vy += gravity
        x += vx
        y += vy
        ix, iy = int(round(x)), int(round(y))

        # Treffer-Pruefung auf Barrieren & Schuetzen (Links = Spieler bei x=6, Rechts = MIKA bei x=w-7)
        if iy >= h - 6:
            # Rechte Seite (MIKA & Barrieren bei w-11 bis w-9)
            if w - 12 <= ix <= w - 9 and m_wall > 0:
                return "HIT_M_WALL", ix, iy, stage
            if w - 8 <= ix <= w - 5:
                return "HIT_MIKA", ix, iy, stage
            # Linke Seite (Spieler & Barrieren bei 8 bis 11)
            if 8 <= ix <= 11 and p_wall > 0:
                return "HIT_P_WALL", ix, iy, stage
            if 4 <= ix <= 7:
                return "HIT_PLAYER", ix, iy, stage

        # Flugbahn kurz zeichnen
        sym = "☀" if ammo_type == "INSTABILE_SONNE" else ("✦" if ammo_type == "NEUTRONEN_KERN" else "●")
        stdscr.addstr(iy, ix, sym, curses.color_pair(2) | curses.A_BOLD)
        stdscr.refresh()
        time.sleep(0.022)

    return "MISS", int(x), int(y), stage

def run_siege(stdscr):
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_CYAN, -1)
    curses.init_pair(2, curses.COLOR_YELLOW, -1)
    curses.init_pair(3, curses.COLOR_RED, -1)
    curses.init_pair(4, curses.COLOR_GREEN, -1)

    guard = CellCheckpointGuard()
    dna = guard.register_dna("GRAVITY_SIEGE", "COSMIC_ARTILLERY_V1")

    p_hp, m_hp = 3, 3
    p_wall, m_wall = 3, 3
    angle, power = 45, 55
    ammo_list = ["KOMET (Schnell)", "INSTABILE_SONNE (Wird Schwarzes Loch)", "NEUTRONEN_KERN (Schwer)"]
    ammo_keys = ["KOMET", "INSTABILE_SONNE", "NEUTRONEN_KERN"]
    ammo_idx = 0
    anomalies = []
    status_msg = "Waehle Winkel, Kraft & Himmelskoerper – oder druecke [B] zum Mauer-Aufbau!"

    while p_hp > 0 and m_hp > 0:
        max_y, max_x = stdscr.getmaxyx()
        w, h = min(84, max_x - 2), min(24, max_y - 2)
        if w < 56 or h < 18:
            curses.endwin()
            print("Terminal zu klein (mind. 60x20)!")
            return

        stdscr.erase()
        hdr = f" MIKA GRAVITY-SIEGE | DU: {p_hp}HP (Mauer:{p_wall}) vs MIKA: {m_hp}HP (Mauer:{m_wall}) | DNA:[{dna[:8]}] "
        stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
        stdscr.addstr(0, 1, hdr[:w-2])
        stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)

        for y in range(1, h):
            stdscr.addstr(y, 1, "┃")
            stdscr.addstr(y, w - 2, "┃")
        stdscr.addstr(1, 1, "┏" + "━" * (w - 4) + "┓")
        stdscr.addstr(h - 3, 2, "═" * (w - 4))

        # Entstandene Schwarze Loecher im All zeichnen
        for a in anomalies:
            ax, ay = int(a["x"]), int(a["y"])
            if 2 < ax < w - 3 and 2 < ay < h - 4:
                stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
                stdscr.addstr(ay, ax - 1, "(●)")
                stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

        # Spieler (Links) & Barriere
        stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        stdscr.addstr(h - 4, 5, "[DU]")
        for i in range(p_wall):
            stdscr.addstr(h - 4 - i, 10, "█")
        stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)

        # MIKA (Rechts) & Barriere
        stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
        stdscr.addstr(h - 4, w - 9, "[MIKA]")
        for i in range(m_wall):
            stdscr.addstr(h - 4 - i, w - 11, "█")
        stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

        ctrl = f" Winkel:[{angle}°] (Hoch/Runter) | Kraft:[{power}%] (Links/Rechts) | Munition:[{ammo_list[ammo_idx]}] (Tab) "
        stdscr.addstr(h - 2, 2, ctrl[:w-4])
        stdscr.addstr(h - 1, 2, " [SPACE] Feuern  |  [B] Schutzmauer aufbauen (+1)  |  [Q] Kill-Switch ")
        stdscr.addstr(2, 3, status_msg[:w-6], curses.color_pair(2))
        stdscr.refresh()

        k = stdscr.getch()
        if k in (ord('q'), ord('Q'), 27):
            return
        elif k == curses.KEY_UP:
            angle = min(80, angle + 3)
            continue
        elif k == curses.KEY_DOWN:
            angle = max(15, angle - 3)
            continue
        elif k == curses.KEY_RIGHT:
            power = min(95, power + 3)
            continue
        elif k == curses.KEY_LEFT:
            power = max(25, power - 3)
            continue
        elif k in (9, ord('w'), ord('W')):
            ammo_idx = (ammo_idx + 1) % len(ammo_list)
            continue

        # SPIELER-AKTION: Entweder Mauer bauen [B] ODER Feuern [SPACE]
        turn_done = False
        if k in (ord('b'), ord('B')):
            if p_wall < 4:
                p_wall += 1
                status_msg = "VERTEIDIGUNG: Du hast deine Schutzbarriere um 1 Schicht verstaerkt!"
                turn_done = True
            else:
                status_msg = "Deine Schutzbarriere hat bereits die maximale Hoehe (4)!"
        elif k == ord(' '):
            selected = ammo_keys[ammo_idx]
            res, hx, hy, stg = simulate_cosmic_shot(stdscr, w, h, 12, h - 5, angle, power, selected, p_wall, m_wall, anomalies)
            if res == "HIT_M_WALL":
                dmg = 2 if selected == "NEUTRONEN_KERN" else 1
                m_wall = max(0, m_wall - dmg)
                status_msg = f"TREFFER! MIKAs Barriere beschaedigt (-{dmg})!"
            elif res == "HIT_MIKA":
                m_hp -= 1
                status_msg = "DIREKTTREFFER AUF MIKA! (-1 HP)"
            elif res == "COLLAPSED_BH":
                status_msg = "SUPERNOVA! Deine Sonne ist zu einem Schwarzen Loch kollabiert!"
            else:
                status_msg = "Schuss flog ins tiefe All..."
            turn_done = True

        # MIKAS GEGENZUG (Strategische Balance: Baut Mauer bei Schaden oder feuert zurueck)
        if turn_done and m_hp > 0:
            time.sleep(0.5)
            if m_wall == 0 and random.random() < 0.65:
                m_wall += 1
                status_msg += " | MIKA baut ihre Schutzbarriere wieder auf!"
            else:
                m_ang = random.randint(125, 150)
                m_pow = random.randint(48, 72)
                m_ammo = random.choice(["KOMET", "NEUTRONEN_KERN"])
                res_m, _, _, _ = simulate_cosmic_shot(stdscr, w, h, w - 13, h - 5, m_ang, m_pow, m_ammo, p_wall, m_wall, anomalies)
                if res_m == "HIT_P_WALL":
                    p_wall = max(0, p_wall - 1)
                    status_msg += " | MIKA trifft deine Barriere (-1)!"
                elif res_m == "HIT_PLAYER":
                    p_hp -= 1
                    status_msg += " | MIKA trifft deine Stellung (-1 HP)!"

    stdscr.erase()
    end_txt = "SIEG! DU HAST DIE KOSMISCHE STELLUNG BEHAUPTET!" if m_hp <= 0 else "MIKA HAT DIE STELLUNG UEBERNOMMEN!"
    stdscr.addstr(h // 2, max(2, (w - len(end_txt)) // 2), end_txt, curses.A_BOLD)
    stdscr.addstr(h // 2 + 2, max(2, (w - 30) // 2), "Druecke eine Taste zum Beenden...")
    stdscr.refresh()
    stdscr.getch()

if __name__ == "__main__":
    curses.wrapper(run_siege)

def run_siege_3d(stdscr):
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_CYAN, -1)
    curses.init_pair(2, curses.COLOR_YELLOW, -1)
    curses.init_pair(3, curses.COLOR_RED, -1)
    curses.init_pair(4, curses.COLOR_GREEN, -1)

    guard = CellCheckpointGuard()
    dna = guard.register_dna("GRAVITY_SIEGE_3D", "SATURN_10M_RING_ENGINE_V2")

    p_hp, m_hp = 3, 3
    p_wall, m_wall = 4, 4
    angle, power, z_aim = 45, 62, 0
    planet_charges = 0  # Wird NUR durch Mauer-Treffer aufgeladen!

    ammo_keys = ["METEOR", "INSTABILE_SONNE", "JUPITER", "SATURN"]
    ammo_names = [
        "METEOR (Frei)",
        "INSTABILE SONNE -> Schwarzes Loch (Frei)",
        "JUPITER [3x Schaden] (Kostet 1 Mauer-Treffer)",
        "SATURN [10m-Ring-Klinge] (Kostet 1 Mauer-Treffer)"
    ]
    ammo_idx = 0
    anomalies = []
    status_msg = "Tipp: Triff MIKAs Mauer mit einem Meteor, um Jupiter oder Saturn (10m-Ringe) freizuschalten!"

def run_siege_3d(stdscr):
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_CYAN, -1)
    curses.init_pair(2, curses.COLOR_YELLOW, -1)
    curses.init_pair(3, curses.COLOR_RED, -1)
    curses.init_pair(4, curses.COLOR_GREEN, -1)

    guard = CellCheckpointGuard()
    dna = guard.register_dna("GRAVITY_SIEGE_3D", "SATURN_10M_RING_ENGINE_V2")

    p_hp, m_hp = 3, 3
    p_wall, m_wall = 4, 4
    angle, power, z_aim = 45, 62, 0
    planet_charges = 0  # Wird NUR durch Mauer-Treffer aufgeladen!

    ammo_keys = ["METEOR", "INSTABILE_SONNE", "JUPITER", "SATURN"]
    ammo_names = [
        "METEOR (Frei)",
        "INSTABILE SONNE -> Schwarzes Loch (Frei)",
        "JUPITER [3x Schaden] (Kostet 1 Mauer-Treffer)",
        "SATURN [10m-Ring-Klinge] (Kostet 1 Mauer-Treffer)"
    ]
    ammo_idx = 0
    anomalies = []
    status_msg = "Tipp: Triff MIKAs Mauer mit einem Meteor, um Jupiter oder Saturn (10m-Ringe) freizuschalten!"

    while p_hp > 0 and m_hp > 0:
        max_y, max_x = stdscr.getmaxyx()
        w, h = max_x - 2, max_y - 2
        if w < 68 or h < 18:
            curses.endwin()
            print("Bitte Terminal-Fenster breiter ziehen (mind. 72x20)!")
            return

        stdscr.erase()
        hdr = f" GRAVITY-SIEGE 3D | DU:{p_hp}HP (Mauer:{p_wall}) vs MIKA:{m_hp}HP (Mauer:{m_wall}) | PLANETEN-LADUNG: {planet_charges} "
        stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
        stdscr.addstr(0, 1, hdr[:w-2])
        stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)

        for y in range(1, h):
            stdscr.addstr(y, 1, "┃")
            stdscr.addstr(y, w - 2, "┃")
        stdscr.addstr(1, 1, "┏" + "━" * (w - 4) + "┓")
        stdscr.addstr(h - 3, 2, "═" * (w - 4))

        # 3D-Raumtiefe-Indikator in der Mitte
        z_bar = list("[-5..-3..-1..0..+1..+3..+5]")
        stdscr.addstr(2, max(3, (w - len(z_bar)) // 2), f"3D-TIEFE Z: {z_aim:+d} (Tasten [A]/[D]) | DNA:[{dna[:8]}]")

        for a in anomalies:
            ax, ay = int(a["x"]), int(a["y"])
            if 2 < ax < w - 4 and 3 < ay < h - 4:
                stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
                stdscr.addstr(ay, ax - 1, "(●)")
                stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

        # Weit auseinanderliegende 3D-Stellungen
        stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        stdscr.addstr(h - 4, 4, "[DU]")
        for i in range(p_wall):
            stdscr.addstr(h - 4 - i, 10, "██")
        stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)

        stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
        stdscr.addstr(h - 4, w - 9, "[MIKA]")
        for i in range(m_wall):
            stdscr.addstr(h - 4 - i, w - 12, "██")
        stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

        stdscr.addstr(3, 3, status_msg[:w-6], curses.color_pair(2))
        ctrl = f" Winkel:{angle}° (Hoch/Runter) | Schub:{power}% (Links/Rechts) | Tiefe Z:{z_aim:+d} (A/D) | [TAB] {ammo_names[ammo_idx]} "
        stdscr.addstr(h - 2, 2, ctrl[:w-4])
        stdscr.addstr(h - 1, 2, " [SPACE] Feuern  |  [B] Mauer aufbauen (+1)  |  [Q] Kill-Switch ")
        stdscr.refresh()

        k = stdscr.getch()
        if k in (ord('q'), ord('Q'), 27):
            return
        elif k == curses.KEY_UP:
            angle = min(82, angle + 3)
            continue
        elif k == curses.KEY_DOWN:
            angle = max(15, angle - 3)
            continue
        elif k == curses.KEY_RIGHT:
            power = min(98, power + 3)
            continue
        elif k == curses.KEY_LEFT:
            power = max(25, power - 3)
            continue
        elif k in (ord('a'), ord('A')):
            z_aim = max(-4, z_aim - 1)
            continue
        elif k in (ord('d'), ord('D')):
            z_aim = min(4, z_aim + 1)
            continue
        elif k in (9, ord('w'), ord('W')):
            ammo_idx = (ammo_idx + 1) % len(ammo_keys)
            continue

        turn_done = False
        if k in (ord('b'), ord('B')):
            if p_wall < 5:
                p_wall += 1
                status_msg = "VERTEIDIGUNG: Schutzbarriere um 1 Schicht erhoeht!"
                turn_done = True
            else:
                status_msg = "Deine Barriere hat bereits die maximale Hoehe (5)!"
        elif k == ord(' '):
            sel = ammo_keys[ammo_idx]
            if sel in ("JUPITER", "SATURN") and planet_charges <= 0:
                status_msg = f"KEINE PLANETEN-LADUNG! Triff zuerst MIKAs Mauer, um {sel} freizuschalten!"
                continue
            if sel in ("JUPITER", "SATURN"):
                planet_charges -= 1

            res, hx, hy, fz = simulate_3d_cosmic_shot(stdscr, w, h, 13, h - 5, angle, power, z_aim, sel, p_wall, m_wall, anomalies)
            if res == "HIT_M_WALL":
                dmg = 4 if sel == "SATURN" else (3 if sel == "JUPITER" else 1)
                m_wall = max(0, m_wall - dmg)
                planet_charges += 1  # Belohnung: +1 Schuss fuer Jupiter oder Saturn!
                extra = " (Saturns 10m-Ring schneidet durch die Barriere!)" if sel == "SATURN" else ""
                status_msg = f"MAUER-TREFFER (-{dmg})!{extra} -> +1 Planeten-Ladung erhalten!"
            elif res == "HIT_MIKA":
                m_hp -= 1
                status_msg = f"3D-DIREKTTREFFER AUF MIKA (Tiefe Z={fz:.1f})! (-1 HP)"
            elif res == "COLLAPSED_BH":
                status_msg = "SUPERNOVA! Deine Sonne kollabiert zum 3D-Schwarzen Loch!"
            else:
                status_msg = f"Vorbei in Tiefe Z={fz:.1f} (Tipp: Halte Z nahe 0.0 beim Einschlag!)."
            turn_done = True

        if turn_done and m_hp > 0:
            time.sleep(0.4)
            if m_wall == 0 and random.random() < 0.60:
                m_wall += 1
                status_msg += " | MIKA zieht ihre Barriere wieder hoch!"
            else:
                m_ang = random.randint(122, 148)
                m_pow = random.randint(52, 82)
                m_z = random.choice([-1, 0, 0, 1])
                res_m, _, _, _ = simulate_3d_cosmic_shot(stdscr, w, h, w - 14, h - 5, m_ang, m_pow, m_z, "METEOR", p_wall, m_wall, anomalies)
                if res_m == "HIT_P_WALL":
                    p_wall = max(0, p_wall - 1)
                    status_msg += " | MIKAs Meteor trifft deine Mauer (-1)!"
                elif res_m == "HIT_PLAYER":
                    p_hp -= 1
                    status_msg += " | MIKA trifft deine Stellung (-1 HP)!"

    stdscr.erase()
    end_txt = "SIEG! DU HAST DIE 3D-RAUMZEIT-STELLUNG BEHAUPTET!" if m_hp <= 0 else "MIKA HAT DIE STELLUNG UEBERNOMMEN!"
    stdscr.addstr(h // 2, max(2, (w - len(end_txt)) // 2), end_txt, curses.A_BOLD)
    stdscr.addstr(h // 2 + 2, max(2, (w - 30) // 2), "Druecke eine Taste zum Beenden...")
    stdscr.refresh()
    stdscr.getch()

if __name__ == "__main__":
    curses.wrapper(run_siege_3d)
