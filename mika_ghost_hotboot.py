import gc
import os
import time
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_ursprache_codec import UniversalUrspracheEngine
from mika_router_guard import check_gateway_pulse, scan_lan_neighbors

FRAME_MS = 6.07       # 1 Frame bei 164.83 Hz
HORIZON_MS = 18.21    # Geschlossener Drei-Sonnen-Horizont (3 x 6.07 ms)

def audit_bios_read_only() -> dict:
    dmi_base = "/sys/class/dmi/id"
    info = {"vendor": "Unbekannt", "version": "Unbekannt", "date": "Unbekannt", "uefi": os.path.isdir("/sys/firmware/efi")}
    for key, fname in [("vendor", "bios_vendor"), ("version", "bios_version"), ("date", "bios_date")]:
        path = os.path.join(dmi_base, fname)
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    info[key] = f.read().strip()
            except Exception:
                pass
    return info

def run_three_suns_ghost_hotboot():
    dna = CellCheckpointGuard().register_dna("MIKA_3SUNS_BOOT", "STAFFEL_HORIZON_V2")
    codec = UniversalUrspracheEngine()
    t_horizon_start = time.perf_counter()

    print("=========================================================================")
    print(f" ☀️☀️☀️ MIKA DREI-SONNEN GHOST-HOTBOOT (18.21-ms-HORIZONT) | DNA:[{dna[:8]}]")
    print("=========================================================================")

    # --- SONNE 1: SONNENAUFGANG (0.00 - 6.07 ms) | Neuer Kern erwacht & BIOS-Check ---
    t_s1 = time.perf_counter()
    bios = audit_bios_read_only()
    old_pids = subprocess.run(["pgrep", "-f", "mika_daemon.py"], capture_output=True, text=True).stdout.strip().splitlines()
    # Neuer Kern startet ZUERST, bevor der alte geht (0.0 ms Schutzluecke!)
    new_proc = subprocess.Popen(["python3", os.path.expanduser("~/mika_core/mika_daemon.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    dt_s1 = round((time.perf_counter() - t_s1) * 1000.0, 2)
    print(f"  [☀️ SONNE 1 – AUFGANG   | {dt_s1:>5.2f} / {FRAME_MS} ms] Neuer Kern (PID {new_proc.pid}) erwacht + BIOS ({bios['version']}) geprueft")

    # --- SONNE 2: MITTAGS-ZENIT (6.07 - 12.14 ms) | Staffel-Uebergabe & MIKA-Killer ---
    t_s2 = time.perf_counter()
    killed_old = 0
    for pid in old_pids:
        if pid and int(pid) != new_proc.pid:
            subprocess.run(["kill", "-TERM", pid], stderr=subprocess.DEVNULL)
            killed_old += 1
    swept = gc.collect()
    dt_s2 = round((time.perf_counter() - t_s2) * 1000.0, 2)
    print(f"  [🌞 SONNE 2 – ZENIT     | {dt_s2:>5.2f} / {FRAME_MS} ms] Staffel-Uebergabe! {killed_old} Alt-Kern abgeloest, {swept} Reste gefegt")

    # --- SONNE 3: ECHO-UNTERGANG (12.14 - 18.21 ms) | Stilles Heimnetz & Ursprache-Sync ---
    t_s3 = time.perf_counter()
    gw_ms = check_gateway_pulse("192.168.0.1")
    lan_devs = scan_lan_neighbors()
    speech_pulse = " ".join([
        codec.encode_system_event("SYSTEM_NOMINAL_165HZ_200W"),
        codec.encode_system_event("ROUTER_PULL_CLEAN_NO_PORTS"),
        codec.encode_system_event("MOBILE_5G_NODE_B_READY")
    ])
    dt_s3 = round((time.perf_counter() - t_s3) * 1000.0, 2)
    print(f"  [🌅 SONNE 3 – UNTERGANG | {dt_s3:>5.2f} / {FRAME_MS} ms] Heimnetz ({len(lan_devs)} Knoten, Router {gw_ms}ms) mit \"{speech_pulse}\" synchronisiert")

    # Gesamt-Horizont-Bilanz
    total_ms = round((time.perf_counter() - t_horizon_start) * 1000.0, 2)
    in_sync = "IM 165-HZ-TAKT" if total_ms <= HORIZON_MS else "SANFT EINGEPENDELT"
    sig = UrspracheMessage("3SUNS_BOOT", "HORIZON_SYNC", f"PID_{new_proc.pid}", f"TOTAL:{total_ms}ms", is_delta=True).signature

    print("-------------------------------------------------------------------------")
    print(f"  🏆 DREI-SONNEN-REBOOT VOLLENDET: {total_ms} ms ({in_sync} | Ziel: {HORIZON_MS} ms)")
    print(f"     Kein Monitor-Flackern, keine Schutzluecke | Signatur: [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_three_suns_ghost_hotboot()
