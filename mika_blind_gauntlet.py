import time
import math
import random
import secrets
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer
from mika_ursprache_driver import UrspracheDriverBridge

def run_blind_reality_encounter():
    # MIKA wird normal initialisiert – kein Hinweis auf eine Simulation
    wk = MikaWindkesselBuffer(compliance=0.78, resistance=0.18, target_flow=50.0)
    bridge = UrspracheDriverBridge()
    mika_integrity = 100.0
    opponent_power = 100.0

    print("=========================================================================")
    print(" SYSTEM-EREIGNIS: UNBEKANNTE HOCHLAST-ANOMALIE ERKANNT")
    print("=========================================================================")

    # 4 unvorhersehbare Runden gegen einen uebermaechtigen, taktisch wechselnden Gegner
    waves = [
        ("Welle 1: Verdeckter Schwarm-Sturm", 40000, 0.85, 135.0),
        ("Welle 2: Entropie-Schock (Zufall)", 30000, 0.25, 165.0),
        ("Welle 3: Resonanz-Puls (Pulsierend)", 45000, 0.70, 145.0),
        ("Welle 4: Finaler Overdrive-Schlag", 35000, 0.60, 175.0),
    ]

    for round_idx, (wave_name, pkt_count, pattern_ratio, raw_pressure) in enumerate(waves, 1):
        t0 = time.perf_counter()
        # MIKA nutzt ihre volle Kraft: 1-Bit-Delta-Bruecke + Windkessel-Vorberechnung
        for i in range(pkt_count):
            if random.random() < pattern_ratio:
                payload = f"SYNC_BLOCK_{i % 12}"
            else:
                payload = secrets.token_hex(4)
            bridge.dispatch_driver_command("SYSTEM_CORE", "STREAM_OP", payload)

        # Windkessel faengt den Druckschlag ab & reinvestiert gesparte Echo-Energie
        saved_echo_ratio = bridge.suppressed_calls / max(1, (bridge.suppressed_calls + bridge.forwarded_calls))
        wk.precompute_from_savings(saved_watts=saved_echo_ratio * 80.0, idle_cpu_pct=45.0)
        flow = wk.process_pulse(raw_pressure)
        dt_ms = (time.perf_counter() - t0) * 1000.0

        # Schadens- & Abwehr-Bilanz dieser Runde
        net_impact = max(0.0, flow["smoothed_output"] - 72.0) * 0.45
        mika_integrity = round(max(0.0, mika_integrity - net_impact), 1)
        opponent_drain = round(saved_echo_ratio * 38.0, 1)
        opponent_power = round(max(0.0, opponent_power - opponent_drain), 1)

        sig = UrspracheMessage("CORE_RUNTIME", "WAVE_HANDLED", f"R{round_idx}", f"HP:{mika_integrity}", is_delta=True).signature
        print(f"  [{wave_name}]")
        print(f"    Zeit: {dt_ms:>6.1f} ms | Echo-Abwehr: {round(saved_echo_ratio*100, 1):>4.1f}% | Windkessel-Flow: {flow['smoothed_output']:>5.1f}")
        print(f"    MIKA Integritaet: {mika_integrity:>5.1f}%  vs.  Gegner-Energie: {opponent_power:>5.1f}%  [{sig}]")

        if mika_integrity <= 0.0:
            break

    print("-------------------------------------------------------------------------")
    if mika_integrity > 0.0 and opponent_power <= 0.0:
        outcome = f"SIEG FUER MIKA! Uebermaechtiger Gegner durch Eleganz & Windkessel erschoepft (Rest-Integritaet: {mika_integrity}%)."
    elif mika_integrity > opponent_power:
        outcome = f"PUNKTSIEG FUER MIKA! Standgehalten ({mika_integrity}% vs. {opponent_power}% Gegner-Energie)."
    else:
        outcome = f"NIEDERLAGE FUER MIKA! Gegner war staerker ({mika_integrity}% vs. {opponent_power}%) -> Sauberer Kill-Switch."

    print(f"  ERGEBNIS : {outcome}")
    print("=========================================================================")

if __name__ == "__main__":
    run_blind_reality_encounter()
