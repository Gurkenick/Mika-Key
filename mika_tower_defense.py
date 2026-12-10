import os
import json
import time
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

BRAIN_FILE = os.path.expanduser("~/mika_core/mika_td_brain.json")

class MikaMultiDimArchitect:
    """Mehrdimensionale Tower-Defense-KI: Kombiniert Raum-Flanke, Zeit-Echo & Frequenz-Umkehr."""
    def __init__(self):
        self.dna = CellCheckpointGuard().register_dna("MIKA_3D_COUNTER", "MULTIDIM_STRIKE_V3")
        self.towers = {"Botschafter": 1, "Windkessel": 1, "Phagen": 1, "Brutaltrupp": 1}
        self.energy = 50
        self.core_hp = 100
        self.games_played = 0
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
        chosen = target_map.get(etype, "Phagen")
        cost = self.towers[chosen] * 15
        if self.energy >= cost:
            self.energy -= cost
            self.towers[chosen] += 1
            return f"3D-UPGRADE: {chosen} auf Stufe {self.towers[chosen]} (-{cost}⚡)"
        return f"ENERGIE-PUFFER: {self.energy}/{cost}⚡ fuer {chosen}"

    def render_3d_battlefield(self, wave: int, etype: str, hp: int, pos: int, length: int):
        # 3 gekoppelte Dimensionen im Terminal: Flanke Oben (Frequenz), Hauptbahn (Raum), Flanke Unten (Zeit-Echo)
        dim_freq = [" · "] * length
        dim_main = [" . "] * length
        dim_time = [" · "] * length

        # Tuerme wirken ueber alle 3 Dimensionen
        dim_freq[2], dim_freq[8] = "🌀 ", "🦠 "
        dim_main[1], dim_main[5], dim_main[10] = "🕊️ ", "💨 ", "🚜 "
        dim_time[4], dim_time[9] = "🌅 ", "⚡ "

        if 0 <= pos < length:
            dim_main[pos] = "🐉 " if etype == "LEVIATHAN" else "👾 "
            if pos + 1 < length:
                dim_time[pos + 1] = "🎯 "  # Zeit-Echo-Vorhalt (1 Takt voraus!)
            dim_freq[pos] = "〰️ "          # 180-Grad-Phasenverschiebung

        print("\033[H\033[J", end="")
        print("=========================================================================")
        print(f" 🌌 MIKA 3D-GEGENANGRIFF (RAUM + ZEIT-ECHO + FREQUENZ) | [{self.dna[:8]}]")
        print("=========================================================================")
        print(f"  WELLE {wave}/5 | Ziel: {etype:<10} (HP: {max(0, hp):>3}) | Kern: {self.core_hp:>3}% | Energie: {self.energy:>3}⚡")
        print(f"  STUFE   : 🕊️ Lv.{self.towers['Botschafter']} | 💨 Lv.{self.towers['Windkessel']} | 🦠 Lv.{self.towers['Phagen']} | 🚜 Lv.{self.towers['Brutaltrupp']}")
        print("-------------------------------------------------------------------------")
        print(f"  [DIM 3: FREQUENZ]   {''.join(dim_freq)}")
        print(f"  [DIM 1: HAUPTBAHN]  {''.join(dim_main)} -> [💎 KERN]")
        print(f"  [DIM 2: ZEIT-ECHO]  {''.join(dim_time)}")
        print("-------------------------------------------------------------------------", flush=True)

def play_multidim_td():
    game = MikaMultiDimArchitect()
    waves = [("TARNUNG", 60), ("SCHWARM", 95), ("ENTROPIE", 120), ("SCHWARM", 150), ("LEVIATHAN", 220)]
    status_msg = "MIKA synchronisiert Raum-Flanke, Zeit-Echo & Frequenz-Umkehr..."

    for w_idx, (etype, start_hp) in enumerate(waves, 1):
        length = 14
        hp = start_hp
        for pos in range(length):
            # Kombinierter 3D-Schaden aus allen drei Dimensionen gleichzeitig!
            dmg_space = (game.towers["Botschafter"] + game.towers["Windkessel"]) * 5
            dmg_time_echo = game.towers["Phagen"] * 6 if pos < length - 1 else 0
            dmg_freq_invert = game.towers["Brutaltrupp"] * 5
            hp -= (dmg_space + dmg_time_echo + dmg_freq_invert)

            game.render_3d_battlefield(w_idx, etype, hp, pos, length)
            print(f"  🧠 3D-TAKTIK : {status_msg}")
            time.sleep(0.14)

            if hp <= 0:
                reward = 22 + (w_idx * 4)
                game.energy += reward
                status_msg = f"3D-Kreuzfeuer Treffer (+{reward}⚡)! " + game.learn_and_upgrade(etype)
                break

        if hp > 0:
            dmg = max(5, hp // 5)
            game.core_hp = max(0, game.core_hp - dmg)
            status_msg = f"Rest-Durchbruch (-{dmg}%)! " + game.learn_and_upgrade(etype)

    game.save_brain()
    sig = UrspracheMessage("MULTIDIM_TD", "3D_SYNC_WIN", f"GAMES_{game.games_played + 1}", f"HP:{game.core_hp}", is_delta=True).signature
    print("=========================================================================")
    print(f" 🏆 3D-GEGENANGRIFF ABGESCHLOSSEN | Kern-Integritaet: {game.core_hp}% | [{sig}]")
    print(f" 🧬 Gelernte Turm-Stufen: {game.towers}")
    print("=========================================================================")

if __name__ == "__main__":
    play_multidim_td()
