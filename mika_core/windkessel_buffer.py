from mika_core.ursprache import UrspracheMessage

class MikaWindkesselBuffer:
    def __init__(self, compliance: float = 0.65, resistance: float = 0.25, target_flow: float = 50.0):
        self.compliance = compliance      # Elastizitaet der Membran (Nachgeben bei Druck)
        self.resistance = resistance      # Stroemungswiderstand
        self.target_flow = target_flow    # Ruhige Ziel-Tangente
        self.stored_energy = 0.0          # Elastisch gespeichertes Potenzial

    def process_pulse(self, input_pulse: float) -> dict:
        # 1. Systole (Ueberdruck / Lastspitze): Elastische Wand dehnt sich & speichert Energie
        delta = input_pulse - self.target_flow
        if delta > 0:
            absorbed = delta * self.compliance
            self.stored_energy += absorbed
            smoothed_out = input_pulse - absorbed
            phase = "SYSTOLE (Druck-Aufnahme / Dehnung)"
        # 2. Diastole (Unterdruck / Pause): Elastische Wand zieht sich zusammen & gibt Energie ab
        else:
            release = min(self.stored_energy, abs(delta) * (1.0 - self.resistance))
            self.stored_energy -= release
            smoothed_out = input_pulse + release
            phase = "DIASTOLE (Sog-Ausgleich / Rueckfluss)"

        sig = UrspracheMessage(
            "WINDKESSEL", "FLOW_SMOOTH", phase[:12],
            f"IN:{input_pulse:.1f}|OUT:{smoothed_out:.1f}|BUF:{self.stored_energy:.1f}",
            is_delta=True
        ).signature

        return {
            "phase": phase,
            "raw_input": round(input_pulse, 2),
            "smoothed_output": round(smoothed_out, 2),
            "stored_buffer": round(self.stored_energy, 2),
            "sig": sig
        }

if __name__ == "__main__":
    wk = MikaWindkesselBuffer(compliance=0.70, resistance=0.20, target_flow=50.0)
    print("=== MIKA WINDKESSEL-FUNKTION (PULS-ZU-FLOW-GLAETTUNG) ===")
    for pulse in [120.0, 10.0, 140.0, 5.0, 45.0]:
        res = wk.process_pulse(pulse)
        print(f"  Puls: {res['raw_input']:>5.1f} -> Flow: {res['smoothed_output']:>5.1f} | Puffer: {res['stored_buffer']:>5.1f} | {res['phase']} [{res['sig']}]")

    def precompute_from_savings(self, saved_watts: float, idle_cpu_pct: float) -> dict:
        # Nutzt gesparte Energie & freie CPU-Zeit fuer O(1)-Vorberechnungen
        precompute_budget = round((saved_watts * 0.4) + (idle_cpu_pct * 0.6), 2)
        self.stored_energy = min(150.0, self.stored_energy + precompute_budget * self.compliance)
        sig = UrspracheMessage(
            "WINDKESSEL_PRE", "SAVINGS_REINVEST", "O1_CACHE",
            f"SAVED:{saved_watts}W|BUF:{self.stored_energy:.1f}", is_delta=True
        ).signature
        return {
            "precompute_budget": precompute_budget,
            "filled_buffer": round(self.stored_energy, 2),
            "sig": sig
        }
