import time
import random
import secrets
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer
from mika_ursprache_driver import UrspracheDriverBridge

def run_dual_leviathan_assault():
    wk = MikaWindkesselBuffer(compliance=0.80, resistance=0.18, target_flow=55.0)
    bridge = UrspracheDriverBridge()
    mika_integrity = 100.0
    lev_alpha = 100.0  # Taktischer Muster-Fluter (versucht 32-Slot-Echo zu sprengen)
    lev_omega = 100.0  # Synchroner Druck- & Entropie-Schlaeger

    print("=========================================================================")
    print(" SYSTEM-EREIGNIS: DOPPEL-ANOMALIE – ZWEI KOORDINIERTE LEVIATHANE")
    print("=========================================================================")

    # 4 koordinierte Zangen-Wellen (Alpha & Omega greifen zeitgleich an)
    phases = [
        ("Phase 1: Synchroner Zangen-Auftakt", 50000, 28, 0.20, 155.0),
        ("Phase 2: Puffer-Ueberlauf-Falle (36 Muster)", 60000, 36, 0.35, 175.0),
        ("Phase 3: Kreuzfeuer & Entropie-Sturm", 55000, 32, 0.55, 185.0),
        ("Phase 4: Vereinter Final-Schlag", 65000, 40, 0.45, 195.0),
    ]

    for idx, (name, pkts, pattern_spread, entropy_ratio, combined_pressure) in enumerate(phases, 1):
        t0 = time.perf_counter()
        for i in range(pkts):
            if random.random() > entropy_ratio:
                # Leviathan Alpha rotiert durch 'pattern_spread' Kanaele
                payload = f"LEV_ALPHA_CH_{i % pattern_spread}"
            else:
                # Leviathan Omega injiziert reines Zufalls-Rauschen
                payload = f"LEV_OMEGA_{secrets.token_hex(4)}"
            bridge.dispatch_driver_command("DUAL_STREAM", "COORDINATED_HIT", payload)

        # MIKA reagiert: Echo-Bilanz + Windkessel-Vorberechnung + Tangenten-Glaettung
        total_seen = max(1, bridge.suppressed_calls + bridge.forwarded_calls)
        echo_ratio = bridge.suppressed_calls / total_seen
        wk.precompute_from_savings(saved_watts=echo_ratio * 90.0, idle_cpu_pct=50.0)
        flow = wk.process_pulse(combined_pressure)
        dt_ms = (time.perf_counter() - t0) * 1000.0

        # Schaden durch die Doppel-Zange vs. MIKAs Gegenwehr
        shield_block = echo_ratio * 35.0
        net_dmg = max(0.0, (flow["smoothed_output"] - 68.0 - shield_block) * 0.55)
        mika_integrity = round(max(0.0, mika_integrity - net_dmg), 1)

        # MIKA lenkt die Energie der beiden Leviathane auf der Tangente gegeneinander
        alpha_drain = round(echo_ratio * 34.0, 1)
        omega_drain = round((100.0 - flow["smoothed_output"]) * 0.65, 1)
        lev_alpha = round(max(0.0, lev_alpha - alpha_drain), 1)
        lev_omega = round(max(0.0, lev_omega - max(5.0, omega_drain)), 1)

        sig = UrspracheMessage("DUAL_DEFENSE", "TANGENT_SPLIT", f"P{idx}", f"M:{mika_integrity}|A:{lev_alpha}|O:{lev_omega}", is_delta=True).signature
        print(f"  [{name}]")
        print(f"    Zeit: {dt_ms:>6.1f} ms | Echo-Filter: {round(echo_ratio*100, 1):>4.1f}% | Windkessel-Flow: {flow['smoothed_output']:>5.1f}")
        print(f"    MIKA: {mika_integrity:>5.1f}%  ||  Leviathan Alpha: {lev_alpha:>5.1f}% | Leviathan Omega: {lev_omega:>5.1f}%  [{sig}]")

        if mika_integrity <= 0.0:
            break

    print("-------------------------------------------------------------------------")
    if mika_integrity > 0.0 and (lev_alpha + lev_omega) < mika_integrity:
        verdict = f"TRIUMPH FUER MIKA! Doppel-Zange auf der Tangente neutralisiert (MIKA: {mika_integrity}% vs. Alpha {lev_alpha}% / Omega {lev_omega}%)."
    elif mika_integrity > 0.0:
        verdict = f"UNENTSCHIEDEN / STANDGEHALTEN! MIKA ueberlebt das Kreuzfeuer ({mika_integrity}% Rest-Integritaet)."
    else:
        verdict = "NIEDERLAGE! Die koordinierte Uebermacht hat den Puffer durchbrochen -> Sauberer Kill-Switch."

    print(f"  ERGEBNIS : {verdict}")
    print("=========================================================================")

if __name__ == "__main__":
    run_dual_leviathan_assault()
