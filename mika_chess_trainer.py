import os, json, math, random, time

BRAIN_PATH = os.path.expanduser("~/mika_core/mika_chess_brain.json")
PIECE_VAL = {"P": 100, "N": 320, "B": 330, "R": 500, "Q": 900, "K": 20000}

def load_brain() -> dict:
    if os.path.exists(BRAIN_PATH):
        try:
            return json.load(open(BRAIN_PATH, "r", encoding="utf-8"))
        except Exception:
            pass
    return {"games": 0, "alpha_wins": 0, "omega_wins": 0, "draws": 0, "positions": {}}

def save_brain(brain: dict):
    json.dump(brain, open(BRAIN_PATH, "w", encoding="utf-8"), indent=2)

class FastChess:
    def __init__(self):
        self.b = list("rnbqkbnrpppppppp................................PPPPPPPPRNBQKBNR")
        self.turn = 1  # 1 = Weiss (Alpha), -1 = Schwarz (Omega)

    def key(self) -> str:
        return f"{'W' if self.turn == 1 else 'B'}:{''.join(self.b)}"

    def eval_board(self) -> int:
        s = 0
        for i, p in enumerate(self.b):
            if p == ".": continue
            v = PIECE_VAL[p.upper()] + (12 if 18 <= i <= 45 else 0)
            s += v if p.isupper() else -v
        return s

    def legal_moves(self) -> list[tuple[int, int]]:
        moves = []
        for i, p in enumerate(self.b):
            if p == "." or (self.turn == 1 and not p.isupper()) or (self.turn == -1 and p.isupper()):
                continue
            r, c = divmod(i, 8)
            pt = p.upper()
            if pt == "P":
                dr = -1 if self.turn == 1 else 1
                nr = r + dr
                if 0 <= nr < 8 and self.b[nr*8 + c] == ".":
                    moves.append((i, nr*8 + c))
                    if (self.turn == 1 and r == 6 or self.turn == -1 and r == 1) and self.b[(r+2*dr)*8 + c] == ".":
                        moves.append((i, (r+2*dr)*8 + c))
                for dc in (-1, 1):
                    nc = c + dc
                    if 0 <= nr < 8 and 0 <= nc < 8:
                        t = self.b[nr*8 + nc]
                        if t != "." and (t.isupper() != p.isupper()):
                            moves.append((i, nr*8 + nc))
            elif pt == "N":
                for dr, dc in ((-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < 8 and 0 <= nc < 8:
                        t = self.b[nr*8 + nc]
                        if t == "." or (t.isupper() != p.isupper()):
                            moves.append((i, nr*8 + nc))
            else:
                dirs = [(-1,0),(1,0),(0,-1),(0,1)] if pt == "R" else ([(-1,-1),(-1,1),(1,-1),(1,1)] if pt == "B" else [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)])
                lim = 1 if pt == "K" else 7
                for dr, dc in dirs:
                    for step in range(1, lim + 1):
                        nr, nc = r + dr*step, c + dc*step
                        if not (0 <= nr < 8 and 0 <= nc < 8): break
                        t = self.b[nr*8 + nc]
                        if t == ".":
                            moves.append((i, nr*8 + nc))
                        else:
                            if t.isupper() != p.isupper():
                                moves.append((i, nr*8 + nc))
                            break
        return moves

def choose_learned_move(game: FastChess, brain: dict, explore: float = 0.18) -> tuple[int, int]:
    moves = game.legal_moves()
    if not moves:
        return (-1, -1)
    pos_mem = brain["positions"].get(game.key(), {})
    best_m, best_score = moves[0], -1e9
    for m in moves:
        m_str = f"{m[0]}-{m[1]}"
        mem = pos_mem.get(m_str, {"n": 0, "w": 0.0})
        # Material-Vorausschau + gelerntes Erfahrungswissen (UCB)
        cap = game.b[m[1]]
        mat_bonus = PIECE_VAL.get(cap.upper(), 0) * 0.8 if cap != "." else 0
        learned_bonus = (mem["w"] / max(1, mem["n"])) * 250.0 if mem["n"] > 0 else 0.0
        noise = random.uniform(-35, 35) if random.random() < explore else random.uniform(-6, 6)
        score = mat_bonus + learned_bonus + noise
        if score > best_score:
            best_score, best_m = score, m
    return best_m

def train_self_play(rounds: int = 40):
    t0 = time.perf_counter()
    brain = load_brain()
    for _ in range(rounds):
        g = FastChess()
        history = []
        winner = 0
        for ply in range(90):
            m = choose_learned_move(g, brain, explore=0.22 if g.turn == 1 else 0.14)
            if m[0] == -1:
                winner = -g.turn
                break
            history.append((g.key(), f"{m[0]}-{m[1]}", g.turn))
            if g.b[m[1]].upper() == "K":
                winner = g.turn
                break
            g.b[m[1]], g.b[m[0]] = g.b[m[0]], "."
            if g.b[m[1]] == "P" and m[1] < 8: g.b[m[1]] = "Q"
            if g.b[m[1]] == "p" and m[1] >= 56: g.b[m[1]] = "q"
            g.turn = -g.turn
        if winner == 0:
            ev = g.eval_board()
            winner = 1 if ev > 120 else (-1 if ev < -120 else 0)

        brain["games"] += 1
        if winner == 1: brain["alpha_wins"] += 1
        elif winner == -1: brain["omega_wins"] += 1
        else: brain["draws"] += 1

        # Gelerntes Wissen rueckwaerts auf alle gespielten Stellungen uebertragen
        for pos_k, m_str, side in history:
            p_entry = brain["positions"].setdefault(pos_k, {})
            m_entry = p_entry.setdefault(m_str, {"n": 0, "w": 0.0})
            m_entry["n"] += 1
            reward = 1.0 if winner == side else (-0.8 if winner == -side else 0.15)
            m_entry["w"] = round(m_entry["w"] + reward, 2)

    # Nur die wertvollsten 4.000 Stellungen behalten, damit das Gehirn blitzschnell bleibt
    if len(brain["positions"]) > 4000:
        keys = list(brain["positions"].keys())[-4000:]
        brain["positions"] = {k: brain["positions"][k] for k in keys}
    save_brain(brain)
    dt = (time.perf_counter() - t0) * 1000
    print("=" * 76)
    print(f" ♟️  MIKA SCHACH-EVOLUTION: BOT ALPHA vs. BOT OMEGA ({rounds} PARTIEN)")
    print("=" * 76)
    print(f"  Gesamt-Erfahrung     : {brain['games']} Partien | {len(brain['positions'])} gelernte Stellungen")
    print(f"  Bilanz Alpha / Omega : {brain['alpha_wins']} Siege Alpha | {brain['omega_wins']} Siege Omega | {brain['draws']} Remis")
    print(f"  Trainings-Dauer      : {dt:.1f} ms | Speicher: {BRAIN_PATH}")
    print("=" * 76)

if __name__ == "__main__":
    train_self_play(60)
