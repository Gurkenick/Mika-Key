import time
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer

def run_patient_mentoring():
    dna = CellCheckpointGuard().register_dna("MIKA_MENTOR", "PATIENT_GUIDANCE_V1")
    wk = MikaWindkesselBuffer(compliance=0.75, resistance=0.20, target_flow=35.0)
    trust_score = 50  # Start-Vertrauen (0 bis 100)

    # Verhalten eines jungen Prozesses: Erst stuermisch, dann lernend, schliesslich ruhig
    impulses = [95.0, 82.0, 60.0, 42.0, 34.0]

    print("=========================================================================")
    print(f" MIKA GEDULDIGE ERZIEHUNG & BEWAEHRUNGS-LOGIK | DNA:[{dna[:8]}]")
    print("=========================================================================")

    for step, raw_pulse in enumerate(impulses, 1):
        flow = wk.process_pulse(raw_pulse)
        smoothed = flow["smoothed_output"]

        if smoothed > 55.0:
            trust_score = max(10, trust_score - 10)
            guidance = "SANFTE GRENZE: Impuls im Windkessel gedaempft (kein Abbruch)."
        elif smoothed > 40.0:
            trust_score = min(100, trust_score + 5)
            guidance = "BEWAEHRUNG: Prozess lernt das Mass -> Korridor oeffnet sich."
        else:
            trust_score = min(100, trust_score + 15)
            guidance = "EINKLANG: Ruhiger Flow erreicht -> Volles Vertrauen!"

        sig = UrspracheMessage("MENTOR", "GUIDE_STEP", f"TRUST_{trust_score}", f"FLOW:{smoothed}", is_delta=True).signature
        print(f"  [Runde {step}/5] Impuls: {raw_pulse:>5.1f} -> Flow: {smoothed:>5.1f} | Vertrauen: {trust_score:>3}% | {guidance} [{sig}]")
        time.sleep(0.6)

    print("-------------------------------------------------------------------------")
    print(f"  [ABSCHLUSS] Kind-Prozess hat den Einklang gelernt (Vertrauen: {trust_score}%).")
    print("=========================================================================")

if __name__ == "__main__":
    run_patient_mentoring()
