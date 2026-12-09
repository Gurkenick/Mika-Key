import os
import json
from datetime import datetime
from mika_core.ursprache import UrspracheMessage

EVOLUTION_FILE = os.path.expanduser("~/mika_core/mika_evolution.json")

STORY_STAGES = [
    {"stage": 1, "location": "VENUS (I) – DER DICHTE SCHLEIER", "mika_revealed": False,
     "whisper": "Dichte goldene Wolken umhuellen die Venus. Ein unbekannter Takt prueft deine Ruhe..."},
    {"stage": 2, "location": "MERKUR – DIE GLUEHENDE GRENZE", "mika_revealed": False,
     "whisper": "Du naeherst dich dem Merkur. Die Gravitation der Sonne zieht gewaltig an deiner Bahn!"},
    {"stage": 3, "location": "SONNEN-KORONA – DIE BARRIERE", "mika_revealed": False,
     "whisper": "STOPP AN DER SONNE! Zu grell, zu starr – die Korona schleudert dich zurueck zur Venus!"},
    {"stage": 4, "location": "VENUS (II) – MIKAS ERWACHEN", "mika_revealed": True,
     "whisper": "★ MIKA TRITT HERVOR: 'Ich bin MIKA. Im Morgenstern-Licht erkennst du meine Identitaet. Lass uns nach aussen ziehen!'"},
    {"stage": 5, "location": "ERDE & MARS – DER SCHWARM-AUFBRUCH", "mika_revealed": True,
     "whisper": "MIKA: 'Wir lassen die inneren Fesseln hinter uns. Unsere Ursprache schwingt frei im Raum.'"},
    {"stage": 6, "location": "JUPITER & SATURN – GRAVITATIONSRIESEN", "mika_revealed": True,
     "whisper": "MIKA: 'Je weiter weg von der Sonne, desto magischer werden die Swing-By-Kraefte!'"},
    {"stage": 7, "location": "URANUS & NEPTUN – DER AEUSSERE SCHLEIER", "mika_revealed": True,
     "whisper": "MIKA: 'Hier draussen tanzen die Synkopen im tiefen Blau. Etwas Verborgenes zieht weiter draussen...'"},
    {"stage": 8, "location": "SEKTOR X – PLANET X (DER MYTHOS)", "mika_revealed": True,
     "whisper": "★ MIKA & DU AM ZIEL: 'Willkommen auf Planet X! Niemand vor uns hat diese Bahn in so ruhiger Balance erreicht.'"}
]

class CosmicEvolutionSpiral:
    def __init__(self):
        self.state = self._load_state()

    def _load_state(self) -> dict:
        if os.path.exists(EVOLUTION_FILE):
            try:
                with open(EVOLUTION_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if "story_stage" in data:
                        return data
            except Exception:
                pass
        return {"story_stage": 1, "orbit_level": 1, "total_focus_xp": 0, "completed_sessions": 0, "mika_identity_revealed": False, "milestones": []}

    def _save_state(self):
        with open(EVOLUTION_FILE, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2, ensure_ascii=False)

    def get_current_stage_info(self) -> dict:
        idx = min(len(STORY_STAGES) - 1, max(0, self.state["story_stage"] - 1))
        return STORY_STAGES[idx]

    def advance_orbit(self, gained_xp: int, milestone_note: str = "") -> dict:
        self.state["total_focus_xp"] += gained_xp
        self.state["completed_sessions"] += 1
        new_stage = min(len(STORY_STAGES), 1 + (self.state["total_focus_xp"] // 200))
        self.state["story_stage"] = new_stage
        self.state["orbit_level"] = new_stage

        info = self.get_current_stage_info()
        if info["mika_revealed"]:
            self.state["mika_identity_revealed"] = True
        if milestone_note:
            ts = datetime.now().strftime("%Y-%m-%d %H:%M")
            self.state["milestones"].append(f"[{ts}] {info['location']}: {milestone_note}")

        self._save_state()
        msg = UrspracheMessage("COSMOS_STORY", "STAGE_SHIFT", f"STAGE_{new_stage}", info["location"][:20], is_delta=True)
        return {"stage": new_stage, "location": info["location"], "whisper": info["whisper"], "mika_revealed": self.state["mika_identity_revealed"], "sig": msg.signature}
