import os
import time
import shutil
import subprocess

class LinuxPowerSensors:
    def __init__(self):
        self.has_nvidia = shutil.which("nvidia-smi") is not None

    def read_gpu_watts(self) -> tuple:
        # 1. Versuch: NVIDIA GPU via nvidia-smi
        if self.has_nvidia:
            try:
                out = subprocess.check_output(
                    ["nvidia-smi", "--query-gpu=power.draw,name", "--format=csv,noheader,nounits"],
                    timeout=2, stderr=subprocess.DEVNULL
                ).decode().strip()
                if out:
                    parts = out.split(",")
                    watts = float(parts[0].strip())
                    name = parts[1].strip() if len(parts) > 1 else "NVIDIA GPU"
                    return round(watts, 1), name
            except Exception:
                pass

        # 2. Versuch: AMD / Intel GPU via /sys/class/hwmon
        try:
            for hw in sorted(os.listdir("/sys/class/hwmon")):
                hw_path = f"/sys/class/hwmon/{hw}"
                name_file = os.path.join(hw_path, "name")
                driver = open(name_file).read().strip() if os.path.exists(name_file) else ""
                if driver in {"amdgpu", "i915", "xe", "radeon"}:
                    for pfile in ["power1_average", "power1_input"]:
                        p_path = os.path.join(hw_path, pfile)
                        if os.path.exists(p_path):
                            microwatts = int(open(p_path).read().strip())
                            return round(microwatts / 1_000_000.0, 1), f"GPU ({driver})"
        except Exception:
            pass

        return 0.0, "Kein direkter GPU-Sensor"

    def read_cpu_watts(self) -> tuple:
        # Versuch: CPU-Energie ueber RAPL-Zaehler (kurzes 100ms Messfenster)
        rapl_path = "/sys/class/powercap/intel-rapl/intel-rapl:0/energy_uj"
        try:
            if os.path.exists(rapl_path) and os.access(rapl_path, os.R_OK):
                e1 = int(open(rapl_path).read().strip())
                t1 = time.perf_counter()
                time.sleep(0.1)
                e2 = int(open(rapl_path).read().strip())
                dt = time.perf_counter() - t1
                watts = ((e2 - e1) / 1_000_000.0) / max(dt, 0.01)
                if 0.5 <= watts <= 400.0:
                    return round(watts, 1), "CPU (RAPL)"
        except Exception:
            pass

        # Fallback: Schaetzung ueber echte CPU-Last (Load Average)
        load1, _, _ = os.getloadavg()
        est_watts = round(18.0 + (load1 * 12.0), 1)
        return est_watts, "CPU (Load-Modell)"

    def get_system_power_snapshot(self) -> dict:
        gpu_w, gpu_name = self.read_gpu_watts()
        cpu_w, cpu_name = self.read_cpu_watts()
        total_w = round(gpu_w + cpu_w, 1)
        return {
            "gpu_watts": gpu_w,
            "gpu_source": gpu_name,
            "cpu_watts": cpu_w,
            "cpu_source": cpu_name,
            "total_watts": total_w
        }
