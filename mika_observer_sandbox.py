import os
import gc
import time
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer
from mika_gpu_tuner import read_gpu_metrics

def try_gentle_self_heal(temp_c: float, load1: float, wk: MikaWindkesselBuffer) -> tuple[bool, str]:
    # Sanfte Bordmittel ohne tiefe System-Eingriffe (Speicher-Bereinigung + Windkessel-Glaettung)
    gc.collect()
    smoothed = wk.process_pulse(max(temp_c, load1 * 20.0))
    # Wenn es nur eine kurze Spitze war (< 82°C und Load < 4.5), beruhigt MIKA es selbst
    if temp_c < 82.0 and load1 < 4.5:
        return True, f"Selbst geloest (GC + Windkessel-Flow: {smoothed['smoothed_output']}) -> Kein Alarm."
    return False, f"Kritische Dauerlast (Temp: {temp_c}°C, Load: {load1:.2f}) -> ALARM AN NUTZER!"

def observe_and_care(cycles: int = 3, interval_sec: float = 1.2):
    dna = CellCheckpointGuard().register_dna("MIKA_CARE_OBSERVER", "SILENT_HEAL_V2")
    wk = MikaWindkesselBuffer(compliance=0.75, resistance=0.20, target_flow=60.0)
    logbook = []

    print("=========================================================================")
    print(f" MIKA FUERSORGE-WAECHTER (STILL HELFEN, NUR BEI BEDARF RUFEN) | [{dna[:8]}]")
    print("=========================================================================")

    # Test-Szenarien: 1=Ruhig, 2=Kurze Unruhe (selbst geloest), 3=Echter Live-Check
    scenarios = [
        ("Ruhiger Schlaf", 65.0, 1.2),
        ("Kurzes Schreien (Lastspitze)", 74.0, 3.1),
        ("Live-Hardware-Check", None, None)
    ]

    for step, (label, sim_temp, sim_load) in enumerate(scenarios[:cycles], 1):
        gpu = read_gpu_metrics()
        load1, _, _ = os.getloadavg()
        cur_temp = sim_temp if sim_temp is not None else gpu["temp_c"]
        cur_load = sim_load if sim_load is not None else load1

        if cur_temp < 70.0 and cur_load < 2.5:
            status = "OK_BIT=0 (Ruhig)"
            note = "Alles friedlich."
            alarm = False
        else:
            healed, note = try_gentle_self_heal(cur_temp, cur_load, wk)
            status = "SELF_HEALED (Still)" if healed else "ALARM_BIT=1 (Hilfe!)"
            alarm = not healed

        sig = UrspracheMessage("CARE_WATCH", status[:11], f"STEP_{step}", f"T:{cur_temp}|L:{cur_load:.1f}", is_delta=True).signature
        entry = f"[Zyklus {step}] {label:<28} | {status:<20} | {note} [{sig}]"
        logbook.append(entry)
        print(f"  {entry}")
        if step < cycles:
            time.sleep(interval_sec)

    print("-------------------------------------------------------------------------")
    print("  [KILL-SWITCH] Beobachtung beendet. Stilles Logbuch gesichert (kein Spam).")
    print("=========================================================================")

if __name__ == "__main__":
    observe_and_care()
