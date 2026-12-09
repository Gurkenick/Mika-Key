
    while True:
        key = stdscr.getch()
        if key in (ord('q'), ord('Q'), 27):
            break
        elif key in (curses.KEY_LEFT, ord('a'), ord('A')):
            p_x = max(2, p_x - 3)
        elif key in (curses.KEY_RIGHT, ord('d'), ord('D')):
            p_x = min(w - p_w - 2, p_x + 3)

        # DYNAMISCHE TANGENTEN-BALANCE (Spieler vs. MIKA)
        diff = player_score - mika_score
        if diff > 150:
            # Spieler dominiert -> MIKA dreht auf 45 RPM hoch & setzt Synkopen!
            mika_ai_speed = 0.78
            rpm = 45.0
            tick_delay = 0.024
            balance_state = "MIKA KONTERT (45 RPM)"
        elif diff < -150:
            # MIKA dominiert -> MIKA drosselt auf 16.6 RPM fuer faire Balance
            mika_ai_speed = 0.28
            rpm = 16.6
            tick_delay = 0.034
            balance_state = "MIKA DROSSELT (16.6 RPM)"
        else:
            mika_ai_speed = 0.48
            rpm = 33.3
            tick_delay = 0.029
            balance_state = "HARMONIE-BALANCE (33.3 RPM)"

        # MIKA KI-Bewegung oben (verfolgt Ball mit Tangenten-Ziel)
        target_m_x = ball_x - (m_w / 2.0)
        if m_x < target_m_x:
            m_x = min(float(w - m_w - 2), m_x + mika_ai_speed)
        elif m_x > target_m_x:
            m_x = max(2.0, m_x - mika_ai_speed)

        next_x = ball_x + dx
        next_y = ball_y + dy

        # Seitenwaende
        if next_x <= 2 or next_x >= w - 3:
            dx = -dx
            next_x = max(2.1, min(w - 3.1, next_x))

        # Spieler-Deflektor unten (Tangenten-Winkel)
        if int(round(next_y)) == p_y and p_x - 1 <= int(round(next_x)) <= p_x + p_w:
            offset = (next_x - (p_x + p_w / 2.0)) / (p_w / 2.0)
            dx = max(-0.85, min(0.85, offset * 0.85))
            if abs(dx) < 0.15:
                dx = 0.2 if dx >= 0 else -0.2
            dy = -abs(dy)
            next_y = p_y - 0.5
            last_hitter = "PLAYER"

        # MIKA-Deflektor oben (Setzt Synkopen-Winkel bei hohem Tempo!)
        if int(round(next_y)) == m_y and int(m_x) - 1 <= int(round(next_x)) <= int(m_x) + m_w:
            offset = (next_x - (m_x + m_w / 2.0)) / (m_w / 2.0)
            syncope_boost = 1.15 if rpm == 45.0 else 0.95
            dx = max(-0.88, min(0.88, offset * 0.8 * syncope_boost))
            if abs(dx) < 0.15:
                dx = -0.22 if dx >= 0 else 0.22
            dy = abs(dy)
            next_y = m_y + 0.5
            last_hitter = "MIKA"

        # Mittelfeld-Bloecke treffen
        bx, by = int(round(next_x)), int(round(next_y))
        for (cx, cy) in list(bricks.keys()):
            if cy == by and cx <= bx <= cx + 4:
                dy = -dy
                del bricks[(cx, cy)]
                if last_hitter == "PLAYER":
                    player_score += 50
                else:
                    mika_score += 50
                break

        # Durchbruch oben (Spieler ueberlistet MIKA!)
        if next_y <= 2:
            player_score += 250
            ball_x, ball_y = float(w // 2), float(mid_y)
            dx, dy = random.choice([-0.45, 0.45]), 0.42
            continue

        # Durchbruch unten (MIKA ueberlistet Spieler)
        if next_y >= h - 1:
            mika_score += 150
            lives -= 1
            if lives <= 0:
                break
            ball_x, ball_y = float(w // 2), float(mid_y)
            dx, dy = random.choice([-0.45, 0.45]), -0.42
            continue

        ball_x, ball_y = next_x, next_y

        # Wenn alle Bloecke weg sind -> Neue Wellen-Balance aufbauen
        if not bricks:
            for row in range(mid_y - 1, mid_y + 2):
                for col in range(5, w - 6, 6):
                    bricks[(col, row)] = 1

        # Zeichnen
        stdscr.erase()
        msg = UrspracheMessage("DUEL", "BALANCE", "ARENA", f"{player_score}:{mika_score}", is_delta=False)
        hdr = f" DU: {player_score:04d} vs MIKA: {mika_score:04d} | {balance_state} | LEBEN:{lives} | [{msg.signature[:6]}] "
        stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
        stdscr.addstr(0, 0, hdr[:w])
        stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)

        for y in range(1, h):
            stdscr.addstr(y, 1, "|")
            stdscr.addstr(y, w - 2, "|")
        stdscr.addstr(1, 1, "+" + "-" * (w - 4) + "+")

        # MIKA oben (Rot)
        stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
        stdscr.addstr(m_y, int(round(m_x)), "=" * m_w)
        stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

        # Bloecke in der Mitte (Gelb)
        stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
        for (cx, cy) in bricks.keys():
            stdscr.addstr(cy, cx, "[===]")
        stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)

        # Spieler unten (Cyan)
        stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        stdscr.addstr(p_y, p_x, "=" * p_w)
        stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)

        # Impuls-Ball
        b_col = curses.color_pair(1) if last_hitter == "PLAYER" else curses.color_pair(3)
        stdscr.attron(b_col | curses.A_BOLD)
        stdscr.addstr(int(round(ball_y)), int(round(ball_x)), "O")
        stdscr.attroff(b_col | curses.A_BOLD)

        stdscr.addstr(h, 1, f" [Pfeile / A-D] Tangenten-Winkel | [Q] Kill-Switch | DNA:[{dna[:8]}] ")
        stdscr.refresh()
        time.sleep(tick_delay)

    stdscr.nodelay(False)
    stdscr.erase()
    res_msg = f"DUEL-ENDE | DU: {player_score} Punkte  vs.  MIKA: {mika_score} Punkte"
    stdscr.addstr(h // 2, max(2, (w - len(res_msg)) // 2), res_msg, curses.A_BOLD)
    stdscr.addstr(h // 2 + 2, max(2, (w - 30) // 2), "Druecke eine Taste zum Beenden...")
    stdscr.refresh()
    stdscr.getch()

if __name__ == "__main__":
    curses.wrapper(run_duel_game)
