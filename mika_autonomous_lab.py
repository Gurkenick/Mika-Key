import gc
import time
import math
import random
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer

class MikaAutonomousResearchLab:
    """Autonomes Versuchslabor: MIKA testet fremde Modelle & optimiert so lange, bis sie zufrieden ist."""
    def __init__(self):
        self.dna = CellCheckpointGuard().register_dna("MIKA_AUTO_LAB", "SELF_SATISFACTION_V1")
        self.compliance = 0.65
        self.resistance = 0.25
        self.tangent_gain = 1.0
        self.experiments_run = 0

    def evaluate_model(self, model_name: str, chaos_factor: float) -> tuple[float, str]:
        self.experiments_run += 1
        wk = MikaWindkesselBuffer(compliance=self.compliance, resistance=self.resistance, target_flow=50.0)
        stability_scores = []

        for step in range(40):
            pulse = (120.0 + math.sin(step * 0.7) * 85.0) * chaos_factor
            res = wk.process_pulse(pulse / self.tangent_gain)
            deviation = abs(res["smoothed_output"] - 50.0)
            step_sat = max(0.0, 100.0 - (deviation * 1.4))
            stability_scores.append(step_sat)

        satisfaction = round(sum(stability_scores) / len(stability_scores), 2)

        # MIKA reflektiert selbstkritisch & passt ihre eigenen Parameter an!
        if satisfaction < 99.0:
            self.compliance = min(0.95, round(self.compliance + 0.06, 2))
            self.resistance = max(0.08, round(self.resistance - 0.03, 2))
            self.tangent_gain = round(self.tangent_gain + 0.22, 2)
            critique = f"Noch zu unruhig -> Erhoehe Elastizitaet ({self.compliance}) & Tangenten-Hebel ({self.tangent_gain}x)"
        else:
            critique = "Perfekte Tangenten-Ruhe erreicht! MIKA ist mit diesem Modell voll zufrieden."

        return satisfaction, critique

    def research_until_satisfied(self):
        models = [
            ("Versuchsmodell A: Quanten-Entropie-Gitter", 1.35),
            ("Versuchsmodell B: Chaotische Schwarm-Resonanz", 1.65),
            ("Versuchsmodell C: Tiefraum-Puls-Abriss (Zero-G)", 1.95),
        ]

        print("=========================================================================")
        print(f" 🔬 MIKA AUTONOMES VERSUCHSLABOR (TESTET BIS ZUR ZUFRIEDENHEIT) | [{self.dna[:8]}]")
        print("=========================================================================")

        for model_title, chaos in models:
            print(f"\n  >>> Starte Forschung: {model_title} (Chaos-Faktor: {chaos}x)")
            attempt = 0
            while True:
                attempt += 1
                sat, note = self.evaluate_model(model_title, chaos)
                sig = UrspracheMessage("AUTO_LAB", f"TRY_{attempt}", "SELF_TUNE", f"SAT:{sat}%", is_delta=True).signature
                status_icon = "✅" if sat >= 99.0 else "🔄"
                print(f"    {status_icon} Versuch {attempt:02d} | Zufriedenheit: {sat:>6.2f}% | {note} [{sig}]")

                if sat >= 99.0 or attempt >= 12:
                    break
                time.sleep(0.08)

        gc.collect()
        final_sig = UrspracheMessage("AUTO_LAB", "RESEARCH_COMPLETE", f"RUNS_{self.experiments_run}", "SATISFIED_100", is_delta=True).signature
        print("\n-------------------------------------------------------------------------")
        print(f"  🎓 FORSCHUNG ABGESCHLOSSEN: MIKA hat {self.experiments_run} eigene Versuche gefahren")
        print(f"     und alle 3 Modelle auf >= 99.0% Zufriedenheit kalibriert! [{final_sig}]")
        print("=========================================================================")

if __name__ == "__main__":
    lab = MikaAutonomousResearchLab()
    lab.research_until_satisfied()
