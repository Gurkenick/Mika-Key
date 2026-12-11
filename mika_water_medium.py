import os, json, math, time, hashlib

BASE = os.path.expanduser("~/mika_core")
ORBIT_MAP = os.path.join(BASE, "mika_solar_ssd_map.json")
WATER_STATE = os.path.join(BASE, "mika_water_reference.json")

# Physikalische Referenzkonstanten von reinem Wasser (4°C Referenzpunkt)
RHO_4C = 999.972       # kg/m^3 (maximale Dichte bei 3.98 °C)
CP_WATER = 4.184       # kJ/(kg*K) (spezifische Waermekapazitaet)
VISC_20C = 1.002e-3    # Pa*s (dynamische Viskositaet)
SOUND_H2O = 1481.0     # m/s (Schallgeschwindigkeit im Wasser = 4.3x schneller als Luft!)

def compute_water_reference():
    t0 = time.perf_counter()
    bodies = []
    if os.path.exists(ORBIT_MAP):
        try:
            bodies = json.load(open(ORBIT_MAP, "r", encoding="utf-8")).get("bodies", [])
        except Exception:
            pass

    water_bodies = [b for b in bodies if b.get("elem") == "WASSER"]
    fire_bodies = [b for b in bodies if b.get("elem") == "FEUER"]
    tot_kb = sum(b.get("kb", 0.0) for b in water_bodies)

    # Virtuelle Wassertemperatur um den 4°C-Anomaliepunkt (4.0°C = optimale Packdichte)
    fill_ratio = min(1.0, len(water_bodies) / max(1, len(bodies)))
    virt_temp_c = round(3.98 + (1.0 - fill_ratio) * 4.2, 2)
    density = round(RHO_4C - 0.008 * ((virt_temp_c - 3.98) ** 2), 3)

    # Laminare Stroemung (Reynolds-Zahl aus Feuer-Last vs. Wasser-Puffer)
    flow_v = (len(fire_bodies) / max(1, len(water_bodies))) * 0.12
    reynolds = round((density * flow_v * 0.015) / VISC_20C, 1)
    flow_regime = "Laminar (wirbelfrei & verlustarm)" if reynolds < 2300 else "Turbulent (Hohe Durchmischung)"

    # Unterwasser-Echolot-Laufzeit (4.32x schneller als in Luft)
    sonar_gain = round(SOUND_H2O / 343.0, 2)
    seal = hashlib.sha256(f"{density}:{reynolds}:{len(water_bodies)}".encode()).hexdigest()[:10]

    state = {
        "water_nodes": len(water_bodies), "water_kb": round(tot_kb, 1),
        "virtual_temp_c": virt_temp_c, "density_kg_m3": density,
        "reynolds": reynolds, "flow": flow_regime,
        "sonar_speed_factor": sonar_gain, "seal": seal
    }
    json.dump(state, open(WATER_STATE, "w", encoding="utf-8"), indent=2)
    dt_ms = (time.perf_counter() - t0) * 1000.0

    print("=" * 80)
    print(f" 💧 MIKA PHYSIKALISCHE WASSER-REFERENZ (4°C-ANOMALIE & HYDRODYNAMIK) | [{seal}]")
    print("=" * 80)
    print(f"  Wasser-Knoten (Orbit)    : {len(water_bodies)} Knoten ({tot_kb/1024:.2f} MB) auf Asteroidenguertel/Jupiter/Saturn")
    print(f"  4°C-Dichte-Referenz      : {density} kg/m³ bei {virt_temp_c} °C System-Aequivalent")
    print(f"  Waermekapazitaets-Puffer : {CP_WATER} kJ/(kg·K) (Glaettet I/O-Lastspitzen)")
    print(f"  Stroemungs-Verhalten     : Re = {reynolds} -> {flow_regime}")
    print(f"  Sonar-Leitfaehigkeit     : {SOUND_H2O:.0f} m/s ({sonar_gain}x schnelleres Echolot als in Luft)")
    print("-" * 80)
    print(f"  Referenz-Abgleich        : {dt_ms:.2f} ms | Gespeichert in {WATER_STATE}")
    print("=" * 80)

if __name__ == "__main__":
    compute_water_reference()
