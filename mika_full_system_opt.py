import gc
import os
import time
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_gpu_tuner import read_gpu_metrics
from mika_ursprache_driver import UrspracheDriverBridge
from mika_disk_tuner import tune_storage_ecosystem, SSDControllerLogic
from mika_steam_tuner import tune_steam_ecosystem
from mika_net_tuner import tune_internet_connection
from mika_crossing_guard import AdaptiveLogisticsRouter

def run_master_system_optimization():
    dna = CellCheckpointGuard().register_dna("MIKA_MASTER_OPT", "FULL_SYSTEM_TANGENT_V1")
    t0 = time.perf_counter()

    print("=========================================================================")
    print(f" ⚡ MIKA MASTER-SYSTEM-OPTIMIERUNG (ALLE SCHICHTEN) | DNA:[{dna[:8]}]")
    print("=========================================================================\n")

    # 1. Ursprache-Treiber-Bruecke aktivieren & 1-Bit-Delta pruefen
    drv = UrspracheDriverBridge()
    drv.dispatch_driver_command("SYSTEM_UI", "SET_TANGENT", "165HZ_200W")
    drv.dispatch_driver_command("SYSTEM_UI", "SET_TANGENT", "165HZ_200W")
    print(f"  [TREIBER-BRUECKE] 1-Bit-Delta aktiv (Echo-Ersparnis: {drv.suppressed_calls} Aufruf geschont)\n")

    # 2. Storage & SSD-Hygiene
    tune_storage_ecosystem()
    ssd = SSDControllerLogic(block_size=8)
    ssd.coalesce_and_balance([f"OPT_EV_{i}" for i in range(16)])
    print()

    # 3. Steam- & Proton-Tangente
    tune_steam_ecosystem()
    print()

    # 4. Internet- & BBR-Pruefung
    tune_internet_connection()
    print()

    # 5. Browser-Logistik (Express- vs. Park-Spur)
    router = AdaptiveLogisticsRouter("opera")
    route_res = router.route_traffic(force=True)

    # 6. Brutaltrupp RAM- & Daemon-Check
    swept = gc.collect()
    daemon_check = subprocess.run(["pgrep", "-f", "mika_daemon.py"], capture_output=True, text=True)
    daemon_active = bool(daemon_check.stdout.strip())
    if not daemon_active:
        subprocess.Popen(["python3", os.path.expanduser("~/mika_core/mika_daemon.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        daemon_status = "Neu gestartet (Hintergrund-Waechter aktiv)"
    else:
        daemon_status = f"Aktiv (PID {daemon_check.stdout.strip().splitlines()[0]})"

    gpu = read_gpu_metrics()
    dt_ms = round((time.perf_counter() - t0) * 1000.0, 1)
    sig = UrspracheMessage("MASTER_OPT", "SYSTEM_ALIGNED", "165HZ_200W", f"TIME:{dt_ms}ms", is_delta=True).signature

    print("\n=========================================================================")
    print(" 🏆 GESAMT-BILANZ DER MIKA SYSTEM-OPTIMIERUNG")
    print("=========================================================================")
    print(f"  GPU-Tangente       : {gpu['name']} | {gpu['temp_c']}°C | {gpu['power_w']}W / {gpu['limit_w']}W")
    print(f"  Browser-Logistik   : {route_res['express']} Express-Tabs | {route_res['idle']} Park-Tabs")
    print(f"  Hintergrund-Daemon : {daemon_status}")
    print(f"  RAM-Reinigung      : {swept} verwaiste Objekte bereinigt")
    print(f"  Gesamtdauer        : {dt_ms} ms | Ursprache-Signatur: [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_master_system_optimization()
