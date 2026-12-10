import os
import json
import time
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

BRAIN_FILE = os.path.expanduser("~/mika_core/mika_td_brain.json")

class MikaJudoArchitect:
    """Fließende 3D-Judo-KI: Bricht das Gleichgewicht (Kuzushi) & nutzt Gegner-Wucht als Hebel (Ippon)."""
    def __init__(self):
        self.dna = CellCheckpointGuard().register_dna("MIKA_JUDO_3D", "SOFT_LEVERAGE_V4")
        self.towers = {"Botschafter": 1, "Windkessel": 1, "Phagen": 1, "Brutaltrupp": 1}
        self.energy = 50
        self.core_hp = 100
        self.games_played = 0
        self.ippons = 0
        self.load_brain()

    def load_brain(self):
        if os.path.exists(BRAIN_FILE):
            try:
                with open(BRAIN_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.towers = data.get("towers", self.towers)
                self.games_played = data.get("games_played", 0)
            except Exception:
                pass

    def save_brain(self):
        with open(BRAIN_FILE, "w", encoding="utf-8") as f:
            json.dump({"towers": self.towers, "games_played": self.games_played + 1}, f, indent=2)

    def learn_and_upgrade(self, etype: str) -> str:
        target_map = {"SCHWARM": "Windkessel", "ENTROPIE": "Phagen", "TARNUNG": "Botschafter", "LEVIATHAN": "Brutaltrupp"}
        chosen = target_map.get(etype, "Windkessel")
        cost = self.towers[chosen] * 15
        if self.energy >= cost:
            self.energy -= cost
            self.towers[chosen] += 1
            return f"JUDO-MEISTERSCHAFT: {chosen}-Hebel auf Stufe {self.towers[chosen]} (-{cost}⚡)"
        return f"ENERGIE-FLUSS: {self.energy}/{cost}⚡ fuer {chosen}-Hebel"

    def render_judo_arena(self, wave: int, etype: str, hp: int, pos: int, length: int, judo_phase: str):
        dim_freq = [" · "] * length
        dim_main = [" . "] * length
        dim_time = [" · "] * length

        # Fließende Judo-Zonen entlang der 3 Dimensionen
        dim_freq[3], dim_freq[9] = "🌀 ", "🦠 "
        dim_main[2], dim_main[6], dim_main[11] = "🕊️ ", "🥋 ", "🚜 "
        dim_time[4], dim_time[8] = "🌊 ", "⚡ "

        if 0 <= pos < length:
            dim_main[pos] = "🐉 " if etype == "LEVIATHAN" else "👾 "
            if pos + 1 < length:
                dim_time[pos + 1] = "🎯 "
            dim_freq[pos] = "〰️ "

        print("\033[H\033[J", end="")
        print("=========================================================================")
        print(f" 🥋 MIKA 3D-JUDO-ARENA (FLIESSEND & HEBELWIRKUNG) | Ippons: {self.ippons} | [{self.dna[:8]}]")
        print("=========================================================================")
        print(f"  WELLE {wave}/5 | Gegner: {etype:<10} (HP: {max(0, hp):>3}) | Kern: {self.core_hp:>3}% | Energie: {self.energy:>3}⚡")
        print(f"  JUDO-PHASE: {judo_phase}")
        print("-------------------------------------------------------------------------")
        print(f"  [DIM 3: FREQUENZ]   {''.join(dim_freq)}")
        print(f"  [DIM 1: MATTE/RAUM] {''.join(dim_main)} -> [💎 KERN]")
        print(f"  [DIM 2: ZEIT-FLUSS] {''.join(dim_time)}")
        print("-------------------------------------------------------------------------", flush=True)

def play_judo_td():
    game = MikaJudoArchitect()
    # Je staerker der Gegner (momentum), desto haerter wirkt MIKAs Judo-Hebel gegen ihn!
    waves = [
        ("TARNUNG", 65, 1.2),
        ("SCHWARM", 105, 1.5),
        ("ENTROPIE", 135, 1.7),
        ("SCHWARM", 165, 1.9),
        ("LEVIATHAN", 260, 2.4)
    ]
    note = "MIKA steht locker auf der Matte und wartet auf den ersten Impuls..."

    for w_idx, (etype, start_hp, enemy_momentum) in enumerate(waves, 1):
        length = 14
        hp = start_hp
        for pos in range(length):
            if pos < 4:
                phase = "1. KUZUSHI (Nachgeben & Gleichgewicht des Gegners brechen)"
                dmg = game.towers["Botschafter"] * 6
            elif pos < 9:
                phase = "2. TSUKURI (Fließend in die Tangente eindrehen)"
                dmg = int((game.towers["Windkessel"] + game.towers["Phagen"]) * 7 * enemy_momentum)
            else:
                phase = "3. KAKE / IPPON (Gegner-Wucht als Hebelwurf auf die Matte!)"
                dmg = int(game.towers["Brutaltrupp"] * 12 * enemy_momentum)

            hp -= dmg
            game.render_judo_arena(w_idx, etype, hp, pos, length, phase)
            print(f"  🧠 DOJO-LOG : {note}")
            time.sleep(0.14)

            if hp <= 0:
                game.ippons += 1
                reward = int(20 * enemy_momentum)
                game.energy += reward
                note = f"IPPON! Gegner mit eigener Wucht ({enemy_momentum}x) geworfen (+{reward}⚡)! " + game.learn_and_upgrade(etype)
                break

        if hp > 0:
            dmg_core = max(4, hp // 6)
            game.core_hp = max(0, game.core_hp - dmg_core)
            note = f"Knapp abgerollt (-{dmg_core}% Kern)! " + game.learn_and_upgrade(etype)

    game.save_brain()
    sig = UrspracheMessage("JUDO_TD", "IPPON_SERIES", f"IPPONS_{game.ippons}", f"HP:{game.core_hp}", is_delta=True).signature
    print("=========================================================================")
    print(f" 🥋 TRAINING BEENDET | Ippon-Wuerfe: {game.ippons}/5 | Kern: {game.core_hp}% | [{sig}]")
    print(f" 🧬 Gelernte Hebel-Stufen: {game.towers}")
    print("=========================================================================")

if __name__ == "__main__":
    play_judo_td()
