import os
import shutil
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

def check_gpu_status():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,temperature.gpu,power.draw,memory.used,memory.total", "--format=csv,noheader,nounits"],
            stderr=subprocess.DEVNULL, text=True
        ).strip()
        parts = [p.strip() for p in out.split(",")]
        return f"{parts[0]} | Temp: {parts[1]}°C | Last: {parts[2]}W | VRAM: {parts[3]}/{parts[4]} MB"
    except Exception:
        return "Keine NVIDIA-GPU-Telemetrie aktiv (Fallback: CPU-Modus)"

def check_memory_and_disk():
    mem_info = {}
    with open("/proc/meminfo", "r") as f:
        for line in f:
            k, v = line.split(":", 1)
            mem_info[k.strip()] = int(v.strip().split()[0])
    total_gb = round(mem_info.get("MemTotal", 0) / (1024 * 1024), 1)
    avail_gb = round(mem_info.get("MemAvailable", 0) / (1024 * 1024), 1)
    disk = shutil.disk_usage(os.path.expanduser("~/mika_core"))
    free_gb = round(disk.free / (1024 ** 3), 1)
    return total_gb, avail_gb, free_gb

def run_doctor():
    dna = CellCheckpointGuard().register_dna("MIKA_SYS_DOCTOR", "HARDWARE_TANGENT_V1")
    load1, load5, load15 = os.getloadavg()
    tot_ram, avail_ram, free_disk = check_memory_and_disk()
    gpu_str = check_gpu_status()

    status = "OPTIMAL (Raum Alpha)" if load1 < 2.5 else "HOHE LAST (Raum Omega)"
    sig = UrspracheMessage("SYS_DOCTOR", "HEALTH_AUDIT", "LOCAL_HOST", f"RAM:{avail_ram}G|LOAD:{load1:.2f}", is_delta=True).signature

    print("=========================================================================")
    print(f" MIKA SYSTEM-DOKTOR – HARDWARE- & TANGENTEN-DIAGNOSE | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print(f"  System-Zustand    : {status}")
    print(f"  CPU-Last (1/5/15) : {load1:.2f} / {load5:.2f} / {load15:.2f}")
    print(f"  Arbeitsspeicher   : {avail_ram} GB frei von {tot_ram} GB")
    print(f"  Speicherplatz     : {free_disk} GB verfuegbar im Workspace")
    print(f"  Grafikkarte (GPU) : {gpu_str}")
    print("-------------------------------------------------------------------------")
    print(f"  Ursprache-Audit   : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_doctor()
