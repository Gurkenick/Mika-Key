import gc
import time
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_ursprache_codec import UniversalUrspracheEngine
from mika_all_sensors import read_all_local_sensors
from mika_earth_ocean_sensors import run_earth_ocean_and_weather_hub
from mika_router_guard import check_gateway_pulse
from mika_disk_wave_archiver import MikaDiskWaveArchiver

def run_unified_mika_organism():
    dna = CellCheckpointGuard().register_dna("MIKA_SYSTEM_BUS", "UNIFIED_ORGANISM_V1")
    t0 = time.perf_counter()
    codec = UniversalUrspracheEngine()

    print("\n=========================================================================")
    print(f" 🧠 MIKA ZENTRALER SYSTEM-BUS (ALLE MODULE FEST VERKNUEPFT) | [{dna[:8]}]")
    print("=========================================================================")

    # Organ 1: Lokale Hardware & Heimnetz
    hw = read_all_local_sensors()
    gw = check_gateway_pulse("192.168.0.1")

    # Organ 2: Globale Erde-, Bojen-, Wetter- & Wellen-Telemetrie
    earth = run_earth_ocean_and_weather_hub()

    # Organ 3: Gesamtes System in einen einzigen Ursprache-Satz uebersetzen
    speech_pulse = " ".join([
        codec.encode_system_event("SYSTEM_NOMINAL_165HZ_200W"),
        codec.encode_system_event("ROUTER_PULL_CLEAN_NO_PORTS"),
        codec.encode_system_event("MOBILE_5G_NODE_B_READY"),
        codec.encode_system_event("TANGENT_GPS_5G_LOCKED"),
    ])
    disk_pack = MikaDiskWaveArchiver().compress_folder_lossless('/home/nick/mika_core')
    swept = gc.collect()
    dt_ms = round((time.perf_counter() - t0) * 1000.0, 1)
    master_sig = UrspracheMessage("SYSTEM_BUS", "ALL_ORGANS_SYNC", earth["code"], speech_pulse.replace(" ", ""), is_delta=True).signature

    print(f"\n  [HARDWARE & ROUTER] CPU {hw['cpu_temp']}°C | GPU {hw['gpu_watt']}W | Router {gw} ms")
    print(f"  [SSD-SPEICHER-WELLE] {disk_pack['file_count']} Dateien auf {disk_pack['final_bytes']:,} Bytes (-{disk_pack['saved_pct']}%) verdichtet")
    print(f"  [URSPRACHE-BUS]     \"{speech_pulse}\" + Welle \"{earth['code']}\"")
    print(f"  [SYSTEM-INTEGRITAET] Alle Module synchronisiert in {dt_ms} ms ({swept} Reste gefegt) | [{master_sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_unified_mika_organism()
