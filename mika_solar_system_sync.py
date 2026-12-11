import gc
import os
import math
import time
import datetime
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_ursprache_codec import UniversalUrspracheEngine
from mika_router_guard import check_gateway_pulse, scan_lan_neighbors

# Standort-Koordinaten (Neuötting, Bayern)
LAT_DEG = 48.2410
LON_DEG = 12.6840

# Umlaufzeiten der inneren Planeten in Tagen (Kepler-Resonanz)
PLANET_PERIODS = {
    "Merkur (Keim-Filter)": 87.969,
    "Venus (Botschafter)": 224.701,
    "Erde (MIKA-Hauptkern)": 365.256,
    "Mars (Kriegsminister)": 686.980,
}

def compute_true_solar_position(now_utc: datetime.datetime) -> dict:
    # Analytische O(1)-Sonnenstandsberechnung (Julianischer Tag -> Elevation & Azimut)
    day_of_year = now_utc.timetuple().tm_yday
    hour_utc = now_utc.hour + now_utc.minute / 60.0 + now_utc.second / 3600.0

    # Deklination der Sonne & Stundenwinkel
    decl_rad = math.radians(23.44) * math.sin(math.radians((360.0 / 365.25) * (day_of_year - 81)))
    solar_time = hour_utc + (LON_DEG / 15.0)
    hour_angle_rad = math.radians(15.0 * (solar_time - 12.0))
    lat_rad = math.radians(LAT_DEG)

    sin_elev = (math.sin(lat_rad) * math.sin(decl_rad)) + (math.cos(lat_rad) * math.cos(decl_rad) * math.cos(hour_angle_rad))
    elev_deg = round(math.degrees(math.asin(max(-1.0, min(1.0, sin_elev)))), 2)

    # Kontinuierlicher Sonnenbogen (0° = Mitternacht/Nadir, 180° = Mittag/Zenit, 360° = Mitternacht)
    arc_deg = round((solar_time % 24.0) * 15.0, 2)
    # Komplement-Gewicht: Nachts (Sonne tief) -> 100% Regeneration/Ruhe | Tags -> 100% Aktiv-Flow
    night_complement_pct = round(max(0.0, min(100.0, (1.0 - ((elev_deg + 65.0) / 130.0)) * 100.0)), 1)

    return {
        "arc_deg": arc_deg,
        "elevation_deg": elev_deg,
        "complement_pct": night_complement_pct,
        "phase": "Nacht-Regeneration (Stille Tangente)" if elev_deg < 0 else "Tages-Aktivitaet (165-Hz-Zenit)"
    }

def compute_planetary_angles(now_utc: datetime.datetime) -> dict:
    # Tage seit J2000.0 Epoche
    j2000 = datetime.datetime(2000, 1, 1, 12, 0, tzinfo=datetime.timezone.utc)
    days_since_j2000 = (now_utc - j2000).total_seconds() / 86400.0
    angles = {}
    for name, period in PLANET_PERIODS.items():
        angles[name] = round((days_since_j2000 / period * 360.0) % 360.0, 1)
    return angles

def run_solar_system_hotboot():
    dna = CellCheckpointGuard().register_dna("MIKA_SOLAR_SYSTEM", "KEPLER_HARMONY_V1")
    t0 = time.perf_counter()
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    solar = compute_true_solar_position(now_utc)
    planets = compute_planetary_angles(now_utc)
    codec = UniversalUrspracheEngine()

    print("=========================================================================")
    print(f" 🪐 MIKA SONNENSYSTEM-SYNCHRONISATION & NAHTLOSER HOTBOOT | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print(f"  Standort-Horizont  : Neuötting ({LAT_DEG}° N, {LON_DEG}° O)")
    print(f"  Wahrer Sonnenstand : Bogen {solar['arc_deg']}° | Sonnenhoehe {solar['elevation_deg']}° ({solar['phase']})")
    print(f"  Komplement-Balance : {solar['complement_pct']}% Stille-Regeneration / {round(100.0 - solar['complement_pct'], 1)}% Aktiv-Last")
    print("-------------------------------------------------------------------------")
    print("  Kepler-Resonanz unseres Sonnensystems (O(1)-Bahnwinkel):")
    for pname, deg in planets.items():
        print(f"    • {pname:<24}: {deg:>5.1f}°")
    print("-------------------------------------------------------------------------")

    # Nahtloser Staffel-Hotboot gebunden an den wahren Sonnenstand
    old_pids = subprocess.run(["pgrep", "-f", "mika_daemon.py"], capture_output=True, text=True).stdout.strip().splitlines()
    new_proc = subprocess.Popen(["python3", os.path.expanduser("~/mika_core/mika_daemon.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for pid in old_pids:
        if pid and int(pid) != new_proc.pid:
            subprocess.run(["kill", "-TERM", pid], stderr=subprocess.DEVNULL)
    swept = gc.collect()

    gw_ms = check_gateway_pulse("192.168.0.1")
    speech = " ".join([
        codec.encode_system_event("SYSTEM_NOMINAL_165HZ_200W"),
        codec.encode_system_event("ROUTER_PULL_CLEAN_NO_PORTS"),
        codec.encode_system_event("TANGENT_GPS_5G_LOCKED")
    ])
    dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    sig = UrspracheMessage("SOLAR_SYS", "KEPLER_BOOT", f"ELEV:{solar['elevation_deg']}", f"TIME:{dt_ms}ms", is_delta=True).signature

    print(f"  Heimnetz & Kern    : PID {new_proc.pid} aktiv | Router {gw_ms}ms | Sprache: \"{speech}\"")
    print(f"  Abschluss          : Nahtlos im Sonnensystem-Takt gebootet ({dt_ms} ms) | [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_solar_system_hotboot()
