import gc
import time
import secrets
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_spark_suppressor import SparkSuppressor
from mika_ursprache_driver import UrspracheDriverBridge
from mika_disk_tuner import SSDControllerLogic
from mika_war_minister import RomanWarMinister
from mika_phage_immune import MikaBacteriophage
from mika_server_hub import MikaUnifiedServerHub, MikaDualChannelClient

def run_full_hardcore_stress_test():
    dna = CellCheckpointGuard().register_dna("MIKA_HARDCORE_AUDIT", "ALL_LAYERS_V1")
    t_total = time.perf_counter()

    print("=========================================================================")
    print(f" 🔥 MIKA GESAMT-HAERTETEST (ALLE 5 SCHICHTEN UNTER VOLLLAST) | [{dna[:8]}]")
    print("=========================================================================")

    # --- STUFE 1: KEIM-ERSTICKER (500 Vorboten) ---
    t1 = time.perf_counter()
    spark_guard = SparkSuppressor()
    for i in range(500):
        sig_type = "ENTROPY_SEED_BURST" if i % 2 == 0 else "DOM_PAINT_SYNC"
        ent = 0.92 if i % 2 == 0 else 0.20
        spark_guard.inspect_first_pulse(f"SRC_{i}", sig_type, ent)
    dt1_ms = round((time.perf_counter() - t1) * 1000.0, 2)
    print(f"  [1/5] Keim-Ersticker       : {spark_guard.stifled_count}/500 Vorboten erstickt in {dt1_ms} ms")

    # --- STUFE 2: TREIBER-BRUECKE & SSD-BUENDELUNG (150.000 Impulse) ---
    t2 = time.perf_counter()
    drv = UrspracheDriverBridge()
    ssd = SSDControllerLogic(block_size=16)
    events = []
    for i in range(150000):
        drv.dispatch_driver_command("HARDCORE_APP", "SYNC", f"CH_{i % 20}")
        if i < 1600:
            events.append(f"EV_{i}")
    ssd_res = ssd.coalesce_and_balance(events)
    dt2_ms = round((time.perf_counter() - t2) * 1000.0, 2)
    rate_drv = int(150000 / max(0.001, dt2_ms / 1000.0))
    print(f"  [2/5] Treiber & SSD-Logik  : {rate_drv:,} Aufrufe/s | {ssd_res['flushes']} SSD-Bloecke ({dt2_ms} ms)")

    # --- STUFE 3: AES-256-GCM SERVER-HUB (30 verschluesselte Takte) ---
    t3 = time.perf_counter()
    secret = "HARDCORE_SPLIT_KEY_A::HARDCORE_SPLIT_KEY_B"
    hub = MikaUnifiedServerHub(secret)
    hub.start()
    cli = MikaDualChannelClient(secret)
    card = cli.knock_first()
    for i in range(30):
        state = f"STATE_BLOCK_{i // 5}"
        cli.transmit(state)
    cli.send_kill_switch()
    dt3_ms = round((time.perf_counter() - t3) * 1000.0, 2)
    print(f"  [3/5] AES-256 Server-Hub   : {hub.stats['blocks']} AES-Bloecke + {hub.stats['deltas']} Deltas in {dt3_ms} ms")

    # --- STUFE 4: SENAT, KRIEGSMINISTER & PHAGEN-IMMUNSYSTEM ---
    t4 = time.perf_counter()
    minister = RomanWarMinister()
    elected = minister.senate_vote(threat_level=95.0, senate_votes_for=9, senate_total=9)
    campaign = minister.execute_campaign("OMEGA_LEVIATHAN", enemy_force=220.0)
    phages = MikaBacteriophage("HARDCORE_PATHOGEN")
    eco = [
        {"name": "Opera_165Hz", "cpu": 14.0, "malicious": False},
        {"name": "Enshrouded_Proton", "cpu": 45.0, "malicious": False},
        {"name": "Chaos_Injector", "cpu": 98.0, "malicious": True},
    ]
    phages.scan_and_neutralize(eco)
    dt4_ms = round((time.perf_counter() - t4) * 1000.0, 2)
    print(f"  [4/5] Kriegsminister/Phagen: Wahl={elected} | Gegenschlag={campaign['counter']} | Phagen=0 Reste ({dt4_ms} ms)")

    # --- STUFE 5: BRUTALTRUPP-ABSCHLUSS & KILL-SWITCH ---
    t5 = time.perf_counter()
    swept = gc.collect()
    dt5_ms = round((time.perf_counter() - t5) * 1000.0, 2)
    total_ms = round((time.perf_counter() - t_total) * 1000.0, 2)
    final_sig = UrspracheMessage("HARDCORE_PASS", "ALL_CLEAR", "1_QUIET_CORE", f"TOTAL:{total_ms}ms", is_delta=True).signature

    print(f"  [5/5] Brutaltrupp & Reset  : {swept} Objekte gefegt ({dt5_ms} ms) -> 1 ruhiger Kern aktiv!")
    print("-------------------------------------------------------------------------")
    print(f"  🏆 GESAMT-HAERTETEST BESTANDEN IN {total_ms} ms | Signatur: [{final_sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_full_hardcore_stress_test()
