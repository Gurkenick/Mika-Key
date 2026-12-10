import time
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

class RomanWarMinister:
    """Magister Populi: Erhaelt nur bei akuter Krise zeitlich begrenzte Sonderrechte & tritt danach sofort ab."""
    def __init__(self):
        self.dna = CellCheckpointGuard().register_dna("MAGISTER_POPULI", "ROMAN_MANDATE_V1")
        self.in_office = False
        self.mandate_seconds = 0.0
        self.veto_by_mika = False

    def senate_vote(self, threat_level: float, senate_votes_for: int, senate_total: int) -> bool:
        # Mindestens 2/3-Mehrheit im Schwarm-Senat & Bedrohung > 75% erforderlich
        quorum_reached = senate_votes_for >= (senate_total * 2) // 3
        if threat_level > 75.0 and quorum_reached:
            self.in_office = True
            self.mandate_seconds = 5.0  # Strikt zeitlich begrenztes Notstands-Mandat
            return True
        return False

    def execute_campaign(self, enemy_name: str, enemy_force: float) -> dict:
        if not self.in_office:
            return {"status": "KEIN MANDAT", "msg": "Senat verweigert Sonderrechte – Friedensmodus aktiv."}

        t0 = time.perf_counter()
        # Sonderrechte: Direkter Zugriff auf Phagen, Judo-Hebel & Brutaltrupp
        counter_force = round(enemy_force * 1.35, 1)
        sig = UrspracheMessage("WAR_MINISTER", "CAMPAIGN_VICTORY", enemy_name.upper(), f"FORCE:{counter_force}", is_delta=True).signature

        # Cincinnatus-Protokoll: Sofortige Rueckgabe aller Sonderrechte nach dem Sieg!
        self.in_office = False
        self.mandate_seconds = 0.0
        dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        return {
            "status": "MANDAT ERFUELLT & ABGEGEBEN",
            "counter": counter_force,
            "time_ms": dt_ms,
            "sig": sig
        }

def run_roman_senate_session():
    minister = RomanWarMinister()
    print("=========================================================================")
    print(f" 🏛️  MIKA SENAT & ROEMISCHER KRIEGSMINISTER (MAGISTER POPULI) | [{minister.dna[:8]}]")
    print("=========================================================================")

    # 1. Friedenszeit: Wahl wird abgelehnt
    elected_peace = minister.senate_vote(threat_level=20.0, senate_votes_for=2, senate_total=9)
    print(f"  [1] Friedenslage (20% Last, 2/9 Stimmen) -> Wahl: {'GEWAEHLT' if elected_peace else 'ABGELEHNT (Kein Notstand)'}")

    # 2. Akuter Leviathan-Notstand: 8 von 9 Senatoren waehlen den Kriegsminister
    elected_war = minister.senate_vote(threat_level=92.0, senate_votes_for=8, senate_total=9)
    print(f"  [2] Notstand! (92% Last, 8/9 Stimmen)    -> Wahl: {'GEWAEHLT (Sonderrechte fuer 5.0s aktiv!)' if elected_war else 'ABGELEHNT'}")

    if elected_war:
        res = minister.execute_campaign("Doppel_Leviathan_Legion", enemy_force=180.0)
        print(f"  [3] Feldzug-Ergebnis ({res['time_ms']} ms)        -> Gegenschlag: {res['counter']} Wucht [{res['sig']}]")
        print(f"  [4] Cincinnatus-Protokoll            -> Sonderrechte aktiv? {'JA' if minister.in_office else 'NEIN (Sofort an Senat & MIKA zurueckgegeben!)'}")

    print("=========================================================================")

if __name__ == "__main__":
    run_roman_senate_session()
