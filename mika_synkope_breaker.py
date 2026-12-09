import curses
import time
import math
import random
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.cosmos_engine import CosmicSpacetimeEngine
from mika_core.evolution_spiral import CosmicEvolutionSpiral

MAX_SESSION_SEC = 30 * 60

def open_focus_menu(stdscr, max_y, max_x, dna, state, elapsed_sec, spiral):
    stdscr.nodelay(False)
    box_w, box_h = 64, 16
    sy, sx = max(1, (max_y - box_h) // 2), max(1, (max_x - box_w) // 2)
    win = curses.newwin(box_h, box_w, sy, sx)
    msg = ""
    rem_min = max(0, int((MAX_SESSION_SEC - elapsed_sec) // 60))
    info = spiral.get_current_stage_info()

    while True:
        win.erase()
        win.box()
        win.addstr(1, 3, "=== MIKA KOSMOS- & VING-TSUN FOKUS-MENUE ===", curses.A_BOLD)
        win.addstr(2, 3, f"Fokus-Punkte: {state['credits']} | Station: {info['stage']}/8 | Rest: {rem_min}m")
        win.addstr(4, 3, "[1] Zentrallinien-Fokus (+15% Harmonie)   - 200 Pkt")
        win.addstr(5, 3, "[2] Gleichzeitigkeit (+3 Deflektor-Breite) - 250 Pkt")
        win.addstr(6, 3, "[3] Honigtopf-Schutzlinie spannen          - 300 Pkt")
        win.addstr(7, 3, "[4] Brutaltrupp-Durchschlag (x3)            - 350 Pkt")
        win.addstr(9, 3, "[P / SPACE] Reise fortsetzen  |  [Q] Kill-Switch")
        if msg:
            win.addstr(11, 3, msg[:box_w-6], curses.A_BOLD)
        win.addstr(13, 3, info['whisper'][:box_w-6])
        win.refresh()

        k = win.getch()
        if k in (ord('p'), ord('P'), ord(' '), 27):
            stdscr.nodelay(True)
            return "RESUME"
        elif k in (ord('q'), ord('Q')):
            return "QUIT"
        elif k == ord('1') and state['credits'] >= 200:
            state['credits'] -= 200
            state['focus'] = min(0.85, state['focus'] + 0.15)
            msg = "FOKUS GESCHAERFT: Kosmische Resonanz steigt!"
        elif k == ord('2') and state['credits'] >= 250:
            state['credits'] -= 250
            state['p_w'] = min(22, state['p_w'] + 3)
            msg = "GLEICHZEITIGKEIT: Deflektor erweitert!"
        elif k == ord('3') and state['credits'] >= 300:
            state['credits'] -= 300
            state['honeypot'] = True
            msg = "SCHUTZ: Honigtopf-Linie gespannt!"
        elif k == ord('4') and state['credits'] >= 350:
            state['credits'] -= 350
            state['brutal_hits'] += 3
            msg = "DURCHSCHLAG: Brutaltrupp (x3) bereit!"

def play_match(stdscr, match_num: int, dna: str, state: dict, session_start: float, spiral: CosmicEvolutionSpiral):
    curses.curs_set(0)
    stdscr.nodelay(True)
    curses.mousemask(curses.ALL_MOUSE_EVENTS | curses.REPORT_MOUSE_POSITION)

    max_y, max_x = stdscr.getmaxyx()
    w, h = max_x - 2, max_y - 2
    if w < 50 or h < 18:
        return "SMALL", 0, 0

    stage_info = spiral.get_current_stage_info()
    p_x, m_w, m_y = float((w - state['p_w']) // 2), max(8, w // 8), 3
    m_x = float((w - m_w) // 2)
    mid_y, center_x = h // 2, w // 2
    cosmos = CosmicSpacetimeEngine(float(center_x), float(mid_y), 1.4 + stage_info['stage'] * 0.15)
    cosmos.dimension = state['dim']

    ball_x, ball_y = float(center_x - 6), float(mid_y + 3)
    dx, dy, last_hitter, trail = 0.36, 0.28, "PLAYER", []
    bricks = {(c, r): 1 for r in range(mid_y - 2, mid_y + 3) for c in range(4, w - 4, 3) if abs(c - center_x) > 3 or r != mid_y}
    drops, boost_charged, mini_cursor, mini_dir = [], False, 0.0, 1.0
    p_score, m_score, lives = 0, 0, 3
    banner = stage_info['whisper']

    while True:
        elapsed = time.time() - session_start
        if elapsed >= MAX_SESSION_SEC:
            return "TIME_LIMIT", p_score, m_score

        max_y, max_x = stdscr.getmaxyx()
        w, h = max_x - 2, max_y - 2
        p_y, p_w, center_x, mid_y = h - 3, state['p_w'], w // 2, h // 2
        cosmos.cx, cosmos.cy = float(center_x), float(mid_y)
        stage_info = spiral.get_current_stage_info()
        rival_name = "MIKA" if stage_info['mika_revealed'] else "???"

        key = stdscr.getch()
        if key in (ord('m'), ord('M'), ord('p'), ord('P'), 27):
            if open_focus_menu(stdscr, max_y, max_x, dna, state, elapsed, spiral) == "QUIT":
                return "QUIT", p_score, m_score
        elif key in (ord('d'), ord('D')):
            state['dim'] = cosmos.toggle_dimension()
            banner = f"DIMENSIONS-SPRUNG: Ebene {state['dim']} ({'Anziehung' if state['dim']==1 else 'Spiegel-Echo'})"
        elif key == curses.KEY_MOUSE:
            try:
                _, mx, _, _, _ = curses.getmouse()
                p_x = max(2.0, min(float(w - p_w - 2), float(mx - p_w // 2)))
            except Exception:
                pass
        elif key in (curses.KEY_LEFT, ord('a'), ord('A')):
            p_x = max(2.0, p_x - 2.4)
        elif key in (curses.KEY_RIGHT, ord('d'), ord('D')):
            p_x = min(float(w - p_w - 2), p_x + 2.4)
        elif key == ord(' '):
            if 8 <= int(mini_cursor) <= 13:
                boost_charged = True
                banner = "KOSMISCHE SYNKOPE GELADEN! Swing-By bereit!"

        mini_cursor += mini_dir * 0.60
        if mini_cursor >= 20 or mini_cursor <= 0:
            mini_dir = -mini_dir

        progress = min(1.0, elapsed / MAX_SESSION_SEC)
        exp_factor = math.exp(progress * 2.2) - 1.0
        ai_spd = min(0.95, 0.32 + (exp_factor * 0.08))
        tick_delay = max(0.008, 0.022 - (exp_factor * 0.0018))

        if m_x < ball_x - m_w / 2.0:
            m_x = min(float(w - m_w - 2), m_x + ai_spd)
        elif m_x > ball_x - m_w / 2.0:
            m_x = max(2.0, m_x - ai_spd)

        dx, dy, swing_by = cosmos.compute_gravity_assist(ball_x, ball_y, dx, dy)
        if swing_by and last_hitter == "PLAYER":
            p_score += 35
            state['credits'] += 35
            banner = "SWING-BY KATAPULT! +35 Raumzeit-Fokus!"

        dx, dy = max(-0.85, min(0.85, dx)), max(-0.78, min(0.78, dy))
        if abs(dy) < 0.18:
            dy = 0.22 if dy >= 0 else -0.22

        trail.append((int(round(ball_x)), int(round(ball_y))))
        if len(trail) > (5 if stage_info['stage'] >= 4 else 3):
            trail.pop(0)

        nx, ny = ball_x + dx, ball_y + dy
        if nx <= 2 or nx >= w - 3:
            dx = -dx
            nx = max(2.1, min(w - 3.1, nx))

        if int(round(ny)) == p_y and int(round(p_x)) - 1 <= int(round(nx)) <= int(round(p_x)) + p_w:
            off = (nx - (p_x + p_w / 2.0)) / (p_w / 2.0)
            mult = 1.38 if boost_charged else (1.0 + exp_factor * 0.04)
            dx = max(-0.82, min(0.82, off * 0.62 * mult))
            dy = -min(0.75, max(0.28, abs(dy) * mult))
            if abs(nx - center_x) <= 3:
                p_score += 25
                state['credits'] += 25
                banner = "ZENTRALLINIE IM EINKLANG! +25 Fokus!"
            boost_charged, ny, last_hitter = False, p_y - 0.5, "PLAYER"

        if int(round(ny)) == m_y and int(round(m_x)) - 1 <= int(round(nx)) <= int(round(m_x)) + m_w:
            off = (nx - (m_x + m_w / 2.0)) / (m_w / 2.0)
            dx, dy, ny, last_hitter = max(-0.80, min(0.80, off * 0.65)), max(0.28, abs(dy)), m_y + 0.5, rival_name

        bx, by = int(round(nx)), int(round(ny))
        for (cx, cy) in list(bricks.keys()):
            if cy == by and cx <= bx <= cx + 1:
                if state['brutal_hits'] > 0 and last_hitter == "PLAYER":
                    state['brutal_hits'] -= 1
                else:
                    dy = -dy
                del bricks[(cx, cy)]
                if last_hitter == "PLAYER":
                    gain = 100 if random.random() < state['focus'] else 40
                    p_score += gain
                    state['credits'] += gain
                    if random.random() < 0.24:
                        drops.append([float(cx), float(cy), "*"])
                else:
                    m_score += 40
                break

        for d in drops[:]:
            d[1] += 0.20
            if int(round(d[1])) == p_y and int(round(p_x)) <= int(round(d[0])) <= int(round(p_x)) + p_w:
                eff = random.choice(["FOKUS", "DIM_SHIFT", "HONIGTOPF", "BRUTAL"])
                if eff == "FOKUS":
                    state['credits'] += 150
                    banner = "KOSMISCHES ECHO: +150 Fokus-Punkte!"
                elif eff == "DIM_SHIFT":
                    state['dim'] = cosmos.toggle_dimension()
                    banner = f"DIMENSIONS-VERSCHIEBUNG: Ebene {state['dim']}!"
                elif eff == "HONIGTOPF":
                    state['honeypot'] = True
                    banner = "SCHUTZFELD: Honigtopf-Linie gespannt!"
                elif eff == "BRUTAL":
                    state['brutal_hits'] += 2
                    banner = "STERNEN-DURCHSCHLAG: Brutaltrupp (+2)!"
                drops.remove(d)
            elif d[1] >= h - 1:
                drops.remove(d)

        if ny <= 2:
            if stage_info['stage'] == 3:
                dy, ny = abs(dy) * 1.15, 3.5
                banner = "SONNEN-BARRIERE! Zu heiss – die Korona wirft dich zurueck zur Venus!"
            else:
                p_score += 250
                state['credits'] += 250
                banner = f"DURCHBRUCH AN {rival_name} VORBEI! +250!"
                ball_x, ball_y, dx, dy = float(center_x - 6), float(mid_y + 3), random.choice([-0.35, 0.35]), 0.28
                trail.clear()
            continue

        if ny >= h - 2:
            if state['honeypot']:
                state['honeypot'], dy, ny = False, -abs(dy), h - 3.5
                banner = "HONIGTOPF HAT DEN IMPULS AUFGEFANGEN!"
            else:
                m_score += 150
                lives -= 1
                if lives <= 0:
                    return "FINISHED", p_score, m_score
                ball_x, ball_y, dx, dy = float(center_x - 6), float(mid_y + 3), random.choice([-0.35, 0.35]), -0.28
                trail.clear()
            continue

        ball_x, ball_y = nx, ny
        if not bricks:
            bricks = {(c, r): 1 for r in range(mid_y - 2, mid_y + 3) for c in range(4, w - 4, 3) if abs(c - center_x) > 3 or r != mid_y}

        stdscr.erase()
        rem_s = max(0, int(MAX_SESSION_SEC - elapsed))
        hdr = f" {stage_info['location']} ({rem_s//60:02d}:{rem_s%60:02d}) | DU:{p_score} vs {rival_name}:{m_score} | DIM:{state['dim']} "
        stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
        stdscr.addstr(0, 1, hdr[:w-2])
        stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)

        for y in range(1, h):
            stdscr.addstr(y, 1, "┃")
            stdscr.addstr(y, w - 2, "┃")
            if y % 2 == 0 and y != mid_y:
                stdscr.addstr(y, center_x, "┊")
        stdscr.addstr(1, 1, "┏" + "━" * (w - 4) + "┓")

        stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
        stdscr.addstr(mid_y, center_x - 1, "(O)" if state['dim'] == 1 else "{*}")
        stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)

        stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
        stdscr.addstr(m_y, int(round(m_x)), "▀" * m_w)
        stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

        stdscr.attron(curses.color_pair(2))
        for (cx, cy) in bricks.keys():
            if cy < h - 4 and cx < w - 3:
                stdscr.addstr(cy, cx, "[]")
        stdscr.attroff(curses.color_pair(2))

        for dx_p, dy_p, sym in drops:
            if int(round(dy_p)) < h - 1:
                stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
                stdscr.addstr(int(round(dy_p)), int(round(dx_p)), f"({sym})")
                stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)

        if state['honeypot']:
            stdscr.attron(curses.color_pair(4))
            stdscr.addstr(h - 2, 2, "~" * (w - 4))
            stdscr.attroff(curses.color_pair(4))

        p_col = curses.color_pair(2) if boost_charged else curses.color_pair(1)
        stdscr.attron(p_col | curses.A_BOLD)
        stdscr.addstr(p_y, int(round(p_x)), "▄" * p_w)
        stdscr.attroff(p_col | curses.A_BOLD)

        b_col = curses.color_pair(3) if state['brutal_hits'] > 0 else (curses.color_pair(1) if last_hitter == "PLAYER" else curses.color_pair(3))
        for idx_t, (tx, ty) in enumerate(trail):
            if 1 < ty < h - 1 and 1 < tx < w - 2:
                stdscr.addstr(ty, tx, "✦" if (stage_info['stage'] >= 4 and idx_t == len(trail)-1) else "·", b_col)
        stdscr.attron(b_col | curses.A_BOLD)
        stdscr.addstr(int(round(ball_y)), int(round(ball_x)), "●")
        stdscr.attroff(b_col | curses.A_BOLD)

        bar = list("--------======-------")
        bar[min(20, max(0, int(mini_cursor)))] = "▲"
        stdscr.addstr(h, 1, f" [M] Fokus | [D] Dim | [SPACE]:[{''.join(bar)}] | {banner} "[:w-2])
        stdscr.refresh()
        time.sleep(tick_delay)

def main_arena(stdscr):
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_CYAN, -1)
    curses.init_pair(2, curses.COLOR_YELLOW, -1)
    curses.init_pair(3, curses.COLOR_RED, -1)
    curses.init_pair(4, curses.COLOR_GREEN, -1)

    guard = CellCheckpointGuard()
    dna = guard.register_dna("COSMIC_VING_TSUN", "VENUS_MERCURY_SUN_VENUS2_V9")
    spiral = CosmicEvolutionSpiral()
    max_y, max_x = stdscr.getmaxyx()
    state = {"credits": 100, "focus": 0.15, "p_w": max(8, (max_x - 2) // 8), "dim": 1, "honeypot": False, "brutal_hits": 0}
    session_start = time.time()
    match_num = 1

    while True:
        status, p_score, m_score = play_match(stdscr, match_num, dna, state, session_start, spiral)
        if status in ("SMALL", "QUIT"):
            break

        evo = spiral.advance_orbit(gained_xp=max(100, p_score // 2), milestone_note=f"Etappe R{match_num} ({p_score} Pkt)")
        rival_name = "MIKA" if evo['mika_revealed'] else "???"
        stdscr.nodelay(False)
        stdscr.erase()
        max_y, max_x = stdscr.getmaxyx()
        elapsed = time.time() - session_start

        if status == "TIME_LIMIT" or elapsed >= MAX_SESSION_SEC:
            lines = ["=== FORM VOLLENDET: 30 MINUTEN KOSMISCHE REISE ===", f"DU: {p_score} | {rival_name}: {m_score} | Station: {evo['location']}", evo['whisper'][:max_x-4], "", "Training beendet – druecke eine Taste..."]
            for i, l in enumerate(lines):
                stdscr.addstr(max_y // 2 - 2 + i, max(2, (max_x - len(l)) // 2), l, curses.A_BOLD)
            stdscr.refresh()
            stdscr.getch()
            return

        rem_min = max(1, int((MAX_SESSION_SEC - elapsed) // 60))
        lines = [f"=== ETAPPE {match_num} BEENDET ===", f"Naechste Station: {evo['location']} | Restzeit: ~{rem_min} Min.", evo['whisper'][:max_x-4], "", "[J] Revanche / Weiter  |  [M] Fokus-Menue  |  [N / Q] Beenden"]
        for i, l in enumerate(lines):
            stdscr.addstr(max_y // 2 - 2 + i, max(2, (max_x - len(l)) // 2), l, curses.A_BOLD)
        stdscr.refresh()

        while True:
            ans = stdscr.getch()
            if ans in (ord('m'), ord('M')):
                open_focus_menu(stdscr, max_y, max_x, dna, state, elapsed, spiral)
                match_num += 1
                break
            elif ans in (ord('j'), ord('J'), ord('y'), ord('Y')):
                match_num += 1
                break
            elif ans in (ord('n'), ord('N'), ord('q'), ord('Q'), 27):
                return

if __name__ == "__main__":
    curses.wrapper(main_arena)
