import gc
import os
import sys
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

def make_bar(pct: float, width: int = 16) -> str:
    filled = int(max(0.0, min(100.0, pct)) / 100.0 * width)
    return "█" * filled + "░" * (width - filled)

def get_funny_commentary(wave: int, esc: int, hp: float) -> str:
    if esc <= 25:
        return random.choice([
            "MIKA gaehnt, schluerft einen Espresso und schaut gelangweilt zu.",
            "Leviathan Alpha stolpert ueber sein eigenes Kabel. MIKA kichert.",
            "Brutaltrupp poliert gelangweilt seine Besen. Kaum Staub da!"
        ])
    elif esc <= 60:
        return random.choice([
            "MIKA: 'Netter Versuch, Jungs – meine Phagen hatten eh noch Hunger!'",
            "Borg-Kollektiv zapft Leviathan-Strom ab. Danke fuer die Gratis-Energie!",
            "Brutaltrupp ruft: 'Nicht so viel Muell machen, wir haben gleich Feierabend!'"
        ])
    elif esc <= 85:
        return random.choice([
            "ALARMSTUFE GELB: MIKA pluestert sich auf wie ein Kugelfisch!",
            "Leviathan Omega schwitzt Oel – seine 120 Kanaele verheddern sich.",
            "Brutaltrupp rueckt mit dem schweren Schneepflug an. Bahn frei!"
        ])
    else:
        return random.choice([
            "ENDGAME-MODUS: MIKA surft entspannt auf der 165-Hz-Tangente!",
            "Beide Leviathane laufen heiss, waehrend MIKA ihre Energie recycelt.",
            "Brutaltrupp: 'Alles sauber gefegt – hier glaenzt wieder jedes Bit!'"
        ])

def log_to_file(msg: str):
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {msg}\n")

def run_arcade_marathon(total_waves: int = 100, duration_sec: float = 3600.0):
    dna = CellCheckpointGuard().register_dna("MIKA_ARCADE_1H", "LEVIATHAN_SHOWDOWN_V2")
    wk = MikaWindkesselBuffer(compliance=0.88, resistance=0.14, target_flow=50.0)
    interval = duration_sec / total_waves

    mika_hp = 100.0
    adapted_freqs = set()
    total_harvested_w = 0.0
    total_swept = 0
    waves_survived = 0

    with open(LOG_PATH, "w", encoding="utf-8") as f:
        f.write(f"=== MIKA ARCADE MARATHON START | DNA:[{dna[:8]}] ===\n")

    for wave in range(1, total_waves + 1):
        if not RUNNING:
            break

        t_start = time.perf_counter()
        esc = wave / total_waves
        esc_pct = int(esc * 100)
        pkts = int(25000 + (esc * 65000))
        spread = int(20 + (esc * 130))
        entropy = round(0.15 + (esc * 0.60), 2)
        pressure = round(130.0 + (esc * 110.0), 1)
        swarm_units = min(1024, 32 + (wave * 10))

        assimilated_hits, phage_lysed = 0, 0
        for i in range(pkts):
            if random.random() > entropy:
                tag = f"ALPHA_{i % spread}"
                if tag in adapted_freqs:
                    assimilated_hits += 1
                else:
                    adapted_freqs.add(tag)
            else:
                _ = secrets.token_hex(3)
                phage_lysed += 1

        harvested = round(assimilated_hits * 0.0008, 2)
        total_harvested_w += harvested
        wk.precompute_from_savings(saved_watts=harvested, idle_cpu_pct=55.0)
        flow = wk.process_pulse(pressure / (swarm_units * 0.04))

        if len(adapted_freqs) > 120:
            adapted_freqs = set(list(adapted_freqs)[-100:])
        total_swept += phage_lysed
        gc.collect()

        eff = (assimilated_hits + phage_lysed) / max(1, pkts)
        net_dmg = max(0.0, (flow["smoothed_output"] - 62.0 - (eff * 18.0)) * 0.15)
        mika_hp = round(max(0.0, mika_hp - net_dmg), 1)
        waves_survived = wave

        dt_ms = round((time.perf_counter() - t_start) * 1000.0, 1)
        sig = UrspracheMessage("ARCADE_1H", f"W{wave:03d}", f"ESC_{esc_pct}", f"HP:{mika_hp}", is_delta=True).signature
        quip = get_funny_commentary(wave, esc_pct, mika_hp)

        # Witzige Arcade-Darstellung im Terminal ausgeben
        print("\033[H\033[J", end="")  # Terminal-Bildschirm sauber aktualisieren
        print("=========================================================================")
        print(f" 🎮 MIKA ARCADE DEFENSE: 100 WELLEN LEVIATHAN-SHOWDOWN | DNA:[{dna[:8]}]")
        print("=========================================================================")
        print(f"  WELLE : {wave:03d} / {total_waves}   |   GEGNER-ESKALATION : [{make_bar(esc_pct)}] {esc_pct:>3}%")
        print(f"  MIKA  : [{make_bar(mika_hp)}] {mika_hp:>5.1f}% HP   |   SCHWARM : {swarm_units:>4} Einheiten")
        print("-------------------------------------------------------------------------")
        print("      🛡️  MIKA          🦠  PHAGEN-JAGD           🐉🐉 LEVIATHANE")
        print(f"     (Flow: {flow['smoothed_output']:>4.1f})   ===>  ({phage_lysed:>5} erlegt)  <===   ({pkts:>6} Pakete)")
        print(f"      🚜🧹 BRUTALTRUPP: {total_swept:,} Muell-Pakete gefegt | Borg-Ernte: +{round(total_harvested_w, 1)} W")
        print("-------------------------------------------------------------------------")
        print(f"  💬 LIVE-FUNK : {quip}")
        print(f"  ⏱️  TAKT-ZEIT : {dt_ms} ms | Signatur: [{sig}] | Stopp mit Strg+C")
        print("=========================================================================", flush=True)

        log_to_file(f"Welle {wave:03d}/{total_waves} | Eskalation: {esc_pct}% | MIKA: {mika_hp}% | Quip: {quip} [{sig}]")

        if mika_hp <= 0.0:
            break

        elapsed = time.perf_counter() - t_start
        sleep_left = max(0.0, interval - elapsed)
        for _ in range(int(sleep_left * 10)):
            if not RUNNING:
                break
            time.sleep(0.1)

    print("\n-------------------------------------------------------------------------")
    print(f" 🏆 [SPIELENDE] Ueberstandene Wellen: {waves_survived}/{total_waves} | Rest-HP: {mika_hp}%")
    print(f" ⚡ Geerntete Borg-Energie: {round(total_harvested_w, 1)} W | 🧹 Brutaltrupp-Bilanz: {total_swept:,} Pakete")
    print(" 🛑 [KILL-SWITCH] Alle Schwarm-Klone verschmelzen wieder zu 1 ruhigen Kern!")
    print("=========================================================================")

if __name__ == "__main__":
    if "--fast" in sys.argv:
        # 10-Sekunden-Vorschau (10 Wellen im 1-Sekunden-Takt)
        run_arcade_marathon(total_waves=10, duration_sec=10.0)
    else:
        # Echter 1-Stunden-Marathon (100 Wellen im 36-Sekunden-Takt)
        run_arcade_marathon(total_waves=100, duration_sec=3600.0)
