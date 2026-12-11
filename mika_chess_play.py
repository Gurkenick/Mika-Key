import os, sys, json
from mika_chess_trainer import FastChess, load_brain, choose_move, parse_sq, sq_name, BRAIN_PATH

SYM = {"r":"♜","n":"♞","b":"♝","q":"♛","k":"♚","p":"♟","R":"♖","N":"♘","B":"♗","Q":"♕","K":"♔","P":"♙",".":"·","#":"⛔"}

def show_board(g: FastChess):
    print("\n    a b c d e f g h")
    print("  +-----------------+")
    for r in range(8):
        row = " ".join(SYM[g.b[r*8 + c]] for c in range(8))
        print(f"{8-r} | {row} | {8-r}")
    print("  +-----------------+")
    print("    a b c d e f g h\n")

def str_to_move(s: str) -> tuple[int, int]:
    s = s.strip().lower().replace("-", "").replace(" ", "")
    if len(s) == 4 and s[0] in "abcdefgh" and s[1] in "12345678" and s[2] in "abcdefgh" and s[3] in "12345678":
        return parse_sq(s[:2]), parse_sq(s[2:])
    return (-1, -1)

def play_interactive(block_arg: str = ""):
    brain = load_brain()
    blk = parse_sq(block_arg) if block_arg else -1
    g = FastChess(blk)
    hist = []
    print("=" * 64)
    print(f" ♟️  MIKA SCHACH-ARENA | Bot-Wissen: {brain['games']} Partien ({len(brain['positions'])} Stellungen)")
    print(f"     Gesperrtes Feld: {sq_name(blk) if blk >= 0 else 'Keines'} | Eingabe z.B. e2e4 oder 'exit'")
    print("=" * 64)

    while True:
        show_board(g)
        legal = g.legal_moves()
        if not legal:
            print("🏁 Partie beendet!")
            break
        raw = input("  Dein Zug (Weiss, z.B. d2d4): ").strip().lower()
        if raw in ("exit", "quit", "q"):
            break
        m = str_to_move(raw)
        if m not in legal:
            print("  ⚠️  Ungueltiger Zug (oder Feld gesperrt). Bitte nochmal.")
            continue
        hist.append((g.key(), f"{m[0]}-{m[1]}", 1))
        if g.b[m[1]].upper() == "K":
            print("🏆 Du hast den Bot geschlagen! Dein Siegeszug wird gelernt.")
            break
        g.b[m[1]], g.b[m[0]] = g.b[m[0]], "."
        if g.b[m[1]] == "P" and m[1] < 8: g.b[m[1]] = "Q"
        g.turn = -1

        bm = choose_move(g, brain, exp=0.05)
        if bm[0] == -1:
            print("🏆 Bot hat keinen Zug mehr – Sieg!")
            break
        hist.append((g.key(), f"{bm[0]}-{bm[1]}", -1))
        print(f"  🤖 Bot zieht: {sq_name(bm[0])} -> {sq_name(bm[1])}")
        if g.b[bm[1]].upper() == "K":
            show_board(g)
            print("♟️  Bot gewinnt diese Runde!")
            break
        g.b[bm[1]], g.b[bm[0]] = g.b[bm[0]], "."
        if g.b[bm[1]] == "p" and bm[1] >= 56: g.b[bm[1]] = "q"
        g.turn = 1

    for pk, ms, side in hist:
        me = brain["positions"].setdefault(pk, {}).setdefault(ms, {"n": 0, "w": 0.0})
        me["n"] += 1
        me["w"] = round(me["w"] + (0.6 if side == 1 else 0.2), 2)
    brain["games"] += 1
    json.dump(brain, open(BRAIN_PATH, "w", encoding="utf-8"), indent=2)
    print(f"💾 Zuege im Schach-Gehirn gespeichert ({brain['games']} Partien gesamt).")

if __name__ == "__main__":
    play_interactive(sys.argv[1] if len(sys.argv) > 1 else "")
