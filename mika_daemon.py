import os
import gc
import time
import signal
import datetime
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer
from mika_gpu_tuner import read_gpu_metrics
from mika_crossing_guard import AdaptiveLogisticsRouter

LOG_FILE = os.path.expanduser("~/mika_core/mika_care_log.txt")
RUNNING = True

def handle_kill_switch(signum, frame):
    global RUNNING
    RUNNING = False

signal.signal(signal.SIGINT, handle_kill_switch)
signal.signal(signal.SIGTERM, handle_kill_switch)

def write_log(line: str):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{ts}] {line}"
    print(entry, flush=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(entry + "\n")

def run_continuous_daemon(interval_sec: float = 5.0):
    dna = CellCheckpointGuard().register_dna("MIKA_DAEMON", "CONTINUOUS_CARE_V1")
    wk = MikaWindkesselBuffer(compliance=0.75, resistance=0.20, target_flow=55.0)
    router = AdaptiveLogisticsRouter('opera')
    trust_score = 80
    cycle = 0

    write_log(f"=== MIKA FORTLAUFENDER WAECHTER GESTARTET | DNA:[{dna[:8]}] (Takt: {interval_sec}s) ===")

    while RUNNING:
        cycle += 1
        route_res = router.route_traffic(force=(cycle == 1))
        if route_res['changed']:
            write_log(f'  -> [LOGISTIK] Browser-Spuren angepasst: {route_res["express"]} Express | {route_res["idle"]} Park-Spur')
        load1, _, _ = os.getloadavg()
        gpu = read_gpu_metrics()
        raw_stress = max(gpu["temp_c"], load1 * 22.0)
        flow = wk.process_pulse(raw_stress)

        if gpu["temp_c"] < 72.0 and load1 < 2.8:
            saved_w = max(0.0, 250.0 - gpu["limit_w"])
            idle_cpu = max(0.0, 100.0 - (load1 * 12.5))
            pre = wk.precompute_from_savings(saved_w, idle_cpu)
            trust_score = min(100, trust_score + 1)
            state = "OK_BIT=0 (Ruhig)"
            note = f"Flow: {flow['smoothed_output']} | Vorberechnet: +{pre['precompute_budget']} (Puffer: {pre['filled_buffer']}) | Vertrauen: {trust_score}%"
        elif gpu["temp_c"] < 82.0 and load1 < 4.5:
            gc.collect()
            compromise = round((raw_stress * 65.0) ** 0.5, 1)
            trust_score = max(40, trust_score - 2)
            state = "SELF_HEALED (Still)"
            note = f"Windkessel & Tangenten-Konsens ({compromise}) -> Kein Alarm."
        else:
            trust_score = max(10, trust_score - 10)
            state = "ALARM_BIT=1 (Hilfe!)"
            note = f"Dauerlast erkannt (GPU: {gpu['temp_c']}°C, Load: {load1:.2f})!"

        sig = UrspracheMessage("DAEMON", state[:11], f"C_{cycle}", f"T:{gpu['temp_c']}|L:{load1:.1f}", is_delta=True).signature
        write_log(f"Takt {cycle:04d} | GPU: {gpu['temp_c']}°C ({gpu['power_w']}W) | Load: {load1:.2f} | {state:<20} | {note} [{sig}]")

        # Unterteilter Schlaf, damit der Kill-Switch (Strg+C) sofort reagiert
        for _ in range(int(interval_sec * 10)):
            if not RUNNING:
                break
            time.sleep(0.1)

    end_sig = UrspracheMessage("DAEMON", "KILL_SWITCH", "CLEAN_STOP", f"CYCLES:{cycle}", is_delta=True).signature
    write_log(f"=== [KILL-SWITCH] MIKA-Waechter sauber & rueckstandsfrei beendet [{end_sig}] ===")

if __name__ == "__main__":
    run_continuous_daemon(interval_sec=5.0)
