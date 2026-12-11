import os, sys, json, random, time

BRAIN_PATH = os.path.expanduser("~/mika_core/mika_chess_brain.json")
PIECE_VAL = {"P": 100, "N": 320, "B": 330, "R": 500, "Q": 900, "K": 20000}

def sq_name(idx: int) -> str:
    r, c = divmod(idx, 8)
    return f"{'abcdefgh'[c]}{8 - r}"

def parse_sq(name: str) -> int:
    name = name.strip().lower()
    if len(name) == 2 and name[0] in "abcdefgh" and name[1] in "12345678":
        return (8 - int(name[1])) * 8 + "abcdefgh".index(name[0])
    return random.choice([i for i in range(16, 48)])

def load_brain() -> dict:
    if os.path.exists(BRAIN_PATH):
        try: return json.load(open(BRAIN_PATH, "r", encoding="utf-8"))
        except Exception: pass
    return {"games": 0, "alpha_wins": 0, "omega_wins": 0, "draws": 0, "positions": {}}

class FastChess:
    def __init__(self, blocked_sq: int = -1):
        self.b = list("rnbqkbnrpppppppp................................PPPPPPPPRNBQKBNR")
        self.turn = 1
        self.blocked = blocked_sq if blocked_sq not in (4, 60) else -1
        if 0 <= self.blocked < 64:
            self.b[self.blocked] = "#"

    def key(self) -> str:
        return f"{'W' if self.turn == 1 else 'B'}@{self.blocked}:{''.join(self.b)}"

    def eval_board(self) -> int:
        s = 0
        for i, p in enumerate(self.b):
            if p in (".", "#"): continue
            v = PIECE_VAL[p.upper()] + (12 if 18 <= i <= 45 else 0)
            s += v if p.isupper() else -v
        return s

    def legal_moves(self) -> list[tuple[int, int]]:
        moves = []
        for i, p in enumerate(self.b):
            if p in (".", "#") or (self.turn == 1 and not p.isupper()) or (self.turn == -1 and p.isupper()):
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
                        if t not in (".", "#") and (t.isupper() != p.isupper()):
                            moves.append((i, nr*8 + nc))
            elif pt == "N":
                for dr, dc in ((-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < 8 and 0 <= nc < 8:
                        t = self.b[nr*8 + nc]
                        if t != "#" and (t == "." or t.isupper() != p.isupper()):
                            moves.append((i, nr*8 + nc))
            else:
                dirs = [(-1,0),(1,0),(0,-1),(0,1)] if pt == "R" else ([(-1,-1),(-1,1),(1,-1),(1,1)] if pt == "B" else [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)])
                for dr, dc in dirs:
                    for step in range(1, 2 if pt == "K" else 8):
                        nr, nc = r + dr*step, c + dc*step
                        if not (0 <= nr < 8 and 0 <= nc < 8): break
                        t = self.b[nr*8 + nc]
                        if t == "#": break
                        if t == ".": moves.append((i, nr*8 + nc))
                        else:
                            if t.isupper() != p.isupper(): moves.append((i, nr*8 + nc))
                            break
        return moves

def choose_move(g: FastChess, brain: dict, exp: float) -> tuple[int, int]:
    moves = g.legal_moves()
    if not moves: return (-1, -1)
    pm = brain["positions"].get(g.key(), {})
    best_m, best_s = moves[0], -1e9
    for m in moves:
        mem = pm.get(f"{m[0]}-{m[1]}", {"n": 0, "w": 0.0})
        cap = g.b[m[1]]
        mat = PIECE_VAL.get(cap.upper(), 0) * 0.8 if cap not in (".", "#") else 0
        lrn = (mem["w"] / max(1, mem["n"])) * 250.0 if mem["n"] > 0 else 0.0
        sc = mat + lrn + (random.uniform(-35, 35) if random.random() < exp else random.uniform(-6, 6))
        if sc > best_s: best_s, best_m = sc, m
    return best_m

def train_blocked(rounds: int = 60, fixed_sq: str = ""):
    t0 = time.perf_counter()
    brain = load_brain()
    last_sq = -1
    for _ in range(rounds):
        blk = parse_sq(fixed_sq) if fixed_sq else random.choice(range(16, 48))
        last_sq = blk
        g = FastChess(blk)
        hist, win = [], 0
        for _ in range(90):
            m = choose_move(g, brain, 0.22 if g.turn == 1 else 0.14)
            if m[0] == -1: win = -g.turn; break
            hist.append((g.key(), f"{m[0]}-{m[1]}", g.turn))
            if g.b[m[1]].upper() == "K": win = g.turn; break
            g.b[m[1]], g.b[m[0]] = g.b[m[0]], "."
            if g.b[m[1]] == "P" and m[1] < 8: g.b[m[1]] = "Q"
            if g.b[m[1]] == "p" and m[1] >= 56: g.b[m[1]] = "q"
            g.turn = -g.turn
        if win == 0:
            ev = g.eval_board()
            win = 1 if ev > 120 else (-1 if ev < -120 else 0)
        brain["games"] += 1
        if win == 1: brain["alpha_wins"] += 1
        elif win == -1: brain["omega_wins"] += 1
        else: brain["draws"] += 1
        for pk, ms, side in hist:
            me = brain["positions"].setdefault(pk, {}).setdefault(ms, {"n": 0, "w": 0.0})
            me["n"] += 1
            me["w"] = round(me["w"] + (1.0 if win == side else (-0.8 if win == -side else 0.15)), 2)
    if len(brain["positions"]) > 4500:
        brain["positions"] = {k: brain["positions"][k] for k in list(brain["positions"].keys())[-4500:]}
    json.dump(brain, open(BRAIN_PATH, "w", encoding="utf-8"), indent=2)
    print("=" * 76)
    print(f" ⛔ MIKA SCHACH-EVOLUTION MIT FELD-SPERRE ({rounds} PARTIEN | SPERRE: {sq_name(last_sq)})")
    print("=" * 76)
    print(f"  Gesamt-Erfahrung     : {brain['games']} Partien | {len(brain['positions'])} Stellungen (inkl. Sperrfelder)")
    print(f"  Bilanz Alpha / Omega : {brain['alpha_wins']} Alpha | {brain['omega_wins']} Omega | {brain['draws']} Remis")
    print(f"  Trainings-Dauer      : {(time.perf_counter()-t0)*1000:.1f} ms")
    print("=" * 76)

if __name__ == "__main__":
    train_blocked(60, sys.argv[1] if len(sys.argv) > 1 else "")
