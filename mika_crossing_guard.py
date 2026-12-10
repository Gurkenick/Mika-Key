import os
import math
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer
from mika_gpu_tuner import read_gpu_metrics

class AdaptiveLogisticsRouter:
    def __init__(self, browser_name: str = "opera"):
        self.browser = browser_name
        self.wk = MikaWindkesselBuffer(compliance=0.75, resistance=0.20, target_flow=30.0)
        self.last_pid_hash = ""

    def compute_dynamic_threshold(self) -> tuple[float, int]:
        # Tangenten-Berechnung aus GPU-Temperatur & CPU-Last
        gpu = read_gpu_metrics()
        load1, _, _ = os.getloadavg()
        headroom = max(10.0, 90.0 - gpu["temp_c"])
        # Je kuehler der PC, desto grosszuegiger die Express-Spur
        cpu_thresh = round(max(0.8, min(5.0, 12.0 / math.sqrt(headroom))), 2)
        ram_thresh = int(max(180000, min(450000, headroom * 14000)))
        return cpu_thresh, ram_thresh

    def route_traffic(self, force: bool = True) -> dict:
        try:
            out = subprocess.check_output(
                ["ps", "-C", self.browser, "-o", "pid=,%cpu=,rss="],
                stderr=subprocess.DEVNULL, text=True
            ).splitlines()
        except Exception:
            out = []

        pids_only = "".join(line.split()[0] for line in out if line.strip())
        if not force and pids_only == self.last_pid_hash:
            return {"changed": False, "express": 0, "idle": 0, "flow": 0.0}
        self.last_pid_hash = pids_only

        cpu_thresh, ram_thresh = self.compute_dynamic_threshold()
        exp, idle, total_cpu = 0, 0, 0.0

        for line in out:
            parts = line.strip().split()
            if len(parts) == 3:
                pid, cpu, rss = parts[0], float(parts[1]), int(parts[2])
                total_cpu += cpu
                if cpu > cpu_thresh or rss > ram_thresh:
                    exp += 1
                    subprocess.run(["renice", "-n", "-5", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    subprocess.run(["ionice", "-c", "2", "-n", "0", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    idle += 1
                    subprocess.run(["renice", "-n", "5", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    subprocess.run(["ionice", "-c", "3", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        flow = self.wk.process_pulse(total_cpu)
        return {"changed": True, "express": exp, "idle": idle, "flow": flow["smoothed_output"], "cpu_t": cpu_thresh, "ram_t": ram_thresh // 1000}

def optimize_browser_logistics(browser_name: str = "opera"):
    dna = CellCheckpointGuard().register_dna("MIKA_ADAPTIVE_ROUTER", "TANGENT_LANES_V3")
    router = AdaptiveLogisticsRouter(browser_name)
    res = router.route_traffic(force=True)
    sig = UrspracheMessage("LOGISTICS", "ADAPTIVE_SORT", browser_name.upper(), f"E:{res['express']}|I:{res['idle']}", is_delta=True).signature

    print("=========================================================================")
    print(f" MIKA ADAPTIVER LOGISTIK-ALGORITHMUS | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print(f"  Dynamische Schwelle : > {res['cpu_t']}% CPU oder > {res['ram_t']} MB RAM")
    print(f"  Express-Spur (Aktiv): {res['express']:>2} Prozesse -> Sofort-Reaktion")
    print(f"  Park-Spur (Schlaf)  : {res['idle']:>2} Prozesse -> Ruhe-Puffer")
    print(f"  Windkessel-Flow     : {res['flow']} | Signatur: [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    optimize_browser_logistics("opera")
