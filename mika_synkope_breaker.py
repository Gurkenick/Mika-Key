import curses
import time
import random
from mika_core.ursprache import UrspracheMessage
from mika_core.cell_guard import CellCheckpointGuard

def play_single_match(stdscr, match_num: int, dna: str):
    curses.curs_set(0)
    stdscr.nodelay(True)

    max_y, max_x = stdscr.getmaxyx()
    w = min(78, max_x - 4)
    h = min(26, max_y - 3)
    if w < 50 or h < 18:
        return "SMALL_WINDOW", 0, 0

    p_w = 10
    p_x = float((w - p_w) // 2)
    p_y = h - 2

    m_w = 10
    m_x = float((w - m_w) // 2)
    m_y = 3

    ball_x, ball_y = float(w // 2), float(h // 2)
    trail = []
    dx, dy = 0.36, 0.32
    last_hitter = "PLAYER"

    mid_y = h // 2
    bricks = {}
    for row in range(mid_y - 1, mid_y + 2):
        for col in range(4, w - 5, 5):
            bricks[(col, row)] = 1

    player_score = 0
    mika_score = 0
    lives = 3
    base_ai = 0.34 + (match_num - 1) * 0.04  # Mika lernt mit jeder Revanche leicht dazu!

    while True:
        key = stdscr.getch()
        if key in (ord('q'), ord('Q'), 27):
            return "QUIT", player_score, mika_score
        elif key in (curses.KEY_LEFT, ord('a'), ord('A')):
            p_x = max(2.0, p_x - 2.2)
        elif key in (curses.KEY_RIGHT, ord('d'), ord('D')):
            p_x = min(float(w - p_w - 2), p_x + 2.2)

        # Tangenten-Balance
        diff = player_score - mika_score
        if diff > 120:
            ai_speed = min(0.65, base_ai + 0.18)
            rpm, tick_delay, bal_txt = 45.0, 0.018, "MIKA KONTERT (45 RPM)"
        elif diff < -120:
            ai_speed = max(0.20, base_ai - 0.12)
            rpm, tick_delay, bal_txt = 16.6, 0.024, "MIKA DROSSELT (16.6 RPM)"
        else:
            ai_speed = base_ai
            rpm, tick_delay, bal_txt = 33.3, 0.021, "BALANCE (33.3 RPM)"

        target_m = ball_x - (m_w / 2.0)
        if m_x < target_m:
            m_x = min(float(w - m_w - 2), m_x + ai_speed)
        elif m_x > target_m:
            m_x = max(2.0, m_x - ai_speed)

        trail.append((int(round(ball_x)), int(round(ball_y))))
        if len(trail) > 3:
            trail.pop(0)

        next_x = ball_x + dx
        next_y = ball_y + dy

        if next_x <= 2 or next_x >= w - 3:
            dx = -dx
            next_x = max(2.1, min(w - 3.1, next_x))

        # Spieler-Deflektor unten
        if int(round(next_y)) == p_y and int(round(p_x)) - 1 <= int(round(next_x)) <= int(round(p_x)) + p_w:
            offset = (next_x - (p_x + p_w / 2.0)) / (p_w / 2.0)
            dx = max(-0.68, min(0.68, offset * 0.68))
            if abs(dx) < 0.12:
                dx = 0.15 if dx >= 0 else -0.15
            dy = -abs(dy)
            next_y = p_y - 0.5
            last_hitter = "PLAYER"

        # MIKA-Deflektor oben
        if int(round(next_y)) == m_y and int(round(m_x)) - 1 <= int(round(next_x)) <= int(round(m_x)) + m_w:
            offset = (next_x - (m_x + m_w / 2.0)) / (m_w / 2.0)
            boost = 1.12 if rpm == 45.0 else 0.95
            dx = max(-0.70, min(0.70, offset * 0.65 * boost))
            if abs(dx) < 0.12:
                dx = -0.16 if dx >= 0 else 0.16
            dy = abs(dy)
            next_y = m_y + 0.5
            last_hitter = "MIKA"

        bx, by = int(round(next_x)), int(round(next_y))
        for (cx, cy) in list(bricks.keys()):
            if cy == by and cx <= bx <= cx + 3:
                dy = -dy
                del bricks[(cx, cy)]
                if last_hitter == "PLAYER":
                    player_score += 50
                else:
                    mika_score += 50
                break

        if next_y <= 2:
            player_score += 250
            ball_x, ball_y = float(w // 2), float(mid_y)
            trail.clear()
            dx, dy = random.choice([-0.35, 0.35]), 0.32
            continue

        if next_y >= h - 1:
            mika_score += 150
            lives -= 1
            if lives <= 0:
                return "FINISHED", player_score, mika_score
            ball_x, ball_y = float(w // 2), float(mid_y)
            trail.clear()
            dx, dy = random.choice([-0.35, 0.35]), -0.32
            continue

        ball_x, ball_y = next_x, next_y

        if not bricks:
            for row in range(mid_y - 1, mid_y + 2):
                for col in range(4, w - 5, 5):
                    bricks[(col, row)] = 1

        stdscr.erase()
        hdr = f" RUNDE {match_num} | DU: {player_score:04d} vs {'MIKA' if spiral.get_current_stage_info()['mika_revealed'] else '???'}: {mika_score:04d} | {bal_txt} | LEBEN:{lives} "
        stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
        stdscr.addstr(0, 0, hdr[:w])
        stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)

        for y in range(1, h):
            stdscr.addstr(y, 1, "┃")
            stdscr.addstr(y, w - 2, "┃")
        stdscr.addstr(1, 1, "┏" + "━" * (w - 4) + "┓")

        stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
        stdscr.addstr(m_y, int(round(m_x)), "▀" * m_w)
        stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

        stdscr.attron(curses.color_pair(2))
        for (cx, cy) in bricks.keys():
            stdscr.addstr(cy, cx, "[==]")
        stdscr.attroff(curses.color_pair(2))

        stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        stdscr.addstr(p_y, int(round(p_x)), "▄" * p_w)
        stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)

        b_col = curses.color_pair(1) if last_hitter == "PLAYER" else curses.color_pair(3)
        for tx, ty in trail:
            stdscr.addstr(ty, tx, "·", b_col)
        stdscr.attron(b_col | curses.A_BOLD)
        stdscr.addstr(int(round(ball_y)), int(round(ball_x)), "●")
        stdscr.attroff(b_col | curses.A_BOLD)

        stdscr.addstr(h, 1, f" [Pfeile / A-D] Feinsteuerung | [Q] Kill-Switch | DNA:[{dna[:8]}] ")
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
    dna = guard.register_dna("SYNKOPE_DUEL", "SMOOTH_REVANCHE_ENGINE_V3")
    match_num = 1

    while True:
        status, p_score, m_score = play_single_match(stdscr, match_num, dna)
        if status == "SMALL_WINDOW":
            curses.endwin()
            print("Bitte Terminal-Fenster etwas vergroessern (mind. 52x20)!")
            return
        if status == "QUIT":
            break

        stdscr.nodelay(False)
        stdscr.erase()
        max_y, max_x = stdscr.getmaxyx()
        winner = "DU HAST GEWONNEN!" if p_score >= m_score else "MIKA HAT GEWONNEN!"
        lines = [
            f"=== RUNDE {match_num} BEENDET: {winner} ===",
            f"Endstand -> DU: {p_score} Punkte  |  MIKA: {m_score} Punkte",
            "",
            "MIKA fragt: Lust auf eine REVANCHE? (Ich passe meine Taktik an!)",
            "Druecke [J] fuer Revanche  oder  [N] / [Q] zum Beenden..."
        ]
        for idx, line in enumerate(lines):
            stdscr.addstr(max_y // 2 - 2 + idx, max(2, (max_x - len(line)) // 2), line, curses.A_BOLD)
        stdscr.refresh()

        while True:
            ans = stdscr.getch()
            if ans in (ord('j'), ord('J'), ord('y'), ord('Y')):
                match_num += 1
                break
            elif ans in (ord('n'), ord('N'), ord('q'), ord('Q'), 27):
                return

if __name__ == "__main__":
    curses.wrapper(main_arena)
