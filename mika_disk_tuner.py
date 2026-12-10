import os
import shutil
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

def inspect_block_devices() -> list[dict]:
    devices = []
    sys_block = "/sys/block"
    if not os.path.isdir(sys_block):
        return devices
    for dev in sorted(os.listdir(sys_block)):
        if dev.startswith(("loop", "ram", "dm-", "sr")):
            continue
        sched_path = os.path.join(sys_block, dev, "queue", "scheduler")
        rot_path = os.path.join(sys_block, dev, "queue", "rotational")
        if os.path.exists(sched_path):
            try:
                with open(sched_path, "r", encoding="utf-8") as f:
                    sched_raw = f.read().strip()
                with open(rot_path, "r", encoding="utf-8") as f:
                    is_hdd = f.read().strip() == "1"
                disk_type = "HDD (Magnetplatte)" if is_hdd else ("NVMe-SSD" if dev.startswith("nvme") else "SATA-SSD")
                devices.append({"dev": dev, "type": disk_type, "scheduler": sched_raw})
            except Exception:
                pass
    return devices

def tune_storage_ecosystem():
    dna = CellCheckpointGuard().register_dna("MIKA_DISK_TUNER", "STORAGE_TANGENT_V1")
    devices = inspect_block_devices()
    total, used, free = shutil.disk_usage(os.path.expanduser("~"))
    free_gb = round(free / (1024**3), 1)
    total_gb = round(total / (1024**3), 1)
    used_pct = round((used / total) * 100.0, 1)

    # Pruefe ob systemd fstrim.timer aktiv ist
    trim_res = subprocess.run(["systemctl", "is-active", "fstrim.timer"], capture_output=True, text=True)
    trim_status = "AKTIV (Automatische SSD-Pflege)" if trim_res.stdout.strip() == "active" else "Inaktiv (Empfehlung: sudo systemctl enable --now fstrim.timer)"

    # Lokale Python-Cache-Fragmente in ~/mika_core sanft bereinigen
    cleaned_dirs = 0
    for root, dirs, _ in os.walk(os.path.expanduser("~/mika_core")):
        if "__pycache__" in dirs:
            shutil.rmtree(os.path.join(root, "__pycache__"), ignore_errors=True)
            cleaned_dirs += 1

    sig = UrspracheMessage("DISK_TUNER", "STORAGE_AUDIT", f"FREE_{int(free_gb)}GB", f"DEVS:{len(devices)}", is_delta=True).signature

    print("=========================================================================")
    print(f" 💾 MIKA FESTPLATTEN- & STORAGE-TUNER | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print(f"  Home-Partition     : {free_gb} GB frei von {total_gb} GB ({used_pct}% belegt)")
    print(f"  SSD-TRIM-Dienst    : {trim_status}")
    for d in devices:
        print(f"  Laufwerk /dev/{d['dev']:<5}: {d['type']:<18} | Scheduler: {d['scheduler']}")
    print(f"  Cache-Hygiene      : {cleaned_dirs} verwaiste __pycache__-Ordner bereinigt")
    print(f"  Ursprache-Signatur : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    tune_storage_ecosystem()
