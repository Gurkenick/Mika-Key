import curses
import time
import math
import random
from mika_core.cell_guard import CellCheckpointGuard

QUOTES = [
    "BRUTALTRUPP: 'Macht das Tor frei! ICH BIN DER BRUTALTRUPP!'",
    "BRUTALTRUPP: 'Ihr sucht den Brutaltrupp? ICH BIN DER BRUTALTRUPP!'"
]

def get_planets(w, h, t):
    cx, cy = w // 2, h // 2
    specs = [
        ("●", 2, 1.1, w * 0.16, h * 0.18, 0.45, 0.0),
        ("•", 3, 0.9, w * 0.24, h * 0.22, 0.32, -1.0),
        ("(≡)", 2, 2.6, w * 0.32, h * 0.26, 0.18, 1.0),
        ("──●──", 5, 2.1, w * 0.38, h * 0.28, 0.12, 0.0)
    ]
    pls = []
    for i, (art, col, m, rx, ry, s, z) in enumerate(specs):
        px = int(round(cx + math.cos(t * s + i * 1.55) * rx))
        py = int(round(cy + math.sin(t * s + i * 1.55) * ry * 0.75))
        pls.append({"art": art, "col": col, "m": m, "x": px, "y": py, "z": z})
    conj = math.hypot(pls[2]["x"] - pls[3]["x"], pls[2]["y"] - pls[3]["y"]) < w * 0.18
    return pls, ("KONJUNKTION" if conj else "QUADRATUR"), (0.002 if conj else 0.006)

def get_hint(w, h, sx, sy, ang, pwr, pls, anom):
    rad = math.radians(ang)
    vx, vy = math.cos(rad) * pwr * 0.060, -math.sin(rad) * pwr * 0.035
    x, y, pts = float(sx), float(sy), []
    for st in range(18):
        for b in pls + anom:
            rx, ry = b["x"] - x, b["y"] - y
            dsq = rx * rx + ry * ry
            if 2.5 < dsq < 260.0:
                d = math.sqrt(dsq)
                p = (b["m"] * 0.11) / dsq
                vx += p * (rx / d)
                vy += p * (ry / d)
        vy += 0.034
        x += vx
        y += vy
        if st % 2 == 0 and 2 <= int(x) <= w - 4 and 3 <= int(y) <= h - 4:
            pts.append((int(round(x)), int(round(y))))
    return pts

