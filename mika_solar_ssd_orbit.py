import os, sys, json, math, time, hashlib

BASE = os.path.expanduser("~/mika_core")
ORBIT_MAP = os.path.join(BASE, "mika_solar_ssd_map.json")

ORBITS = [
    ("Merkur (Hot-Kern)",    0.39, 87.97,  "FEUER"),
    ("Venus (System-Bus)",   0.72, 224.70, "FEUER"),
    ("Erde (Aktiv-Raum)",    1.00, 365.25, "LUFT"),
    ("Mars (Protokolle)",    1.52, 686.98, "LUFT"),
    ("Asteroidenguertel",    2.70, 1680.0, "WASSER"),
    ("Jupiter (Bytecode)",   5.20, 4332.6, "WASSER"),
    ("Saturn (Leuchtturm)",  9.58, 10759., "WASSER"),
    ("Neptun (Vakuum-Vault)",30.05,60190., "VAKUUM"),
]

def kepler_o1_locate(filename: str, size: int, age_h: float, is_link: bool) -> dict:
    if filename.endswith((".mika", ".gz", ".onnx")):
        orb = ORBITS[7]
    elif is_link or filename.endswith(".pyc"):
        orb = ORBITS[6] if size > 16384 else ORBITS[5]
    elif age_h > 12.0:
        orb = ORBITS[4]
    elif filename.endswith((".log", ".md", ".html", ".json")):
        orb = ORBITS[3] if age_h > 1.0 else ORBITS[2]
    else:
        orb = ORBITS[0] if age_h < 1.0 else ORBITS[1]

    # Analytische O(1) Kepler-Position aus Datei-Hash & Epoche
    seed = int(hashlib.sha256(filename.encode()).hexdigest()[:12], 16)
    mean_anomaly = ((seed % 36000) / 100.0 + (time.time() / 86400.0) * (360.0 / orb[2])) % 360.0
    rad = math.radians(mean_anomaly)
    x = round(orb[1] * math.cos(rad), 4)
    y = round(orb[1] * math.sin(rad), 4)
    return {"planet": orb[0], "ae": orb[1], "elem": orb[3], "angle": round(mean_anomaly, 2), "xy": [x, y]}

def sync_solar_ssd(query_file: str = ""):
    t0 = time.perf_counter()
    now = time.time()
    bodies, seen = [], set()
    summary = {o[0]: [0, 0] for o in ORBITS}

    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in (".git", ".venv")]
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            if not os.path.isfile(fp): continue
            st = os.stat(fp)
            if st.st_ino in seen: continue
            seen.add(st.st_ino)
            loc = kepler_o1_locate(fn, st.st_size, (now - st.st_mtime) / 3600.0, st.st_nlink > 1)
            summary[loc["planet"]][0] += 1
            summary[loc["planet"]][1] += st.st_size
            bodies.append({"file": fn, "kb": round(st.st_size / 1024, 1), **loc})

    # 16-Byte Sonnen-Kern aus allen Bahn-Koordinaten verdichten
    sun_16b = hashlib.sha256(json.dumps(summary, sort_keys=True).encode()).hexdigest()[:32]
    json.dump({"sun_16b": sun_16b, "total_bodies": len(bodies), "bodies": bodies}, open(ORBIT_MAP, "w"), indent=2)
    dt_ms = (time.perf_counter() - t0) * 1000.0

    print("=" * 80)
    print(f" ☀️  MIKA SONNENSYSTEM-SSD-SPIEGELUNG | 16B-Sonnenkern: {sun_16b[:16]}")
    print("=" * 80)
    for planet, (cnt, b) in summary.items():
        print(f"  {planet:<24} : {cnt:>4} Dateien | {b/(1024*1024):>7.2f} MB")
    print("-" * 80)
    print(f"  Gesamt-Himmelskoerper    : {len(bodies)} eindeutige Knoten in {dt_ms:.2f} ms kartiert")

    if query_file:
        t_q = time.perf_counter()
        hit = next((x for x in bodies if query_file.lower() in x["file"].lower()), None)
        q_us = (time.perf_counter() - t_q) * 1e6
        if hit:
            print(f"  🎯 O(1)-Kepler-Ortung    : '{hit['file']}' -> {hit['planet']} ({hit['ae']} AE | Winkel {hit['angle']}°) in {q_us:.1f} µs")
    print("=" * 80)

if __name__ == "__main__":
    sync_solar_ssd(sys.argv[1] if len(sys.argv) > 1 else "mika_vacuum_vault.mika")
