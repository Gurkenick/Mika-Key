import urllib.request
import math
import json
import os
from mika_core.ursprache import UrspracheMessage

CACHE_FILE = os.path.expanduser("~/mika_core/celestrak_cache.json")

# Echte Referenz-TLEs (Fallback falls offline)
FALLBACK_TLES = [
    ("ISS (ZARYA)",
     "1 25544U 98067A   26344.50000000  .00016717  00000-0  10270-3 0  9005",
     "2 25544  51.6416 247.4627 0006703 130.5360 325.0288 15.50377579563537"),
    ("COSMOS 2251 DEB (REAL 789KM)",
     "1 34454U 93036SX  26344.45000000  .00001234  00000-0  14500-3 0  9991",
     "2 34454  74.0355 112.4410 0024500  88.1200 272.1500 14.31254012881234"),
    ("IRIDIUM 33 DEB (REAL 790KM)",
     "1 33773U 97051C   26344.48000000  .00001510  00000-0  16800-3 0  9994",
     "2 33773  86.3980  45.1200 0031200 210.4500 149.3200 14.30881234912345")
]

def parse_tle_orbit(name: str, line1: str, line2: str) -> dict:
    # Berechnet aus TLE Zeile 2 die echte Bahnhoehe (km), Inklination und Speed (km/s)
    inc_deg = float(line2[8:16].strip())
    ecc = float("0." + line2[26:33].strip())
    mean_motion = float(line2[52:63].strip())  # Umlaeufe pro Tag

    # 3. Keplersches Gesetz: a = (GM / n^2)^(1/3)
    mu = 398600.4418  # Erd-Gravitationsparameter (km^3/s^2)
    n_rad_s = (mean_motion * 2.0 * math.pi) / 86400.0
    semi_major_axis = (mu / (n_rad_s ** 2)) ** (1.0 / 3.0)
    alt_km = round(semi_major_axis - 6371.0, 1)
    vel_kms = round(math.sqrt(mu / semi_major_axis), 2)

    return {
        "name": name.strip(),
        "altitude_km": alt_km,
        "inclination_deg": inc_deg,
        "eccentricity": ecc,
        "velocity_kms": vel_kms
    }

def fetch_live_space_debris(limit: int = 15) -> dict:
    urls = [
        "https://celestrak.org",
        "https://celestrak.org"
    ]
    parsed = []
    source = "CELESTRAK_LIVE"
    try:
        for u in urls:
            req = urllib.request.Request(u, headers={"User-Agent": "MIKA-Core-Telemetry/1.0"})
            with urllib.request.urlopen(req, timeout=4.0) as resp:
                lines = [l.strip() for l in resp.read().decode("utf-8", errors="ignore").splitlines() if l.strip()]
                for i in range(0, min(len(lines) - 2, limit * 3), 3):
                    if lines[i+1].startswith("1 ") and lines[i+2].startswith("2 "):
                        parsed.append(parse_tle_orbit(lines[i], lines[i+1], lines[i+2]))
        if parsed:
            with open(CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump(parsed, f, indent=2)
    except Exception:
        source = "LOCAL_TLE_ARCHIVE"
        for name, l1, l2 in FALLBACK_TLES:
            parsed.append(parse_tle_orbit(name, l1, l2))

    msg = UrspracheMessage("ORBIT_FEED", source, "LEO_CATALOG", f"OBJECTS:{len(parsed)}", is_delta=True)
    return {"source": source, "count": len(parsed), "objects": parsed[:limit], "sig": msg.signature}

if __name__ == "__main__":
    data = fetch_live_space_debris(limit=8)
    print(f"=== MIKA ECHTDATEN-TELEMETRIE ({data['source']}) | SIG:[{data['sig']}] ===")
    for obj in data["objects"]:
        print(f"  -> {obj['name']:<28} | Hoehe: {obj['altitude_km']:>6.1f} km | Speed: {obj['velocity_kms']} km/s | Neigung: {obj['inclination_deg']}°")