def shoot(scr, w, h, sx, sy, ang, pwr, z_aim, ammo, pw, mw, pls, anom, noise, brutal, weird, bh):
    rad = math.radians(ang)
    vx, vy, vz = math.cos(rad) * pwr * 0.060, -math.sin(rad) * pwr * 0.035, z_aim * 0.04
    x, y, z, tk, tr = float(sx), float(sy), 0.0, 0, []
    while 2 <= x <= w - 3 and 2 <= y <= h - 3:
        tk += 1
        vx += random.uniform(-noise, noise)
        vy += random.uniform(-noise * 0.6, noise * 0.6)
        if ammo == "SONNE" and tk == 26:
            f = random.choice(["SMBH", "NS", "DWARF"])
            if f == "SMBH":
                anom.append({"x": x, "y": y, "z": z, "m": 4.8, "t": "SMBH"})
                return "SMBH", int(x), int(y), z
            if f == "NS":
                anom.append({"x": x, "y": y, "z": z, "m": 2.2, "t": "NS"})
                vx *= 1.45
                ammo = "JET"
            else:
                return "DWARF", int(x), int(y), z
        for b in pls + anom:
            rx, ry, rz = b["x"] - x, b["y"] - y, b["z"] - z
            dsq = rx * rx + ry * ry + rz * rz
            if 2.5 < dsq < 280.0:
                d = math.sqrt(dsq)
                p = (b["m"] * 0.11) / dsq
                vx += p * (rx / d)
                vy += p * (ry / d)
                vz += p * (rz / d)
        vy += 0.034
        x += vx
        y += vy
        z = max(-5.0, min(5.0, z + vz))
        ix, iy = int(round(x)), int(round(y))
        if brutal["act"] and abs(ix - brutal["x"]) <= 5 and abs(iy - brutal["y"]) <= 2:
            brutal["act"] = False
            return "BRUTAL", ix, iy, z
        if weird["act"] and abs(ix - weird["x"]) <= 3 and abs(iy - weird["y"]) <= 2:
            weird["act"] = False
            return "WEIRD", ix, iy, z
        if iy >= h - 6 and abs(z) <= (2.6 if ammo == "SATURN" else 1.6):
            if w - 14 <= ix <= w - 10 and mw > 0: return f"MWALL:{ammo}", ix, iy, z
            if w - 8 <= ix <= w - 5: return "MIKA", ix, iy, z
            if 9 <= ix <= 13 and pw > 0: return "PWALL", ix, iy, z
            if 4 <= ix <= 7: return "PLAYER", ix, iy, z
        tr.append((ix, iy))
        tr = tr[-7:]
        tc = curses.color_pair(5 if ammo in ("SATURN", "JUPITER") else (2 if ammo in ("SONNE", "JET") else 1))
        for i_t, (tx, ty) in enumerate(tr[:-1]):
            if 2 <= tx <= w - 4 and 3 <= ty <= h - 4:
                scr.addstr(ty, tx, "✦" if i_t >= len(tr) - 3 else "·", tc | curses.A_BOLD)
        sym = {"SATURN": "──●──", "JUPITER": "(≡)", "SONNE": "(☼)", "JET": "◈"}.get(ammo, "●" if z <= 1.0 else "•")
        if 2 <= ix <= w - 6:
            scr.addstr(iy, ix, sym, tc | curses.A_BOLD)
        scr.refresh()
        time.sleep(0.006 if bh else 0.015)
    return "MISS", int(x), int(y), z

