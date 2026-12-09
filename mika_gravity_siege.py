import curses, time, math, random
from mika_core.cell_guard import CellCheckpointGuard

SCHIMPFE = [
    "KESSELFLICKER SCHIMPFT: 'Himmisakra! Wer hat denn den Kessel so schief verloetet?!'",
    "KESSELFLICKER SCHIMPFT: 'Sakrament nochamal! Mei Schwiegervater zielt ja blinder besser!'",
    "KESSELFLICKER SCHIMPFT: 'Kruzituerken! Jetz haut's mir den ganzen Strom aus der Leitung!'",
    "KESSELFLICKER SCHIMPFT: 'Verreckter Hundling! Der Hase lacht uns doch aus!'",
    "BRUTALTRUPP BRUELLT: 'Macht das Tor frei, ihr Schwaechlinge! ICH BIN DER BRUTALTRUPP!'"
]

PARADOX_MODES = [
    ("NORMAL-RAUM", 1.0, "Alles laeuft nach Plan."),
    ("PARADOX: ANTI-SCHWERE", -1.2, "Paradoxon aktiv: Masse stoesst sich ab!"),
    ("PARADOX: ZEIT-STRUDEL", 1.8, "Chaos-Periode: Doppelte Gravitation & Wirbel!"),
    ("PARADOX: QUANTEN-SPIEGEL", 0.5, "Paradoxon aktiv: Halbe Schwerkraft, doppeltes Echo!")
]

def play_sound(scr, kind="HIT"):
    try:
        if kind == "QUAKE": curses.flash(); curses.beep()
        elif kind == "HIT": curses.beep()
    except Exception:
        pass

