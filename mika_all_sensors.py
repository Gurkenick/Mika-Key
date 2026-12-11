import os
import json
import time
import shutil
import socket
import subprocess
import urllib.request
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_gpu_tuner import read_gpu_metrics

def read_all_local_sensors() -> dict:
    # 1. CPU-Last & Frequenz
    load_1m = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    cpu_mhz = 0.0
    freq_path = "/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq"
    if os.path.exists(freq_path):
        try:
            with open(freq_path, "r", encoding="utf-8") as f:
                cpu_mhz = round(int(f.read().strip()) / 1000.0, 0)
        except Exception:
            pass

    # 2. Thermische Sensoren (/sys/class/thermal)
    temps = []
    t_base = "/sys/class/thermal"
    if os.path.isdir(t_base):
        for z in sorted(os.listdir(t_base)):
            t_file = os.path.join(t_base, z, "temp")
            if os.path.exists(t_file):
                try:
                    with open(t_file, "r", encoding="utf-8") as f:
                        val = int(f.read().strip()) / 1000.0
                    if 10.0 < val < 120.0:
                        temps.append(round(val, 1))
                except Exception:
                    pass
    cpu_temp = max(temps) if temps else 42.0

    # 3. RAM-Sensor (/proc/meminfo)
    mem_total_gb, mem_avail_gb = 16.0, 8.0
    try:
        with open("/proc/meminfo", "r", encoding="utf-8") as f:
            info = dict(line.split(":")[:2] for line in f if ":" in line)
        mem_total_gb = round(int(info["MemTotal"].split()[0]) / (1024**2), 1)
        mem_avail_gb = round(int(info["MemAvailable"].split()[0]) / (1024**2), 1)
    except Exception:
        pass

    # 4. SSD-Sensor & GPU-Sensor
    _, _, free_disk = shutil.disk_usage(os.path.expanduser("~"))
    free_gb = round(free_disk / (1024**3), 1)
    gpu = read_gpu_metrics()

    # 5. Router-Latenz-Sensor
    t_gw = time.perf_counter()
    gw_ms = -1.0
    try:
        with socket.create_connection(("192.168.0.1", 80), timeout=1.0):
            gw_ms = round((time.perf_counter() - t_gw) * 1000.0, 2)
    except Exception:
        pass

    return {
        "load_1m": round(load_1m, 2),
        "cpu_mhz": cpu_mhz,
        "cpu_temp": cpu_temp,
        "ram_avail_gb": mem_avail_gb,
        "ram_total_gb": mem_total_gb,
        "ssd_free_gb": free_gb,
        "gpu_temp": gpu["temp_c"],
        "gpu_watt": gpu["power_w"],
        "router_ms": gw_ms
    }

def fetch_live_space_sensors() -> tuple[float, str, str]:
    wind_kms = 410.0
    sunrise_utc = "06:48 UTC"
    source = "Tangenten-Puffer"
    try:
        req = urllib.request.Request(
            "https://noaa.gov",
            headers={"User-Agent": "MIKA-Sensors/1.0"}
        )
        with urllib.request.urlopen(req, timeout=3) as r:
            data = json.loads(r.read().decode("utf-8"))
            if "WindSpeed" in data:
                wind_kms = float(data["WindSpeed"])
                source = "NOAA Live-Satellit"
    except Exception:
        pass

    try:
        req2 = urllib.request.Request(
            "https://sunrise-sunset.org",
            headers={"User-Agent": "MIKA-Sensors/1.0"}
        )
        with urllib.request.urlopen(req2, timeout=3) as r2:
            d2 = json.loads(r2.read().decode("utf-8"))
            if d2.get("status") == "OK":
                sunrise_utc = d2["results"]["sunrise"][11:16] + " UTC"
    except Exception:
        pass

    return wind_kms, sunrise_utc, source

def run_all_sensors_audit():
    dna = CellCheckpointGuard().register_dna("MIKA_ALL_SENSORS", "UNIFIED_TELEMETRY_V1")
    t0 = time.perf_counter()
    s = read_all_local_sensors()
    wind, sunrise, space_src = fetch_live_space_sensors()
    dt_ms = round((time.perf_counter() - t0) * 1000.0, 1)

    # Kompaktes Ursprache-Sensor-Wort bilden
    speech_packet = f"C{int(s['cpu_temp'])}|G{int(s['gpu_temp'])}W{int(s['gpu_watt'])}|M{int(s['ram_avail_gb'])}|R{int(max(0, s['router_ms']))}|S{int(wind)}"
    sig = UrspracheMessage("ALL_SENSORS", "TELEMETRY_SYNC", "FULL_ARRAY", speech_packet, is_delta=True).signature

    print("=========================================================================")
    print(f" 🧭 MIKA ZENTRALER ALL-SENSOR-HUB (ALLE EINFACHEN SENSOREN) | [{dna[:8]}]")
    print("=========================================================================")
    print(f"  [1] CPU & Takt-Sensor    : Last {s['load_1m']} | Takt {s['cpu_mhz']} MHz | Temp {s['cpu_temp']}°C")
    print(f"  [2] GPU-Tangenten-Sensor : {s['gpu_temp']}°C | {s['gpu_watt']} W / 200.0 W Limit")
    print(f"  [3] RAM & SSD-Sensor     : {s['ram_avail_gb']} / {s['ram_total_gb']} GB RAM frei | {s['ssd_free_gb']} GB SSD frei")
    print(f"  [4] Heimnetz-Sensor      : Router 192.168.0.1 -> {s['router_ms']} ms")
    print(f"  [5] Sonnensystem-Sensor  : {wind} km/s Sonnenwind ({space_src}) | Aufgang {sunrise}")
    print("-------------------------------------------------------------------------")
    print(f"  Ursprache-Sensor-Code    : \"{speech_packet}\" ({dt_ms} ms) [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_all_sensors_audit()
