from mika_core.ursprache import UrspracheMessage

class MikaWindkesselBuffer:
    def __init__(self, compliance: float = 0.65, resistance: float = 0.25, target_flow: float = 50.0):
        self.compliance = compliance
        self.resistance = resistance
        self.target_flow = target_flow
        self.stored_energy = 0.0

    def process_pulse(self, input_pulse: float) -> dict:
        delta = input_pulse - self.target_flow
        if delta > 0:
            absorbed = delta * self.compliance
            self.stored_energy += absorbed
            smoothed_out = input_pulse - absorbed
            phase = "SYSTOLE (Druck-Aufnahme / Dehnung)"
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

    def precompute_from_savings(self, saved_watts: float, idle_cpu_pct: float) -> dict:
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