def make_terrain(w, h):
    base = h - 4
    fault_x = random.randint(w // 3, (w * 2) // 3)
    terrain = [max(h - 8, min(h - 3, base - int(round(math.sin(x * 0.12) * 2.0)) + (2 if abs(x - fault_x) < 4 else 0))) for x in range(w)]
    return terrain, fault_x

def get_planets(w, h, t):
    cx, cy = w // 2, h // 2 - 2
    specs = [("●", 2, 1.1, w*0.16, h*0.16, 0.45, 0.0), ("•", 3, 0.9, w*0.24, h*0.20, 0.32, -1.0),
             ("(≡)", 2, 2.6, w*0.32, h*0.22, 0.18, 1.0), ("──●──", 5, 2.1, w*0.38, h*0.24, 0.12, 0.0)]
    pls = [{"art": a, "col": c, "m": m, "x": int(round(cx + math.cos(t*s + i*1.55)*rx)),
            "y": int(round(cy + math.sin(t*s + i*1.55)*ry*0.7)), "z": z} for i, (a, c, m, rx, ry, s, z) in enumerate(specs)]
    return pls

def get_hint(w, h, sx, sy, ang, pwr, pls, anom, p_mult):
    rad = math.radians(ang)
    vx, vy, x, y, pts = math.cos(rad)*pwr*0.060, -math.sin(rad)*pwr*0.035, float(sx), float(sy), []
    for st in range(18):
        for b in pls + anom:
            rx, ry = b["x"]-x, b["y"]-y
            dsq = rx*rx + ry*ry
            if 2.5 < dsq < 260.0:
                d = math.sqrt(dsq); p = (b["m"]*0.11*p_mult)/dsq; vx += p*(rx/d); vy += p*(ry/d)
        vy += 0.034 * abs(p_mult)
        x += vx; y += vy
        if st % 2 == 0 and 2 <= int(x) <= w-4 and 3 <= int(y) <= h-5: pts.append((int(round(x)), int(round(y))))
    return pts

def shoot(scr, w, h, sx, sy, ang, pwr, z_aim, ammo, pw, mw, p_shield, pls, anom, chaos, brutal, hare, terrain, p_mult):
    rad = math.radians(ang)
    vx, vy, vz = math.cos(rad)*pwr*0.060, -math.sin(rad)*pwr*0.035, z_aim*0.04
    x, y, z, tk, tr = float(sx), float(sy), 0.0, 0, []
    while 2 <= x <= w-3 and 2 <= y <= h-2:
        tk += 1
        if chaos:
            vx += random.uniform(-0.015, 0.015)
            vy += random.uniform(-0.010, 0.010)
        if ammo == "SONNE" and tk == 26:
            f = random.choice(["SMBH", "NS", "DWARF"])
            if f == "SMBH": anom.append({"x": x, "y": y, "z": z, "m": 4.8, "t": "SMBH"}); return "SMBH", int(x), int(y), z
            if f == "NS": anom.append({"x": x, "y": y, "z": z, "m": 2.2, "t": "NS"}); vx *= 1.45; ammo = "JET"
            else: return "DWARF", int(x), int(y), z
        for b in pls + anom:
            rx, ry, rz = b["x"]-x, b["y"]-y, b["z"]-z
            dsq = rx*rx + ry*ry + rz*rz
            if 2.5 < dsq < 280.0:
                d = math.sqrt(dsq); p = (b["m"]*0.11*p_mult)/dsq; vx += p*(rx/d); vy += p*(ry/d); vz += p*(rz/d)
        vy += 0.034 * abs(p_mult)
        x += vx; y += vy; z = max(-5.0, min(5.0, z+vz)); ix, iy = int(round(x)), int(round(y))
        if brutal["act"] and abs(ix-brutal["x"]) <= 5 and abs(iy-brutal["y"]) <= 2: brutal["act"] = False; return "BRUTAL", ix, iy, z
        if abs(ix - hare["x"]) <= 2 and abs(iy - hare["y"]) <= 1: return "HARE_SCARED", ix, iy, z
        if abs(z) <= (2.6 if ammo == "SATURN" else 1.6):
            if w-14 <= ix <= w-10 and mw > 0 and iy >= terrain[w-12] - mw: return f"MWALL:{ammo}", ix, iy, z
            if w-8 <= ix <= w-5 and iy >= terrain[w-7] - 1: return "MIKA", ix, iy, z
            if 8 <= ix <= 14 and p_shield and iy >= terrain[11] - 4: return "PSHIELD", ix, iy, z
            if 9 <= ix <= 13 and pw > 0 and iy >= terrain[11] - pw: return "PWALL", ix, iy, z
            if 4 <= ix <= 7 and iy >= terrain[5] - 1: return "PLAYER", ix, iy, z
        if 0 <= ix < w and iy >= terrain[ix]: return "TERRAIN", ix, iy, z
        tr.append((ix, iy)); tr = tr[-7:]
        tc = curses.color_pair(5 if ammo in ("SATURN", "JUPITER") else (2 if ammo in ("SONNE", "JET") else 1))
        for i_t, (tx, ty) in enumerate(tr[:-1]):
            if 2 <= tx <= w-4 and 3 <= ty < terrain[tx]: scr.addstr(ty, tx, "✦" if i_t >= len(tr)-3 else "·", tc | curses.A_BOLD)
        sym = {"SATURN": "──●──", "JUPITER": "(≡)", "SONNE": "(☼)", "JET": "◈"}.get(ammo, "●" if z <= 1.0 else "•")
        if 2 <= ix <= w-6: scr.addstr(iy, ix, sym, tc | curses.A_BOLD)
        scr.refresh(); time.sleep(0.015)
    return "MISS", int(x), int(y), z

def main(scr):
    curses.curs_set(0); curses.start_color(); curses.use_default_colors()
    for i, c in enumerate([curses.COLOR_CYAN, curses.COLOR_YELLOW, curses.COLOR_RED, curses.COLOR_GREEN, curses.COLOR_MAGENTA], 1): curses.init_pair(i, c, -1)
    dna = CellCheckpointGuard().register_dna("PARADOX_KESSEL", "SHIELD_AND_CURSES_V8")
    st = {"php": 3, "mhp": 3, "pw": 4, "mw": 4, "ang": 45, "pwr": 68, "z": 0, "chg": 0, "power_grid": 100, "shield": False}
    turn, a_idx, anom = 1, 0, []
    akeys, anames = ["METEOR", "SONNE", "JUPITER", "SATURN"], ["KOMET (Frei)", "1 SONNENMASSE (Ungewiss!)", "GASRIESE (≡) [1 Ladung]", "RINGPLANET ──●── [1 Ladung]"]
    brutal = {"act": True, "x": 42, "y": 9}
    my, mx = scr.getmaxyx(); w, h = max(72, mx-2), max(20, my-2)
    terrain, fault_x = make_terrain(w, h)
    hare = {"x": w // 2, "y": terrain[w // 2] - 1, "dir": 1}
    p_name, p_mult, p_desc = PARADOX_MODES[0]
    msg = random.choice(SCHIMPFE)

    while st["php"] > 0 and st["mhp"] > 0:
        my, mx = scr.getmaxyx(); w, h = mx-2, my-2
        if w < 68 or h < 18: curses.endwin(); print("Bitte Terminal maximieren!"); return
        if len(terrain) != w: terrain, fault_x = make_terrain(w, h)
        hare["x"] = max(16, min(w - 16, hare["x"] + hare["dir"] * random.randint(2, 4)))
        if hare["x"] <= 17 or hare["x"] >= w - 17: hare["dir"] *= -1
        hare["y"] = terrain[hare["x"]] - 1

        chaos_active = (turn % 4 == 0 or turn % 5 == 0)
        pls = get_planets(w, h, turn)
        p_y, m_y = terrain[5], terrain[w - 7]
        hints = get_hint(w, h, 13, p_y - 2, st["ang"], st["pwr"], pls, anom, p_mult)
        if not brutal["act"] and random.random() < 0.25:
            brutal = {"act": True, "x": random.randint(w//3, w*2//3), "y": random.randint(5, h-10)}
            msg = "BRUTALTRUPP: 'Macht das Tor frei! ICH BIN DER BRUTALTRUPP!'"

        scr.erase()
        c_lbl = "CHAOS-PERIODE!" if chaos_active else p_name
        scr.addstr(0, 1, f" ZUG {turn} | {c_lbl} | DU:{st['php']}HP vs MIKA:{st['mhp']}HP | STROM:{st['power_grid']}% | LADUNG:{st['chg']} "[:w-2], curses.color_pair(4)|curses.A_BOLD)
        scr.addstr(1, 2, f"Z:{st['z']:+d} ([A]/[D]) | E-Schild:{'AKTIV (-20% Strom/Zug)' if st['shield'] else 'AUS'} | {p_desc}"[:w-4])
        for hx, hy in hints: scr.addstr(hy, hx, "·", curses.color_pair(1)|curses.A_DIM)
        for p in pls:
            if 4 < p["x"] < w-6 and 3 < p["y"] < terrain[p["x"]]-1: scr.addstr(p["y"], p["x"]-len(p["art"])//2, p["art"], curses.color_pair(p["col"])|curses.A_BOLD)
        for a in anom:
            ax, ay = int(a["x"]), int(a["y"])
            if 4 < ax < w-6 and 3 < ay < terrain[ax]-1: s = "((◉))" if a["t"]=="SMBH" else "(●)"; scr.addstr(ay, ax-len(s)//2, s, curses.color_pair(3)|curses.A_BOLD)
        if brutal["act"] and 6 < brutal["x"] < w-9: scr.addstr(brutal["y"], brutal["x"]-6, "[BRUTALTRUPP]", curses.color_pair(3)|curses.A_BOLD)

        for x in range(2, w - 2):
            ty = terrain[x]
            ch = "╬" if abs(x - fault_x) < 2 else "▄"
            for fy in range(ty, h - 2): scr.addstr(fy, x, "█" if fy > ty else ch, curses.color_pair(4))

        if 3 <= hare["y"] - 1:
            scr.addstr(hare["y"] - 1, hare["x"], "(\\_/)", curses.color_pair(2)|curses.A_BOLD)
            scr.addstr(hare["y"],     hare["x"], "(o.o)", curses.color_pair(2)|curses.A_BOLD)

        scr.addstr(p_y - 1, 4, "◢■◣", curses.color_pair(1)|curses.A_BOLD); scr.addstr(m_y - 1, w - 8, "◢■◣", curses.color_pair(3)|curses.A_BOLD)
        for i in range(st["pw"]):
            if terrain[11] - 1 - i > 2: scr.addstr(terrain[11] - 1 - i, 10, "║║", curses.color_pair(1)|curses.A_BOLD)
        if st["shield"]:
            for i in range(5):
                if terrain[11] - 1 - i > 2: scr.addstr(terrain[11] - 1 - i, 13, ")))", curses.color_pair(5)|curses.A_BOLD)
        for i in range(st["mw"]):
            if terrain[w-12] - 1 - i > 2: scr.addstr(terrain[w-12] - 1 - i, w - 12, "║║", curses.color_pair(3)|curses.A_BOLD)

        scr.addstr(2, 2, msg[:w-4], curses.color_pair(2)|curses.A_BOLD)
        scr.addstr(h - 2, 2, f" Winkel:{st['ang']}° | Schub:{st['pwr']}% | Z:{st['z']:+d} | [TAB] {anames[a_idx]} "[:w-4])
        scr.addstr(h - 1, 2, " [SPACE] Feuern | [B] Mauer (+1) | [E] E-Schild | [T] Beben | [Q] Kill-Switch "[:w-4]); scr.refresh()

        k = scr.getch()
        if k in (ord('q'), ord('Q'), 27): return
        elif k == curses.KEY_UP: st["ang"] = min(82, st["ang"]+3); continue
        elif k == curses.KEY_DOWN: st["ang"] = max(15, st["ang"]-3); continue
        elif k == curses.KEY_RIGHT: st["pwr"] = min(98, st["pwr"]+3); continue
        elif k == curses.KEY_LEFT: st["pwr"] = max(25, st["pwr"]-3); continue
        elif k in (ord('a'), ord('A')): st["z"] = max(-4, st["z"]-1); continue
        elif k in (ord('d'), ord('D')): st["z"] = min(4, st["z"]+1); continue
        elif k in (9, ord('w'), ord('W')): a_idx = (a_idx+1)%len(akeys); continue
        elif k in (ord('e'), ord('E')):
            if not st["shield"] and st["power_grid"] < 20:
                msg = "KESSELFLICKER SCHIMPFT: 'Kruzituerken, koa Strom mehr im Reaktor fuer den Schild!'"; continue
            st["shield"] = not st["shield"]
            msg = "ENERGIESCHILD HOCHGEFAHREN! (Verbraucht 20% Strom pro Zug)" if st["shield"] else "Energieschild abgeschaltet (Reaktor laedt auf)."; continue
        elif k in (ord('t'), ord('T')):
            terrain, fault_x = make_terrain(w, h); play_sound(scr, "QUAKE")
            msg = "TEKTONIK-BEBEN! " + random.choice(SCHIMPFE); continue

        done = False
        if k in (ord('b'), ord('B')):
            if st["pw"] < 5: st["pw"] += 1; play_sound(scr, "HIT"); msg = "KESSELFLICKER: 'Mauer gflickt (+1)! Wehe der Hase frisst den Moertel!'"; done = True
            else: msg = "Mauer steht schon felsenfest (5)!"
        elif k == ord(' '):
            sel = akeys[a_idx]
            if sel in ("JUPITER", "SATURN") and st["chg"] <= 0: msg = "KESSELFLICKER SCHIMPFT: 'Sakrament, erst MIKAs Mauer treffen fuer Ladung!'"; continue
            if sel in ("JUPITER", "SATURN"): st["chg"] -= 1
            res, _, _, fz = shoot(scr, w, h, 14, p_y - 2, st["ang"], st["pwr"], st["z"], sel, st["pw"], st["mw"], st["shield"], pls, anom, chaos_active, brutal, hare, terrain, p_mult)
            play_sound(scr, "HIT")
            if res == "BRUTAL": anom.clear(); st["mw"] = max(0, st["mw"]-2); st["chg"] += 2; msg = "BRUTALTRUPP: 'ICH BIN DER BRUTALTRUPP!' -> Singularitaeten weg & +2 Ladungen!"
            elif res == "HARE_SCARED": st["pwr"] = max(25, st["pwr"]-10); msg = random.choice(SCHIMPFE)
            elif res.startswith("MWALL"):
                u = res.split(":")[1]; dmg = 4 if u=="SATURN" else (3 if u in ("JUPITER", "JET") else 1)
                st["mw"] = max(0, st["mw"]-dmg); st["chg"] += 1; msg = f"SCHILD-TREFFER (-{dmg})! +1 Ladung!"
            elif res == "MIKA": st["mhp"] -= 1; msg = f"TREFFER AUF MIKA (Z={fz:.1f})! (-1 HP)"
            elif res == "SMBH": msg = "KOLLAPS! SUPERMASSEREICHES SCHWARZES LOCH ((◉)) entstanden!"
            elif res == "DWARF": msg = "VERGLUEHT: Weisser Zwerg – nix passiert."
            else: msg = random.choice(SCHIMPFE)
            done = True

        if done and st["mhp"] > 0:
            time.sleep(0.35); turn += 1
            # Strom-Verbrauch fuer Energieschild oder Regeneration
            if st["shield"]:
                st["power_grid"] -= 20
                if st["power_grid"] <= 0:
                    st["power_grid"] = 0; st["shield"] = False
                    msg += " | STROMAUSFALL: E-Schild zusammengebrochen!"
            else:
                st["power_grid"] = min(100, st["power_grid"] + 15)

            if turn % 3 == 0:
                p_name, p_mult, p_desc = random.choice(PARADOX_MODES)
                terrain, fault_x = make_terrain(w, h); play_sound(scr, "QUAKE")
                msg += f" | {p_name}!"

            if st["mw"] == 0 and random.random() < 0.45: st["mw"] += 1; msg += " | MIKA flickt ihre Mauer!"
            else:
                rm, _, _, _ = shoot(scr, w, h, w-14, terrain[w-7]-2, random.randint(120, 148), random.randint(55, 88), random.choice([-1, 0, 0, 1]), "METEOR", st["pw"], st["mw"], st["shield"], pls, anom, chaos_active, brutal, hare, terrain, p_mult)
                if rm == "PSHIELD": play_sound(scr, "HIT"); msg += " | DEIN E-SCHILD HAT MIKAS SCHUSS VERDAMPFT!"
                elif rm == "PWALL": st["pw"] = max(0, st["pw"]-1); play_sound(scr, "HIT"); msg += " | MIKA trifft deine Mauer (-1)!"
                elif rm == "PLAYER": st["php"] -= 1; play_sound(scr, "HIT"); msg += " | " + random.choice(SCHIMPFE)

    scr.erase(); et = "SIEG IM PARADOX-KOSMOS!" if st["mhp"] <= 0 else "MIKA HAT GEWONNEN!"
    scr.addstr(h//2, max(2, (w-len(et))//2), et, curses.A_BOLD); scr.addstr(h//2+2, max(2, (w-30)//2), "Taste druecken..."); scr.refresh(); scr.getch()

if __name__ == "__main__": curses.wrapper(main)
