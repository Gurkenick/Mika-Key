import curses, time, math, random
from mika_core.cell_guard import CellCheckpointGuard

GRUMBLES = [
    "*Hrmph.* Tut-tut. *Sigh.* Quite dreadful aim, old chap.",
    "*Snort.* Och aye, dinnae fash yersel, ye wee bampot!",
    "*Wheeze.* Bloody hell... *mutter, mutter*... Crivvens!",
    "*Harumph.* Ach, away wi' ye, ye glaikit numpty! *Grunts*",
    "BRUTALTRUPP: 'ICH BIN DER BRUTALTRUPP!'"
]

def beep_fx(kind="HIT"):
    try:
        if kind == "NUKE": curses.flash(); curses.beep(); time.sleep(0.05); curses.beep()
        elif kind == "QUAKE": curses.flash(); curses.beep()
        else: curses.beep()
    except Exception:
        pass

def make_terrain(w, h):
    base, fault = h - 6, random.randint(w // 3, (w * 2) // 3)
    return [max(h - 10, min(h - 4, base - int(round(math.sin(x * 0.12) * 2.0)) + (2 if abs(x - fault) < 4 else 0))) for x in range(w)]

def blast_crater(terrain, cx, rad, dep, max_h):
    w = len(terrain)
    for x in range(max(2, cx - rad - 2), min(w - 2, cx + rad + 3)):
        d = abs(x - cx)
        if d <= rad: terrain[x] = min(max_h - 2, terrain[x] + int(round(dep * (1.0 - (d / (rad + 0.5))**2))))
        elif d <= rad + 2: terrain[x] = max(5, terrain[x] - 1)

def get_planets(w, h, t):
    cx, cy = w // 2, h // 2 - 3
    specs = [("●", 2, 1.1, w*0.16, h*0.14, 0.45, 0.0), ("•", 3, 0.9, w*0.24, h*0.18, 0.32, -1.0),
             ("(≡)", 2, 2.6, w*0.32, h*0.20, 0.18, 1.0), ("──●──", 5, 2.1, w*0.38, h*0.22, 0.12, 0.0)]
    return [{"art": a, "col": c, "m": m, "x": int(round(cx + math.cos(t*s + i*1.55)*rx)),
             "y": int(round(cy + math.sin(t*s + i*1.55)*ry*0.7)), "z": z} for i, (a, c, m, rx, ry, s, z) in enumerate(specs)]

def shoot(scr, w, h, sx, sy, ang, pwr, z_aim, ammo, pw, mw, shield, pls, anom, ent, terrain):
    rad = math.radians(ang)
    vx, vy, vz = math.cos(rad)*pwr*0.060, -math.sin(rad)*pwr*0.035, z_aim*0.04
    x, y, z, tk, tr = float(sx), float(sy), 0.0, 0, []
    while 2 <= x <= w-4 and 2 <= y <= h-2:
        tk += 1
        if ammo == "SONNE" and tk == 26:
            if random.random() < 0.6: anom.append({"x": x, "y": y, "z": z, "m": 4.8}); return "SMBH", int(x), int(y), z
            return "DWARF", int(x), int(y), z
        for b in pls + anom:
            rx, ry, rz = b["x"]-x, b["y"]-y, b["z"]-z
            dsq = rx*rx + ry*ry + rz*rz
            if 2.5 < dsq < 280.0:
                d = math.sqrt(dsq); p = (b["m"]*0.11)/dsq; vx += p*(rx/d); vy += p*(ry/d); vz += p*(rz/d)
        vy += 0.034; x += vx; y += vy; z = max(-5.0, min(5.0, z+vz)); ix, iy = int(round(x)), int(round(y))
        if ent["brutal"]["act"] and abs(ix - ent["brutal"]["x"]) <= 5 and abs(iy - ent["brutal"]["y"]) <= 2: ent["brutal"]["act"] = False; return "BRUTAL", ix, iy, z
        if abs(ix - ent["hare"]["x"]) <= 3 and abs(iy - ent["hare"]["y"]) <= 2: return "HARE", ix, iy, z
        if ent["undead"]["act"] and abs(ix - ent["undead"]["x"]) <= 3 and abs(iy - ent["undead"]["y"]) <= 2: ent["undead"]["act"] = False; return "UNDEAD", ix, iy, z
        if ent["alien"]["act"] and abs(ix - ent["alien"]["x"]) <= 4 and abs(iy - ent["alien"]["y"]) <= 2: ent["alien"]["act"] = False; return "ALIEN", ix, iy, z
        for sm in ent["mines"][:]:
            if abs(ix - sm) <= 2 and iy >= terrain[sm] - 2: ent["mines"].remove(sm); return "SOAP_MINE", ix, iy, z
        if tk > 5 and abs(z) <= (3.2 if ammo in ("SATURN", "ANTIOCH", "NUKE") else 1.8):
            if w-15 <= ix <= w-10 and mw > 0 and iy >= terrain[w-12] - mw: return f"MWALL:{ammo}", ix, iy, z
            if w-9 <= ix <= w-5 and iy >= terrain[w-7] - 1: return "MIKA", ix, iy, z
            if 8 <= ix <= 14 and shield and iy >= terrain[11] - 4: return f"PSHIELD:{ammo}", ix, iy, z
            if 9 <= ix <= 13 and pw > 0 and iy >= terrain[11] - pw: return f"PWALL:{ammo}", ix, iy, z
            if 4 <= ix <= 8 and iy >= terrain[5] - 1: return f"PLAYER:{ammo}", ix, iy, z
        if 0 <= ix < w and iy >= terrain[ix]:
            blast_crater(terrain, ix, 7 if ammo in ("ANTIOCH", "SATURN", "JUPITER") else 3, 5 if ammo in ("ANTIOCH", "SATURN", "JUPITER") else 2, h - 2)
            return "CRATER", ix, iy, z
        tr.append((ix, iy)); tr = tr[-6:]
        tc = curses.color_pair(3 if ammo == "ANTIOCH" else (5 if ammo in ("SATURN", "JUPITER", "KUH") else 1))
        for tx, ty in tr[:-1]:
            sk = (h - ty) // 5
            if 2 <= tx + sk <= w - 4 and 3 <= ty < terrain[tx]: scr.addstr(ty, tx + sk, "·", tc | curses.A_BOLD)
        art = {"SATURN": "──●──", "JUPITER": "(≡)", "SONNE": "(☼)", "ANTIOCH": "✝(ó)✝", "KUH": "🐄~", "MUELL": "☣#"}.get(ammo, "●")
        sk_c = (h - iy) // 5
        if 2 <= ix + sk_c <= w - 6: scr.addstr(iy, ix + sk_c, art, tc | curses.A_BOLD)
        scr.refresh(); time.sleep(0.015)
    return "MISS", int(x), int(y), z

def main(scr):
    curses.curs_set(0); curses.start_color(); curses.use_default_colors()
    for i, c in enumerate([curses.COLOR_CYAN, curses.COLOR_YELLOW, curses.COLOR_RED, curses.COLOR_GREEN, curses.COLOR_MAGENTA], 1): curses.init_pair(i, c, -1)
    dna = CellCheckpointGuard().register_dna("ANTIOCH_SOAP_COW", "VENUS_ALIEN_UNDEAD_V10")
    st = {"php": 3, "mhp": 3, "pw": 4, "mw": 4, "ang": 45, "pwr": 68, "z": 0, "chg": 1, "grid": 100, "shield": False, "plague": 0}
    turn, a_idx, anom = 1, 0, []
    akeys = ["METEOR", "SONNE", "ANTIOCH", "KUH", "MUELL", "JUPITER", "SATURN"]
    anames = ["KOMET", "1 SONNE", "ANTIOCHIA ✝(ó)✝", "KUH-KATAPULT 🐄", "SEUCHEN-MUELL ☣#", "GASRIESE (≡) [1 Ldg]", "RINGPLANET ──●── [1 Ldg]"]
    my, mx = scr.getmaxyx(); w, h = max(76, mx-2), max(22, my-2)
    terrain = make_terrain(w, h)
    ent = {"brutal": {"act": True, "x": 42, "y": 9}, "hare": {"x": w//2, "y": terrain[w//2]-1, "dir": 1, "angry": False},
           "undead": {"act": True, "x": w//3, "y": terrain[w//3]-1}, "alien": {"act": True, "x": (w*2)//3, "y": 6}, "mines": [w//2 - 8, w//2 + 8]}
    msg = random.choice(GRUMBLES)

    while st["php"] > 0 and st["mhp"] > 0:
        my, mx = scr.getmaxyx(); w, h = mx-2, my-2
        if w < 72 or h < 18: curses.endwin(); print("Terminal maximieren!"); return
        if len(terrain) != w: terrain = make_terrain(w, h)
        ent["hare"]["x"] = max(16, min(w - 16, ent["hare"]["x"] + ent["hare"]["dir"] * random.randint(2, 4)))
        if ent["hare"]["x"] <= 17 or ent["hare"]["x"] >= w - 17: ent["hare"]["dir"] *= -1
        ent["hare"]["y"] = terrain[ent["hare"]["x"]] - 1
        if ent["undead"]["act"]: ent["undead"]["x"] = max(16, min(w - 16, ent["undead"]["x"] + random.choice([-1, 0, 1]))); ent["undead"]["y"] = terrain[ent["undead"]["x"]] - 1
        elif random.random() < 0.25: ent["undead"] = {"act": True, "x": random.randint(20, w-20), "y": 10}
        if ent["alien"]["act"]: ent["alien"]["x"] = max(20, min(w - 20, ent["alien"]["x"] + random.choice([-2, 2])))
        elif random.random() < 0.25: ent["alien"] = {"act": True, "x": random.randint(22, w-22), "y": 6}
        if len(ent["mines"]) < 2 and random.random() < 0.3: ent["mines"].append(random.randint(18, w - 18))

        pls = get_planets(w, h, turn); p_y, m_y = terrain[5], terrain[w - 7]; scr.erase()
        scr.addstr(0, 1, f" ZUG {turn} (ATOM IN:{max(0, 12-turn)}) | DU:{st['php']}HP vs MIKA:{st['mhp']}HP | STROM:{st['grid']}% | LDG:{st['chg']} "[:w-2], curses.color_pair(4)|curses.A_BOLD)
        scr.addstr(1, 2, f"2.5D | Z:{st['z']:+d} ([A]/[D]) | E-Schild:{'AN' if st['shield'] else 'AUS'} | Seuche:{st['plague']} | DNA:[{dna[:6]}]"[:w-4])
        for p in pls:
            sk = (h - p["y"]) // 5
            if 4 < p["x"] + sk < w-6 and 3 < p["y"] < terrain[p["x"]]-1: scr.addstr(p["y"], p["x"] + sk - len(p["art"])//2, p["art"], curses.color_pair(p["col"])|curses.A_BOLD)
        for a in anom:
            ax, ay = int(a["x"]), int(a["y"]); sk = (h - ay) // 5
            if 4 < ax + sk < w-6: scr.addstr(ay, ax + sk - 2, "((◉))", curses.color_pair(3)|curses.A_BOLD)
        if ent["alien"]["act"] and 5 < ent["alien"]["x"] + (h-ent["alien"]["y"])//5 < w-8: scr.addstr(ent["alien"]["y"], ent["alien"]["x"] + (h-ent["alien"]["y"])//5 - 3, "<^>(V)", curses.color_pair(5)|curses.A_BOLD)
        if ent["brutal"]["act"] and 6 < ent["brutal"]["x"] + (h-ent["brutal"]["y"])//5 < w-14: scr.addstr(ent["brutal"]["y"], ent["brutal"]["x"] + (h-ent["brutal"]["y"])//5 - 6, "[BRUTALTRUPP]", curses.color_pair(3)|curses.A_BOLD)
        for x in range(2, w - 6):
            ty = terrain[x]
            for fy in range(ty, h - 2):
                sk = (h - fy) // 5
                if x + sk < w - 2: scr.addstr(fy, x + sk, ("╲" if x > 0 and terrain[x] > terrain[x-1] else ("╱" if x < w-1 and terrain[x] > terrain[x+1] else "▄")) if fy == ty else "▓", curses.color_pair(4 if fy == ty else 1))
        for sm in ent["mines"]:
            sy = terrain[sm] - 1; sk = (h - sy) // 5
            if 3 < sm + sk < w - 6: scr.addstr(sy, sm + sk - 2, "~[O]~", curses.color_pair(1)|curses.A_BOLD)
        if ent["undead"]["act"] and 3 < ent["undead"]["x"] + (h-ent["undead"]["y"])//5 < w-6: scr.addstr(ent["undead"]["y"], ent["undead"]["x"] + (h-ent["undead"]["y"])//5 - 2, "[†_†]", curses.color_pair(4)|curses.A_BOLD)
        hx, hy = ent["hare"]["x"], ent["hare"]["y"]; hsk = (h - hy) // 5
        if 3 <= hy - 1 and hx + hsk < w - 7:
            hc = curses.color_pair(3) if ent["hare"]["angry"] else curses.color_pair(2)
            scr.addstr(hy - 1, hx + hsk, "(\\_/)", hc|curses.A_BOLD); scr.addstr(hy, hx + hsk, "(ò.ó)" if ent["hare"]["angry"] else "(o.o)", hc|curses.A_BOLD)
        p_sk, m_sk = (h - p_y) // 5, (h - m_y) // 5
        scr.addstr(p_y - 1, 4 + p_sk, "◢■◣", curses.color_pair(1)|curses.A_BOLD); scr.addstr(m_y - 1, min(w-5, w - 9 + m_sk), "◢■◣", curses.color_pair(3)|curses.A_BOLD)
        for i in range(st["pw"]):
            wy = terrain[11] - 1 - i; wsk = (h - wy) // 5
            if wy > 2: scr.addstr(wy, 10 + wsk, "║║", curses.color_pair(1)|curses.A_BOLD)
        if st["shield"]:
            for i in range(5):
                wy = terrain[11] - 1 - i; wsk = (h - wy) // 5
                if wy > 2: scr.addstr(wy, 13 + wsk, ")))", curses.color_pair(5)|curses.A_BOLD)
        for i in range(st["mw"]):
            wy = terrain[w-12] - 1 - i; wsk = (h - wy) // 5
            if wy > 2: scr.addstr(wy, min(w-4, w - 13 + wsk), "║║", curses.color_pair(3)|curses.A_BOLD)
        scr.addstr(2, 2, msg[:w-4], curses.color_pair(2)|curses.A_BOLD)
        scr.addstr(h - 2, 2, f" Winkel:{st['ang']}° | Schub:{st['pwr']}% | Z:{st['z']:+d} | [TAB] {anames[a_idx]} "[:w-4])
        scr.addstr(h - 1, 2, " [SPACE] Feuern | [B] Mauer (+1) | [E] E-Schild | [Q] Kill-Switch "[:w-4]); scr.refresh()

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
            if not st["shield"] and st["grid"] < 20: msg = "*Hrmph.* No bloody power left!"; continue
            st["shield"] = not st["shield"]; msg = "*Bzzzz!* E-Shield up (-20% grid/turn)."; continue
        done = False
        if k in (ord('b'), ord('B')):
            if st["pw"] < 5: st["pw"] += 1; beep_fx("HIT"); msg = "*Grunts* Wall patched (+1). Och aye!"; done = True
            else: msg = "*Snort.* Wall's full, ye wee bampot!"
        elif k == ord(' '):
            sel = akeys[a_idx]
            if sel in ("JUPITER", "SATURN") and st["chg"] <= 0: msg = "*Wheeze.* No charge! Hit MIKA's wall first!"; continue
            if sel in ("JUPITER", "SATURN"): st["chg"] -= 1
            res, hx, hy, fz = shoot(scr, w, h, 14, p_y - 2, st["ang"], st["pwr"], st["z"], sel, st["pw"], st["mw"], st["shield"], pls, anom, ent, terrain)
            beep_fx("HIT")
            if res == "HARE":
                if sel == "ANTIOCH": ent["hare"]["angry"] = False; st["mhp"] -= 1; msg = "1... 2... 5 – DREI, SIR! Antiochia-Bombe erlegt den Killerhasen! (-1 HP MIKA)"
                else: ent["hare"]["angry"] = True; st["php"] -= 1; st["pw"] = max(0, st["pw"]-2); msg = "KILLERHASE (ò.ó) GREIFT AN! *Squeak-CHOMP!* (-1 HP & -2 Mauer!)"
            elif res == "SOAP_MINE": st["ang"] = random.randint(20, 75); st["pwr"] = random.randint(30, 90); msg = "SEIFENMINE ~[O]~ EXPLODIERT! *Squelch-SLIP!* Ziel verstellt!"
            elif res == "UNDEAD":
                if random.random() < 0.5: st["chg"] += 2; st["pw"] = min(5, st["pw"]+1); msg = "UNTOTER [†_†] RUECKBLEIB-BONUS: +2 Ladungen & +1 Mauer!"
                else: st["php"] -= 1; msg = "UNTOTER [†_†] HAT SCHLECHTE LAUNE: *Groan-BITE!* (-1 HP)"
            elif res == "ALIEN": st["grid"] = 100; st["chg"] += 1; msg = "VENUS-ALIEN-INDIANER <^>(V): Strom 100% & +1 Ladung!"
            elif res == "BRUTAL": anom.clear(); st["mw"] = max(0, st["mw"]-2); st["chg"] += 2; msg = "BRUTALTRUPP: 'ICH BIN DER BRUTALTRUPP!' -> Singularitaeten weg!"
            elif res.startswith("MWALL"):
                u = res.split(":")[1]; dmg = 5 if u=="ANTIOCH" else (4 if u in ("SATURN", "KUH") else (3 if u=="JUPITER" else 1))
                st["mw"] = max(0, st["mw"]-dmg); st["chg"] += 1
                if u in ("KUH", "MUELL"): st["plague"] = 3; msg = f"MUUUH / SEUCHE! Mauer -{dmg} & 3 Zuege Seuchen-Malus!"
                else: msg = f"SCHILD-TREFFER (-{dmg})! +1 Ladung | {random.choice(GRUMBLES)}"
            elif res == "MIKA": st["mhp"] -= 1; msg = "TREFFER AUF MIKA! (-1 HP) *Cheering in Scottish*"
            else: msg = random.choice(GRUMBLES)
            done = True

        if done and st["mhp"] > 0:
            time.sleep(0.35); turn += 1
            if st["plague"] > 0: st["plague"] -= 1; st["mw"] = max(0, st["mw"] - 1); msg += " | SEUCHE FRISST AN MIKAS MAUER (-1)!"
            if st["shield"]:
                st["grid"] -= 20
                if st["grid"] <= 0: st["grid"] = 0; st["shield"] = False; msg += " | *Fizzle* E-Schild tot!"
            else: st["grid"] = min(100, st["grid"] + 15)
            if turn >= 12 and turn % 2 == 0:
                beep_fx("NUKE"); blast_crater(terrain, w // 2, 14, 6, h - 2); st["pw"] = max(0, st["pw"] - 2); st["mw"] = max(0, st["mw"] - 2)
                msg += " | ☢ ATOM-PENALTY (ZUG 12+): Fallout verwuestet das Relief!"
            if st["mw"] == 0 and random.random() < 0.45: st["mw"] += 1; msg += " | *Mutter* MIKA flickt ihre Mauer."
            else:
                rm, _, _, _ = shoot(scr, w, h, w-14, terrain[w-7]-2, random.randint(120, 148), random.randint(55, 88), random.choice([-1, 0, 0, 1]), "METEOR", st["pw"], st["mw"], st["shield"], pls, anom, ent, terrain)
                if rm.startswith("PSHIELD"): beep_fx("HIT"); msg += " | *ZAP!* E-Schild verdampft MIKAs Schuss!"
                elif rm.startswith("PWALL"): st["pw"] = max(0, st["pw"]-1); beep_fx("HIT"); msg += " | *CRACK!* Mauer -1!"
                elif rm.startswith("PLAYER"): st["php"] -= 1; beep_fx("HIT"); msg += " | " + random.choice(GRUMBLES)

    scr.erase(); et = "VICTORY! *Bagpipes playing*" if st["mhp"] <= 0 else "DEFEAT! *Loud British Sigh*"
    scr.addstr(h//2, max(2, (w-len(et))//2), et, curses.A_BOLD); scr.addstr(h//2+2, max(2, (w-30)//2), "Taste druecken..."); scr.refresh(); scr.getch()

if __name__ == "__main__":
    curses.wrapper(main)
