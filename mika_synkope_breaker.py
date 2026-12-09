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
    box_w, box_h = 64, 17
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
        win.addstr(14, 3, f"DNA:[{dna[:10]}] | Dimension: {state['dim']}")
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
        elif k in (ord('1'), ord('2'), ord('3'), ord('4')):
            msg = "Noch nicht genug Fokus-Punkte!"

def play_match(stdscr, match_num: int, dna: str, state: dict, session_start: float, spiral: CosmicEvolutionSpiral):
    curses.curs_set(0)
    stdscr.nodelay(True)
    curses.mousemask(curses.ALL_MOUSE_EVENTS | curses.REPORT_MOUSE_POSITION)

    max_y, max_x = stdscr.getmaxyx()
    w, h = max_x - 2, max_y - 2
    if w < 50 or h < 18:
        return "SMALL", 0, 0

    stage_info = spiral.get_current_stage_info()
    p_x = float((w - state['p_w']) // 2)
    m_w = max(8, w // 8)
    m_x = float((w - m_w) // 2)
    m_y = 3

    mid_y, center_x = h // 2, w // 2
    cosmos = CosmicSpacetimeEngine(
        mass_center_x=float(center_x),
        mass_center_y=float(mid_y),
        gravity_constant=1.4 + stage_info['stage'] * 0.15
    )
    cosmos.dimension = state['dim']

    ball_x, ball_y = float(center_x - 6), float(mid_y + 3)
    dx, dy = 0.36, 0.28
    last_hitter = "PLAYER"
    trail = []

    bricks = {}
    for row in range(mid_y - 2, mid_y + 3):
        for col in range(4, w - 4, 3):
            if abs(col - center_x) > 3 or row != mid_y:
                bricks[(col, row)] = 1

    drops = []
    boost_charged = False
    mini_cursor, mini_dir = 0.0, 1.0
    p_score, m_score, lives = 0, 0, 3
    banner = stage_info['whisper']
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_CYAN, -1)
    curses.init_pair(2, curses.COLOR_YELLOW, -1)
    curses.init_pair(3, curses.COLOR_RED, -1)
    curses.init_pair(4, curses.COLOR_GREEN, -1)

    guard = CellCheckpointGuard()
    dna = guard.register_dna("COSMIC_VING_TSUN", "VENUS_MERCURY_SUN_VENUS2_V8")
    spiral = CosmicEvolutionSpiral()
    max_y, max_x = stdscr.getmaxyx()
    state = {"credits": 100, "focus": 0.15, "p_w": max(8, (max_x - 2) // 8), "dim": 1, "honeypot": False, "brutal_hits": 0}
    session_start = time.time()
    match_num = 1

    while True:
        status, p_score, m_score = play_match(stdscr, match_num, dna, state, session_start, spiral)
        if status == "SMALL":
            curses.endwin()
            print("Terminal zu klein (mind. 52x20)!")
            return
        if status == "QUIT":
            break

        evo = spiral.advance_orbit(gained_xp=max(100, p_score // 2), milestone_note=f"Etappe R{match_num} ({p_score} Pkt)")
        rival_name = "MIKA" if evo['mika_revealed'] else "???"

        stdscr.nodelay(False)
        stdscr.erase()
        max_y, max_x = stdscr.getmaxyx()
        elapsed = time.time() - session_start

        if status == "TIME_LIMIT" or elapsed >= MAX_SESSION_SEC:
            lines = [
                "=== FORM VOLLENDET: 30 MINUTEN KOSMISCHE REISE ===",
                f"Endstand -> DU: {p_score}  |  {rival_name}: {m_score}  |  Station: {evo['location']}",
                evo['whisper'][:max_x-4],
                "",
                "Starke Ruhe & Balance! Das Training ist fuer heute abgeschlossen.",
                "Druecke eine beliebige Taste zum Beenden..."
            ]
            for idx, line in enumerate(lines):
                stdscr.addstr(max_y // 2 - 2 + idx, max(2, (max_x - len(line)) // 2), line, curses.A_BOLD)
            stdscr.refresh()
            stdscr.getch()
            return

        rem_min = max(1, int((MAX_SESSION_SEC - elapsed) // 60))
        winner = "DU HAST DIE ETAPPE GEMEISTERT!" if p_score >= m_score else f"{rival_name} HAT GEKONTERT!"
        lines = [
            f"=== RUNDE {match_num} BEENDET: {winner} ===",
            f"Naechste Station: {evo['location']} | Restzeit: ~{rem_min} Min.",
            evo['whisper'][:max_x-4],
            "",
            "Druecke [J] fuer die naechste Etappe (Revanche)  |  [M] Fokus-Menue  |  [N / Q] Beenden"
        ]
        for idx, line in enumerate(lines):
            stdscr.addstr(max_y // 2 - 2 + idx, max(2, (max_x - len(line)) // 2), line, curses.A_BOLD)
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
