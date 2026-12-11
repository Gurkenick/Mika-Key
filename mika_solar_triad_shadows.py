import os, sys, json, math, time, hashlib, datetime

STATE_FILE = os.path.expanduser("~/mika_core/mika_triad_state.json")
LAT, LON = 48.24, 12.68  # Neuoetting Referenz-Koordinaten

def calc_solar_angles() -> tuple[float, float]:
    now = datetime.datetime.now(datetime.timezone.utc)
    doy = now.timetuple().tm_yday
    hour_utc = now.hour + now.minute / 60.0 + now.second / 3600.0
    decl = math.radians(23.44 * math.sin(math.radians((360.0 / 365.0) * (doy - 81))))
    solar_time = hour_utc + (LON / 15.0)
    ha = math.radians(15.0 * (solar_time - 12.0))
    lat_r = math.radians(LAT)
    sin_el = math.sin(lat_r) * math.sin(decl) + math.cos(lat_r) * math.cos(decl) * math.cos(ha)
    elev = math.degrees(math.asin(max(-1.0, min(1.0, sin_el))))
    az = (math.degrees(ha) + 180.0) % 360.0
    return round(elev, 2), round(az, 2)

def load_offsets() -> dict:
    if os.path.exists(STATE_FILE):
        try:
            return json.load(open(STATE_FILE, "r", encoding="utf-8")).get("offsets", {"1": 0.0, "2": 0.0, "3": 0.0})
        except Exception:
            pass
    return {"1": 0.0, "2": 0.0, "3": 0.0}

def compute_triad_shadows(quiet: bool = False) -> dict:
    t0 = time.perf_counter()
    elev, az = calc_solar_angles()
    offsets = load_offsets()

    # Sanfte Tangenten-Projektion (funktioniert bei Tag & Nacht ohne Polstelle)
    norm_sun = (math.sin(math.radians(elev)) + 1.0) * 0.5  # 0.0 (Mitternacht) bis 1.0 (Zenit)
    az_rad = math.radians(az)

    # Schatten 1 (Alpha - Kern/CPU): Kurzer Schatten, eng an der Sonnenhoehe
    s1_raw = (35.0 + norm_sun * 55.0) + offsets.get("1", 0.0)
    # Schatten 2 (Tangente - RAM/IO): Phasenverschobene Ausgleichs-Tangente
    s2_raw = (50.0 + math.cos(az_rad) * 22.0 + norm_sun * 18.0) + offsets.get("2", 0.0)
    # Schatten 3 (Omega - Netz/Reserve): Langer Horizont-Schatten (komplementaer)
    s3_raw = (85.0 - norm_sun * 45.0 + math.sin(az_rad) * 15.0) + offsets.get("3", 0.0)

    v1 = round(max(5.0, min(100.0, s1_raw)), 1)
    v2 = round(max(5.0, min(100.0, s2_raw)), 1)
    v3 = round(max(5.0, min(100.0, s3_raw)), 1)

    triad_hex = bytes([int(v1 * 2.55), int(v2 * 2.55), int(v3 * 2.55)]).hex()
    sig = hashlib.sha256(f"{elev}:{az}:{v1}:{v2}:{v3}".encode()).hexdigest()[:10]
    dt_ms = round((time.perf_counter() - t0) * 1000.0, 3)

    state = {
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "solar_elev": elev, "solar_az": az,
        "shadows": {
            "1_alpha_core": v1,
            "2_tangent_io": v2,
            "3_omega_net": v3
        },
        "offsets": offsets,
        "triad_hex": triad_hex,
        "sig": sig
    }
    json.dump(state, open(STATE_FILE, "w", encoding="utf-8"), indent=2)

    if not quiet:
        print("=" * 78)
        print(f" 🌗 MIKA SONNENSTAND-DREI-SCHATTEN-TRIPEL | Siegel: [{sig}]")
        print("=" * 78)
        print(f"  Sonnenstand (Neuoetting) : Hoehe {elev:+.2f}° | Azimut {az:.2f}° | Takt: {dt_ms} ms")
        print(f"  3-Byte Tripel-Kern       : {triad_hex.upper()} (Alle 3 Schatten im Gleichtakt)")
        print("-" * 78)
        print(f"  [1] Schatten Alpha (CPU/Kern)    : {v1:>5.1f}%  (Offset: {offsets.get('1', 0.0):+.1f}%)")
        print(f"  [2] Schatten Tangente (RAM/I/O)  : {v2:>5.1f}%  (Offset: {offsets.get('2', 0.0):+.1f}%)")
        print(f"  [3] Schatten Omega (Netz/Reserve): {v3:>5.1f}%  (Offset: {offsets.get('3', 0.0):+.1f}%)")
        print("=" * 78)
    return state

if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "set":
        slot = sys.argv[2]
        if slot in ("1", "2", "3"):
            offs = load_offsets()
            offs[slot] = round(float(sys.argv[3]), 1)
            json.dump({"offsets": offs}, open(STATE_FILE, "w", encoding="utf-8"), indent=2)
    elif len(sys.argv) >= 2 and sys.argv[1] == "reset":
        json.dump({"offsets": {"1": 0.0, "2": 0.0, "3": 0.0}}, open(STATE_FILE, "w", encoding="utf-8"), indent=2)
    compute_triad_shadows("--quiet" in sys.argv)
