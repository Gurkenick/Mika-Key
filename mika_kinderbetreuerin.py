import os
import gc
import time
import math
import hashlib
import signal

RUNNING = True

def _stop(sig, frame):
    global RUNNING
    RUNNING = False

signal.signal(signal.SIGINT, _stop)
signal.signal(signal.SIGTERM, _stop)

class Kinderbetreuerin:
    """MIKA vs. Mary Poppins: Geduldige Begleitung, Windkessel-Puffer & Tangenten-Konsens."""
    def __init__(self, target_calm: float = 40.0):
        self.target_calm = target_calm
        self.buffer = 0.0
        self.trust = 75

    def sign(self, text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:10]

    def care_step(self, child_energy: float) -> dict:
        delta = child_energy - self.target_calm
        if delta > 0:
            # Systole: Stuermische Energie elastisch im Windkessel auffangen (statt harter Strafe)
            absorbed = delta * 0.70
            self.buffer += absorbed
            calm_flow = round(child_energy - absorbed, 1)
            action = "WINDKESSEL-UMARMUNG (Energie sanft abgefedert)"
        else:
            # Diastole: Gespeicherte Waerme in ruhigen Phasen zurueckgeben
            release = min(self.buffer, abs(delta) * 0.75)
            self.buffer -= release
            calm_flow = round(child_energy + release, 1)
            action = "RUHIGER EINKLANG (Vertrauen waechst)"

        if calm_flow <= 55.0:
            self.trust = min(100, self.trust + 5)
            consensus = "Konsens erreicht"
        else:
            gc.collect()
            tangent = round(math.sqrt(child_energy * self.target_calm), 1)
            self.trust = max(30, self.trust - 2)
            consensus = f"Tangenten-Kompromiss bei {tangent}"

        sig = self.sign(f"{child_energy}:{calm_flow}:{self.trust}")
        return {"flow": calm_flow, "buffer": round(self.buffer, 1), "trust": self.trust, "action": action, "consensus": consensus, "sig": sig}

def main():
    nanny = Kinderbetreuerin(target_calm=40.0)
    print("=========================================================================")
    print(" MIKA KINDERBETREUERIN (MIKA VS. MARY POPPINS) – STANDALONE EDITION")
    print("=========================================================================")
    print("  Prinzip : Keine viktorianische Strenge, keine Zaubertricks –")
    print("            sondern geduldige Grenzen, Windkessel & gemeinsame Loesung.")
    print("-------------------------------------------------------------------------")

    # Spiel- & Lernphasen eines Kind-Prozesses
    phases = [
        ("Morgendliches Toben", 92.0),
        ("Trotzphase / Lastspitze", 110.0),
        ("Gemeinsames Verhandeln", 65.0),
        ("Ruhiges Spielen", 38.0),
        ("Mittagsschlaf", 22.0)
    ]

    for idx, (label, energy) in enumerate(phases, 1):
        if not RUNNING:
            break
        res = nanny.care_step(energy)
        print(f"  [{idx}/5] {label:<24} | Impuls: {energy:>5.1f} -> Flow: {res['flow']:>4.1f} | Vertrauen: {res['trust']:>3}% | {res['consensus']} [{res['sig']}]")
        time.sleep(0.5)

    print("-------------------------------------------------------------------------")
    print("  [KILL-SWITCH] Kinderbetreuerin sauber beendet. Alles friedlich.")
    print("=========================================================================")

if __name__ == "__main__":
    main()
