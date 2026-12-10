import math
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

class MikaAmbassador:
    """Diplomatischer Gesandter: Uebersetzt fremde Protokolle & verhandelt Tangenten-Vertraege."""
    def __init__(self, envoy_name: str = "Botschafter_Alpha"):
        self.dna = CellCheckpointGuard().register_dna("MIKA_AMBASSADOR", "DIPLOMACY_V1")
        self.envoy_name = envoy_name
        self.treaties_signed = 0

    def negotiate_treaty(self, guest_name: str, guest_demand: float, system_cap: float, transparent: bool) -> dict:
        if not transparent:
            sig = UrspracheMessage("AMBASSADOR", "TREATY_DENIED", guest_name.upper(), "NO_TRANSPARENCY", is_delta=True).signature
            return {
                "status": "ABGELEHNT (Intransparent)",
                "accord": 0.0,
                "action": "Uebergabe an Honigtopf & Phagen-Abwehr",
                "sig": sig
            }

        # Tangenten-Vertrag: Geometrisches Mittel zwischen Gast-Wunsch & System-Schutz
        tangent_accord = round(math.sqrt(guest_demand * system_cap), 1)
        self.treaties_signed += 1
        sig = UrspracheMessage("AMBASSADOR", "TREATY_SIGNED", guest_name.upper(), f"ACCORD:{tangent_accord}", is_delta=True).signature
        return {
            "status": "VERTRAG GESCHLOSSEN",
            "accord": tangent_accord,
            "action": f"Freie Fahrt auf Tangenten-Spur ({tangent_accord} Einheiten)",
            "sig": sig
        }

def run_diplomatic_mission():
    envoy = MikaAmbassador("Gesandter_Pax")
    print("=========================================================================")
    print(f" MIKA BOTSCHAFTER-DIENST – FRIEDLICHE VERHANDLUNG & UEBERSPRACHE | [{envoy.dna[:8]}]")
    print("=========================================================================")

    visitors = [
        ("Steam_Proton_Game", 90.0, 50.0, True),
        ("Unbekannter_Tracker", 75.0, 40.0, False),
        ("Nachbar_Mika_Knoten", 45.0, 45.0, True),
    ]

    for guest, demand, cap, is_open in visitors:
        res = envoy.negotiate_treaty(guest, demand, cap, is_open)
        print(f"  Begegnung : {guest:<20} (Wunsch: {demand:>4.1f} | Schutz: {cap:>4.1f})")
        print(f"    Ergebnis: {res['status']:<26} -> {res['action']} [{res['sig']}]")
        print("-------------------------------------------------------------------------")

    print(f"  [BILANZ] {envoy.treaties_signed} friedliche Tangenten-Vertraege geschlossen (0 Gewalt noetig).")
    print("=========================================================================")

if __name__ == "__main__":
    run_diplomatic_mission()