def main(scr):
    curses.curs_set(0); curses.start_color(); curses.use_default_colors()
    for i, c in enumerate([curses.COLOR_CYAN, curses.COLOR_YELLOW, curses.COLOR_RED, curses.COLOR_GREEN, curses.COLOR_MAGENTA], 1):
        curses.init_pair(i, c, -1)
    dna = CellCheckpointGuard().register_dna("COSMOS_3D", "SCHEMATIC_V6")
    st = {"php": 3, "mhp": 3, "pw": 4, "mw": 4, "ang": 45, "pwr": 68, "z": 0, "chg": 0, "bh": False}
    turn, a_idx, anom = 1, 0, []
    akeys = ["METEOR", "SONNE", "JUPITER", "SATURN"]
    anames = ["KOMET (Frei)", "1 SONNENMASSE (Ungewiss!)", "GASRIESE (≡) [1 Ladung]", "RINGPLANET ──●── [1 Ladung]"]
    brutal, weird = {"act": False, "x": 40, "y": 10}, {"act": True, "x": 50, "y": 8}
    msg = "Bahnstruktur zeigt die Richtung – jede Sonnenmasse birgt ihr eigenes Schicksal!"

    while st["php"] > 0 and st["mhp"] > 0:
        my, mx = scr.getmaxyx(); w, h = mx - 2, my - 2
        if w < 68 or h < 18: curses.endwin(); print("Bitte Terminal maximieren (mind. 72x20)!"); return
        pls, cmode, noise = get_planets(w, h, turn)
        hints = get_hint(w, h, 13, h - 5, st["ang"], st["pwr"], pls, anom)
        if not brutal["act"] and random.random() < 0.25:
            brutal = {"act": True, "x": random.randint(w // 3, w * 2 // 3), "y": random.randint(5, h - 8)}; msg = random.choice(QUOTES)
        if not weird["act"] and random.random() < 0.45:
            weird = {"act": True, "x": random.randint(w // 4, w * 3 // 4), "y": random.randint(4, h - 7)}

        scr.erase()
        scr.addstr(0, 1, f" ZUG {turn} | {cmode} | DU:{st['php']}HP (Mauer:{st['pw']}) vs MIKA:{st['mhp']}HP (Mauer:{st['mw']}) "[:w-2], curses.color_pair(4) | curses.A_BOLD)
        scr.addstr(1, 2, f"Planeten-Ladung: {st['chg']} | 3D-Tiefe Z: {st['z']:+d} ([A]/[D]) | DNA:[{dna[:8]}]")
        scr.addstr(h - 3, 2, "═" * (w - 4))
        for hx, hy in hints: scr.addstr(hy, hx, "·", curses.color_pair(1) | curses.A_DIM)
        for p in pls:
            if 4 < p["x"] < w - 6 and 3 < p["y"] < h - 4: scr.addstr(p["y"], p["x"] - len(p["art"]) // 2, p["art"], curses.color_pair(p["col"]) | curses.A_BOLD)
        for a in anom:
            ax, ay = int(a["x"]), int(a["y"])
            if 4 < ax < w - 6 and 3 < ay < h - 4:
                s = "((◉))" if a["t"] == "SMBH" else "(●)"
                scr.addstr(ay, ax - len(s) // 2, s, curses.color_pair(3) | curses.A_BOLD)
        if weird["act"] and 3 < weird["x"] < w - 5 and 3 < weird["y"] < h - 4: scr.addstr(weird["y"], weird["x"] - 1, "✦?✦", curses.color_pair(2) | curses.A_BOLD)
        if brutal["act"] and 6 < brutal["x"] < w - 9 and 3 < brutal["y"] < h - 4: scr.addstr(brutal["y"], brutal["x"] - 6, "[BRUTALTRUPP]", curses.color_pair(3) | curses.A_BOLD)
        scr.addstr(h - 4, 4, "◢■◣", curses.color_pair(1) | curses.A_BOLD); scr.addstr(h - 4, w - 8, "◢■◣", curses.color_pair(3) | curses.A_BOLD)
        for i in range(st["pw"]): scr.addstr(h - 4 - i, 10, "║║", curses.color_pair(1) | curses.A_BOLD)
        for i in range(st["mw"]): scr.addstr(h - 4 - i, w - 12, "║║", curses.color_pair(3) | curses.A_BOLD)
        scr.addstr(2, 2, msg[:w-4], curses.color_pair(2) | curses.A_BOLD)
        scr.addstr(h - 2, 2, f" Winkel:{st['ang']}° | Schub:{st['pwr']}% | Z:{st['z']:+d} | [TAB] {anames[a_idx]} "[:w-4])
        scr.addstr(h - 1, 2, f" [SPACE] Feuern | [B] Mauer (+1) | [Y] Benny-Hill:{'AN' if st['bh'] else 'AUS'} | [Q] Kill-Switch "[:w-4]); scr.refresh()

        k = scr.getch()
        if k in (ord('q'), ord('Q'), 27): return
        elif k == curses.KEY_UP: st["ang"] = min(82, st["ang"] + 3); continue
        elif k == curses.KEY_DOWN: st["ang"] = max(15, st["ang"] - 3); continue
        elif k == curses.KEY_RIGHT: st["pwr"] = min(98, st["pwr"] + 3); continue
        elif k == curses.KEY_LEFT: st["pwr"] = max(25, st["pwr"] - 3); continue
        elif k in (ord('a'), ord('A')): st["z"] = max(-4, st["z"] - 1); continue
        elif k in (ord('d'), ord('D')): st["z"] = min(4, st["z"] + 1); continue
        elif k in (ord('y'), ord('Y')): st["bh"] = not st["bh"]; msg = "BENNY-HILL-ZEITRAFFER!" if st["bh"] else "Ruhiger Kosmos-Flow."; continue
        elif k in (9, ord('w'), ord('W')): a_idx = (a_idx + 1) % len(akeys); continue
        done = False
        if k in (ord('b'), ord('B')):
            if st["pw"] < 5: st["pw"] += 1; msg = "Schutzschild verstaerkt (+1)!"; done = True
            else: msg = "Maximum erreicht!"
        elif k == ord(' '):
            sel = akeys[a_idx]
            if sel in ("JUPITER", "SATURN") and st["chg"] <= 0: msg = "KEINE LADUNG! Triff MIKAs Schild oder ✦?✦!"; continue
            if sel in ("JUPITER", "SATURN"): st["chg"] -= 1
            res, _, _, fz = shoot(scr, w, h, 13, h - 5, st["ang"], st["pwr"], st["z"], sel, st["pw"], st["mw"], pls, anom, noise, brutal, weird, st["bh"])
            if res == "BRUTAL": anom.clear(); st["mw"] = max(0, st["mw"] - 2); st["chg"] += 2; msg = "BRUTALTRUPP: 'ICH BIN DER BRUTALTRUPP!' -> Singularitaeten weg & +2 Ladungen!"
            elif res == "WEIRD":
                c = random.choice(["CHG", "WALL", "WIND", "CRACK"])
                if c == "CHG": st["chg"] += 2; msg = "BONUS: +2 Planeten-Ladungen!"
                elif c == "WALL": st["pw"] = min(5, st["pw"] + 2); msg = "BONUS: Schutzschild +2!"
                elif c == "WIND": st["ang"] = max(20, min(75, st["ang"] + random.choice([-12, 12]))); msg = "MALUS: Winkel verstellt!"
                else: st["pw"] = max(0, st["pw"] - 1); msg = "MALUS: 1 Mauerschicht zerfallen!"
            elif res.startswith("MWALL"):
                u = res.split(":")[1]; dmg = 4 if u == "SATURN" else (3 if u in ("JUPITER", "JET") else 1)
                st["mw"] = max(0, st["mw"] - dmg); st["chg"] += 1; msg = f"SCHILD-TREFFER (-{dmg})! +1 Planeten-Ladung!"
            elif res == "MIKA": st["mhp"] -= 1; msg = f"3D-TREFFER AUF MIKA (Z={fz:.1f})! (-1 HP)"
            elif res == "SMBH": msg = "KOLLAPS! Sonnenmasse wurde zum SUPERMASSEREICHEN SCHWARZEN LOCH ((◉))!"
            elif res == "DWARF": msg = "VERGLUEHT: Sonnenmasse endete als Weisser Zwerg."
            else: msg = f"Vorbeigeflogen (Tiefe Z={fz:.1f})."
            done = True

        if done and st["mhp"] > 0:
            time.sleep(0.35); turn += 1
            if st["mw"] == 0 and random.random() < 0.45: st["mw"] += 1; msg += " | MIKA zieht Schild hoch!"
            else:
                rm, _, _, _ = shoot(scr, w, h, w - 14, h - 5, random.randint(120, 148), random.randint(55, 88), random.choice([-1, 0, 0, 1]), "METEOR", st["pw"], st["mw"], pls, anom, noise, brutal, weird, st["bh"])
                if rm == "PWALL": st["pw"] = max(0, st["pw"] - 1); msg += " | MIKAs Komet trifft Schild (-1)!"
                elif rm == "PLAYER": st["php"] -= 1; msg += " | MIKA wagt Risiko & trifft dich (-1 HP)!"

    scr.erase(); et = "SIEG IM SCHEMATISCHEN KOSMOS!" if st["mhp"] <= 0 else "MIKA HAT DAS DUELL GEWONNEN!"
    scr.addstr(h // 2, max(2, (w - len(et)) // 2), et, curses.A_BOLD); scr.addstr(h // 2 + 2, max(2, (w - 30) // 2), "Taste druecken..."); scr.refresh(); scr.getch()

if __name__ == "__main__": curses.wrapper(main)
