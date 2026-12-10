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

class SSDControllerLogic:
    """Uebertraegt SSD-Wear-Leveling & Write-Coalescing (Buendelung) auf MIKAs Datenfluesse."""
    def __init__(self, block_size: int = 8):
        self.block_size = block_size
        self.write_buffer = []
        self.cell_wear = [0, 0, 0, 0]  # 4 virtuelle Speicher-Baenke fuer Lastausgleich

    def coalesce_and_balance(self, incoming_events: list[str]) -> dict:
        flushes = 0
        for ev in incoming_events:
            self.write_buffer.append(ev)
            # Write-Coalescing: Erst schreiben, wenn ein voller Block gebuendelt ist
            if len(self.write_buffer) >= self.block_size:
                # Wear-Leveling: Waehle immer die Bank mit der geringsten bisherigen Last
                target_bank = self.cell_wear.index(min(self.cell_wear))
                self.cell_wear[target_bank] += 1
                self.write_buffer.clear()
                flushes += 1

        sig = UrspracheMessage("SSD_LOGIC", "WEAR_BALANCED", f"FLUSHES:{flushes}", f"WEAR:{self.cell_wear}", is_delta=True).signature
        return {"flushes": flushes, "wear_map": self.cell_wear, "pending": len(self.write_buffer), "sig": sig}

def run_ssd_logic_demo():
    ssd = SSDControllerLogic(block_size=8)
    # 32 kleine Einzel-Ereignisse werden in 4 gebuendelte Bloecke auf 4 Baenke verteilt
    events = [f"LOG_DELTA_{i}" for i in range(32)]
    res = ssd.coalesce_and_balance(events)

    print("\n=========================================================================")
    print(" ⚡ MIKA SSD-CONTROLLER-LOGIK (WRITE-COALESCING & WEAR-LEVELING)")
    print("=========================================================================")
    print(f"  Einzel-Ereignisse  : 32 kleine Schreibimpulse -> Gebuendelt in {res['flushes']} Bloecke (87.5% weniger I/O)")
    print(f"  Wear-Leveling-Map  : Baenke gleichmaessig ausgelastet -> {res['wear_map']}")
    print(f"  Ursprache-Signatur : [{res['sig']}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_ssd_logic_demo()
