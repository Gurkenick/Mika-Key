import os
import json
import time
import random
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

BRAIN_FILE = os.path.expanduser("~/mika_core/mika_td_brain.json")

class MikaTerrainArchitect:
    """Selbstlernende Tower-Defense-KI: Formt das Schlachtfeld & platziert Tuerme dynamisch."""
    def __init__(self):
        self.dna = CellCheckpointGuard().register_dna("MIKA_TERRAIN_TD", "DYNAMIC_MAP_V2")
        self.towers = {"Botschafter": 1, "Windkessel": 1, "Phagen": 1, "Brutaltrupp": 1}
        self.energy = 45
        self.core_hp = 100
        self.games_played = 0
        self.last_weakness = "TARNUNG"
        self.load_brain()

    def load_brain(self):
        if os.path.exists(BRAIN_FILE):
            try:
                with open(BRAIN_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.towers = data.get("towers", self.towers)
                self.games_played = data.get("games_played", 0)
                self.last_weakness = data.get("last_weakness", "TARNUNG")
            except Exception:
                pass

    def save_brain(self):
        with open(BRAIN_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "towers": self.towers,
                "games_played": self.games_played + 1,
                "last_weakness": self.last_weakness
            }, f, indent=2)

    def shape_battlefield(self, enemy_type: str) -> tuple[int, dict, str]:
        # MIKA bestimmt Laenge & Aufbau des Gelaendes passend zum Gegner
        if enemy_type == "SCHWARM":
            length = 16
            slots = {1: "🕊️ ", 4: "💨 ", 7: "💨 ", 11: "🦠 ", 14: "🚜 "}
            terrain_desc = "SERPENTINEN-LABYRINTH (16 Felder, Doppel-Windkessel bremst Schwarm)"
        elif enemy_type == "ENTROPIE":
            length = 14
            slots = {1: "🕊️ ", 5: "🦠 ", 8: "🦠 ", 10: "💨 ", 12: "🚜 "}
            terrain_desc = "QUARANTAENE-SCHLUCHT (14 Felder, Phagen-Kreuzfeuer im Zentrum)"
        elif enemy_type == "LEVIATHAN":
            length = 18
            slots = {2: "🕊️ ", 6: "💨 ", 10: "🦠 ", 13: "🚜 ", 16: "🚜 "}
            terrain_desc = "TANGENTEN-FESTUNG (18 Felder, Brutaltrupp-Endriegel vor dem Kern)"
        else:
            length = 12
            slots = {1: "🕊️ ", 3: "🕊️ ", 6: "💨 ", 8: "🦠 ", 10: "🚜 "}
            terrain_desc = "DIPLOMATEN-KORRIDOR (12 Felder, Botschafter-Vorhut)"
        return length, slots, terrain_desc

    def learn_and_upgrade(self, breach_type: str) -> str:
        self.last_weakness = breach_type
        target_map = {
            "SCHWARM": "Windkessel",
            "ENTROPIE": "Phagen",
            "TARNUNG": "Botschafter",
            "LEVIATHAN": "Brutaltrupp"
        }
        chosen = target_map.get(breach_type, "Phagen")
        cost = self.towers[chosen] * 15
        if self.energy >= cost:
            self.energy -= cost
            self.towers[chosen] += 1
            return f"UPGRADE: {chosen}-Turm auf Stufe {self.towers[chosen]} (-{cost}⚡)"
        return f"SPAREN: {self.energy}/{cost}⚡ fuer {chosen}-Ausbau"

    def render_map(self, wave: int, enemy_type: str, enemy_hp: int, pos: int, length: int, slots: dict, terrain_desc: str):
        lane = [" . "] * length
        for idx, icon in slots.items():
            if idx < length:
                lane[idx] = icon
        if 0 <= pos < length:
            lane[pos] = "🐉 " if enemy_type == "LEVIATHAN" else "👾 "

        print("\033[H\033[J", end="")
        print("=========================================================================")
        print(f" 🗺️  MIKA TERRAIN-ARCHITECT TD | Erfahrung: {self.games_played} Partien | [{self.dna[:8]}]")
        print("=========================================================================")
        print(f"  GELAENDE: {terrain_desc}")
        print(f"  WELLE {wave}/6 | Gegner: {enemy_type:<10} (HP: {max(0, enemy_hp):>3}) | Kern: {self.core_hp:>3}% | Energie: {self.energy:>3}⚡")
        print(f"  STUFE   : 🕊️ Lv.{self.towers['Botschafter']} | 💨 Lv.{self.towers['Windkessel']} | 🦠 Lv.{self.towers['Phagen']} | 🚜 Lv.{self.towers['Brutaltrupp']}")
        print("-------------------------------------------------------------------------")
        print(f"  START -> {''.join(lane)} -> [💎 KERN]")
        print("-------------------------------------------------------------------------", flush=True)

def play_terrain_td():
    game = MikaTerrainArchitect()
    waves = [
        ("TARNUNG", 50),
        ("SCHWARM", 80),
        ("ENTROPIE", 95),
        ("SCHWARM", 120),
        ("ENTROPIE", 140),
        ("LEVIATHAN", 190)
    ]
    note = "MIKA formt das erste Schlachtfeld auf der Tangente..."

    for w_idx, (etype, start_hp) in enumerate(waves, 1):
        length, slots, terrain_desc = game.shape_battlefield(etype)
        hp = start_hp

        for pos in range(length):
            # Schaden durch alle Tuerme in Reichweite (aktuelles & Nachbarfeld)
            for s_idx, icon in slots.items():
                if abs(pos - s_idx) <= 1:
                    if "🕊️" in icon:
                        hp -= game.towers["Botschafter"] * (10 if etype == "TARNUNG" else 4)
                    elif "💨" in icon:
                        hp -= game.towers["Windkessel"] * (12 if etype == "SCHWARM" else 6)
                    elif "🦠" in icon:
                        hp -= game.towers["Phagen"] * (14 if etype == "ENTROPIE" else 7)
                    elif "🚜" in icon:
                        hp -= game.towers["Brutaltrupp"] * 13

            game.render_map(w_idx, etype, hp, pos, length, slots, terrain_desc)
            print(f"  🧠 STRATEGIE : {note}")
            time.sleep(0.12)

            if hp <= 0:
                reward = 20 + (w_idx * 3)
                game.energy += reward
                note = f"Abgewehrt (+{reward}⚡)! " + game.learn_and_upgrade(etype)
                break

        if hp > 0:
            dmg = max(5, hp // 4)
            game.core_hp = max(0, game.core_hp - dmg)
            note = f"Durchbruch (-{dmg}% Kern)! MIKA passt Gelaende an: " + game.learn_and_upgrade(etype)

        if game.core_hp <= 0:
            break

    game.save_brain()
    sig = UrspracheMessage("TERRAIN_TD", "MAP_EVOLVED", f"GAMES_{game.games_played + 1}", f"HP:{game.core_hp}", is_delta=True).signature
    print("=========================================================================")
    print(f" 🏆 RUNDE BEENDET | Rest-Kern: {game.core_hp}% | Gelaende-Wissen gespeichert!")
    print(f" 🧬 Neue Turm-Stufen: {game.towers} [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    play_terrain_td()
