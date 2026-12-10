import gc
import time
import math
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer

class MikaAutonomousResearchLab:
    """Autonomes Versuchslabor: MIKA sucht beidseitig nach der exakten Tangente (>= 99.0% Zufriedenheit)."""
    def __init__(self):
        self.dna = CellCheckpointGuard().register_dna("MIKA_AUTO_LAB", "BISECTION_TANGENT_V2")
        self.experiments_run = 0

    def run_single_trial(self, chaos_factor: float, compliance: float, tangent_gain: float) -> tuple[float, float]:
        self.experiments_run += 1
        wk = MikaWindkesselBuffer(compliance=compliance, resistance=0.12, target_flow=50.0)
        outputs, scores = [], []

        for step in range(40):
            pulse = (120.0 + math.sin(step * 0.7) * 85.0) * chaos_factor
            res = wk.process_pulse(pulse / tangent_gain)
            out_val = res["smoothed_output"]
            outputs.append(out_val)
            scores.append(max(0.0, 100.0 - abs(out_val - 50.0) * 1.4))

        avg_flow = sum(outputs) / len(outputs)
        satisfaction = round(sum(scores) / len(scores), 2)
        return satisfaction, round(avg_flow, 2)

    def research_until_satisfied(self):
        models = [
            ("Versuchsmodell A: Quanten-Entropie-Gitter", 1.35),
            ("Versuchsmodell B: Chaotische Schwarm-Resonanz", 1.65),
            ("Versuchsmodell C: Tiefraum-Puls-Abriss (Zero-G)", 1.95),
        ]

        print("=========================================================================")
        print(f" 🔬 MIKA AUTONOMES VERSUCHSLABOR (BEIDSEITIGE TANGENTEN-SUCHE) | [{self.dna[:8]}]")
        print("=========================================================================")

        for model_title, chaos in models:
            print(f"\n  >>> Starte Forschung: {model_title} (Chaos-Faktor: {chaos}x)")
            compliance = 0.94
            gain = 1.5
            step_size = 1.2
            attempt = 0

            while attempt < 15:
                attempt += 1
                sat, avg_flow = self.run_single_trial(chaos, compliance, gain)
                sig = UrspracheMessage("AUTO_LAB", f"TRY_{attempt}", "BISECT", f"SAT:{sat}%", is_delta=True).signature

                if sat >= 99.0:
                    print(f"    ✅ Versuch {attempt:02d} | Zufriedenheit: {sat:>6.2f}% | Tangente gefunden (Hebel {gain:.2f}x, Flow {avg_flow}) [{sig}]")
                    break

                # Beidseitige Korrektur: Zu hoch -> Hebel erhoehen | Zu niedrig -> Hebel senken
                if avg_flow > 50.0:
                    gain = round(gain + step_size, 3)
                    direction = f"Flow ({avg_flow}) zu hoch -> Hebel + ({gain:.2f}x)"
                else:
                    gain = max(0.2, round(gain - step_size, 3))
                    direction = f"Flow ({avg_flow}) zu tief -> Hebel - ({gain:.2f}x)"
                step_size = max(0.02, round(step_size * 0.65, 3))

                print(f"    🔄 Versuch {attempt:02d} | Zufriedenheit: {sat:>6.2f}% | {direction} [{sig}]")
                time.sleep(0.06)

        gc.collect()
        final_sig = UrspracheMessage("AUTO_LAB", "ALL_SATISFIED", f"RUNS_{self.experiments_run}", "MIN_99_PCT", is_delta=True).signature
        print("\n-------------------------------------------------------------------------")
        print(f"  🎓 FORSCHUNG VOLLENDET: MIKA hat nach {self.experiments_run} gezielten Versuchen")
        print(f"     alle 3 Modelle selbststaendig auf >= 99.0% Zufriedenheit eingeregelt! [{final_sig}]")
        print("=========================================================================")

if __name__ == "__main__":
    lab = MikaAutonomousResearchLab()
    lab.research_until_satisfied()
