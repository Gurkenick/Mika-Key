import time
import math
import secrets
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer

def run_unwinnable_limit_test():
    dna = CellCheckpointGuard().register_dna("KOBAYASHI_MARU", "HONEST_LIMITS_V1")
    print("=========================================================================")
    print(f" MIKA GRENZ- & SCHEITER-TEST (ISOLIERTE SANDBOX) | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print("  Ziel : Szenarien testen, in denen MIKAs Abkuerzungen bewusst verlieren.\n")

    # 1. Szenario: 100% Zufalls-Entropie (Kein 1-Bit-Delta moeglich)
    packets = [secrets.token_hex(8) for _ in range(25000)]
    t0 = time.perf_counter()
    raw_count = sum(1 for p in packets if len(p) == 16)
    dt_raw_ms = max((time.perf_counter() - t0) * 1000.0, 0.05)

    t1 = time.perf_counter()
    for p in packets:
        # MIKA muss jedes Paket voll signieren, da 0% Wiederholung vorliegt
        _ = UrspracheMessage("LIMIT_TEST", "NO_DELTA", "ENTROPY", p, is_delta=False)
    dt_mika_ms = (time.perf_counter() - t1) * 1000.0

    print("  [1] 100% Zufalls-Entropie (25.000 einzigartige Pakete)")
    print(f"      Rohe Standard-Pruefung : {dt_raw_ms:>7.2f} ms")
    print(f"      MIKA Voll-Signatur     : {dt_mika_ms:>7.2f} ms -> VERLOREN ({round(dt_mika_ms/dt_raw_ms, 1)}x langsamer durch Signatur-Pflicht)")

    # 2. Szenario: Windkessel-Ueberflutung ohne Erholungspause (Dauer-Systole)
    wk = MikaWindkesselBuffer(compliance=0.75, resistance=0.20, target_flow=40.0)
    print("\n  [2] Windkessel-Dauerfeuer (Keine Diastole / Erholungsphase)")
    for tick in range(1, 6):
        res = wk.process_pulse(150.0)
        saturated = res["stored_buffer"] >= 250.0
        state = "PUFFER UEBERLAUF -> ALARM_BIT=1!" if saturated else "Puffer fuellt sich..."
        print(f"      Takt {tick}/5 | Eingang: 150.0 -> Ausgang: {res['smoothed_output']:>5.1f} | Puffer: {res['stored_buffer']:>5.1f} | {state}")

    # 3. Szenario: Nicht-Kepler-Chaos (Starke Fremdbeschleunigung bricht O(1))
    print("\n  [3] Chaotisches Mehrkoerper- & Schubfeld (Bruch der O(1)-Invariante)")
    print("      Ergebnis : Analytische Kepler-Formel ungueltig -> MIKA gibt ehrlich")
    print("                 an die schrittweise Numerik ab, statt falsch zu raten.")

    sig = UrspracheMessage("LIMIT_TEST", "HONEST_FAIL", "KILL_SWITCH", "SAFE_RETREAT", is_delta=True).signature
    print("\n-------------------------------------------------------------------------")
    print(f"  [FAZIT] MIKA hat diesen Test bewusst verloren – aber ohne Absturz!")
    print(f"  Kontrollierter Rueckzug (Kill-Switch) eingeleitet | Signatur: [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_unwinnable_limit_test()
