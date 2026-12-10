import gc
import os
import time
import signal
import random
import secrets
import datetime
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer

RUNNING = True
LOG_PATH = os.path.expanduser("~/mika_core/mika_marathon_1h.log")

def _handle_stop(sig, frame):
    global RUNNING
    RUNNING = False

signal.signal(signal.SIGINT, _handle_stop)
signal.signal(signal.SIGTERM, _handle_stop)

def log_event(msg: str):
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def run_one_hour_leviathan_marathon(total_waves: int = 100, duration_sec: float = 3600.0):
    dna = CellCheckpointGuard().register_dna("LEVIATHAN_1H_MARATHON", "ESCALATING_SIEGE_V1")
    wk = MikaWindkesselBuffer(compliance=0.88, resistance=0.14, target_flow=50.0)
    interval = duration_sec / total_waves  # 36.0 Sekunden pro Welle = 60 Minuten Gesamtzeit

    mika_integrity = 100.0
    adapted_freqs = set()
    total_harvested_w = 0.0
    total_swept = 0
    waves_survived = 0

    with open(LOG_PATH, "w", encoding="utf-8") as f:
        f.write(f"=== MIKA 1-STUNDEN-MARATHON START | DNA:[{dna[:8]}] ===\n")

    log_event("=========================================================================")
    log_event(f" MIKA 1-STUNDEN-DAUERTEST: 100 ESKALIERENDE LEVIATHAN-ANGRIFFE | [{dna[:8]}]")
    log_event(f" Takt: {total_waves} Wellen alle {interval:.1f}s (60 Min) | Abbruch jederzeit mit Strg+C")
    log_event("=========================================================================")

    for wave in range(1, total_waves + 1):
        if not RUNNING:
            break

        t_wave_start = time.perf_counter()

        # Leviathane ruesten mit jeder Welle massiv auf!
        escalation = wave / total_waves
        pkts = int(25000 + (escalation * 65000))              # 25.000 -> 90.000 Pakete/Welle
        channel_spread = int(20 + (escalation * 130))         # 20 -> 150 rotierende Kanaele
        entropy_ratio = round(0.15 + (escalation * 0.60), 2)  # 15% -> 75% reines Zufalls-Chaos
        pressure = round(130.0 + (escalation * 110.0), 1)     # 130 -> 240 Druck-Wucht
        swarm_units = min(1024, 32 + (wave * 10))

        assimilated_hits, phage_lysed = 0, 0
        for i in range(pkts):
            if random.random() > entropy_ratio:
                tag = f"ALPHA_{i % channel_spread}"
                if tag in adapted_freqs:
                    assimilated_hits += 1
                else:
                    adapted_freqs.add(tag)
            else:
                # Entropie-Erreger werden von MIKA-Phagen gezielt aufgeloest
                _ = secrets.token_hex(3)
                phage_lysed += 1

        # Borg-Energie-Ernte & Windkessel-Daempfung
        harvested = round(assimilated_hits * 0.0008, 2)
        total_harvested_w += harvested
        wk.precompute_from_savings(saved_watts=harvested, idle_cpu_pct=55.0)
        flow = wk.process_pulse(pressure / (swarm_units * 0.04))

        # Brutaltrupp raeumt sofort nach jeder Welle auf (verhindert RAM-Ueberlauf ueber 1h)
        if len(adapted_freqs) > 120:
            adapted_freqs = set(list(adapted_freqs)[-100:])
        swept_now = phage_lysed
        total_swept += swept_now
        gc.collect()

        # Schadens- & Stabilitaets-Bilanz dieser Welle
        defense_efficiency = (assimilated_hits + phage_lysed) / max(1, pkts)
        net_dmg = max(0.0, (flow["smoothed_output"] - 62.0 - (defense_efficiency * 18.0)) * 0.15)
        mika_integrity = round(max(0.0, mika_integrity - net_dmg), 1)
        waves_survived = wave

        dt_ms = round((time.perf_counter() - t_wave_start) * 1000.0, 1)
        sig = UrspracheMessage("MARATHON_1H", f"W{wave:03d}", f"ESC_{int(escalation*100)}", f"HP:{mika_integrity}", is_delta=True).signature

        log_event(
            f"Welle {wave:03d}/100 (Eskalation {int(escalation*100):>3}%) | Pkts: {pkts:>5} | "
            f"Schwarm: {swarm_units:>4} | Flow: {flow['smoothed_output']:>4.1f} | "
            f"MIKA: {mika_integrity:>5.1f}% | Tempo: {dt_ms:>5.1f}ms [{sig}]"
        )

        if mika_integrity <= 0.0:
            log_event("!!! SYSTEMGRENZE ERREICHT: Uebermacht hat Puffer durchbrochen -> Not-Kill-Switch !!!")
            break

        # Exakt auf den 36-Sekunden-Takt warten (unterbrechbar per Strg+C)
        elapsed = time.perf_counter() - t_wave_start
        sleep_left = max(0.0, interval - elapsed)
        for _ in range(int(sleep_left * 10)):
            if not RUNNING:
                break
            time.sleep(0.1)

    log_event("-------------------------------------------------------------------------")
    log_event(f" [MARATHON-BILANZ] Ueberstandene Wellen: {waves_survived}/100 | Rest-Integritaet: {mika_integrity}%")
    log_event(f" Geerntete Borg-Energie: {round(total_harvested_w, 1)} W | Brutaltrupp-Reinigung: {total_swept:,} Pakete")
    log_event(" [KILL-SWITCH] Alle Schwarm-Einheiten aufgeloest -> 1 ruhiger Kern aktiv.")
    log_event("=========================================================================")

if __name__ == "__main__":
    run_one_hour_leviathan_marathon(total_waves=100, duration_sec=3600.0)
