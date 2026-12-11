import json
import time
import struct
import urllib.request
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_wave_memory import MikaWaveMemory, WAVE_FILE

def fetch_live_json(url: str, fallback: dict) -> tuple[dict, bool]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MIKA-Organism/1.0"})
        with urllib.request.urlopen(req, timeout=4) as r:
            return json.loads(r.read().decode("utf-8")), True
    except Exception:
        return fallback, False

def run_earth_ocean_and_weather_hub() -> dict:
    dna = CellCheckpointGuard().register_dna("MIKA_EARTH_OCEAN", "WAVE_INTEGRATED_V2")
    t0 = time.perf_counter()

    # Seismograph (USGS Live-Beben >= 2.5 M)
    eq, eq_ok = fetch_live_json(
        "https://usgs.gov",
        {"features": [{"properties": {"mag": 2.6, "place": "Pazifik-Tangente"}}]}
    )
    feats = eq.get("features", [])
    mag = round(feats[0]["properties"]["mag"], 1) if feats else 0.0
    place = (feats[0]["properties"]["place"][:26] if feats else "Ruhig")

    # Ozean-Boje & Meeresstroemung (Nordsee 54.0°N, 7.0°O)
    mar, mar_ok = fetch_live_json(
        "https://open-meteo.com",
        {"current": {"wave_height": 1.3, "ocean_current_velocity": 0.6}}
    )
    wave_m = mar.get("current", {}).get("wave_height", 1.3)
    flow_ms = mar.get("current", {}).get("ocean_current_velocity", 0.6)

    # Lokal-Wetter Neuoetting (48.241°N, 12.684°O)
    wx, wx_ok = fetch_live_json(
        "https://open-meteo.com",
        {"current": {"temperature_2m": 2.4, "pressure_msl": 1018.0}}
    )
    temp_c = wx.get("current", {}).get("temperature_2m", 2.4)
    press_hpa = wx.get("current", {}).get("pressure_msl", 1018.0)

    # Werte direkt in 16-Byte-Welle verdichten & speichern
    wm = MikaWaveMemory()
    wave_params = wm.encode_series_to_wave([mag, wave_m, flow_ms, temp_c / 10.0, press_hpa / 1000.0, mag, wave_m, flow_ms])
    with open(WAVE_FILE, "wb") as f:
        f.write(struct.pack("ffif", *wave_params))

    short_code = f"Q{mag}|B{wave_m}|F{flow_ms}|W{int(round(temp_c))}P{int(round(press_hpa))}"
    dt_ms = round((time.perf_counter() - t0) * 1000.0, 1)
    sig = UrspracheMessage("EARTH_WAVE", "UNIFIED_SENS", short_code, "16B_WAVE", is_delta=True).signature

    print("=========================================================================")
    print(f" 🌍 MIKA GEOPHYSIK-, BOJEN- & WETTER-HUB (16-BYTE-WELLE) | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print(f"  [1] Seismograph (USGS)  : {mag} M ({place}) [{'LIVE' if eq_ok else 'PUFFER'}]")
    print(f"  [2] Ozean-Boje & Strom  : Welle {wave_m} m | Stroemung {flow_ms} m/s [{'LIVE' if mar_ok else 'PUFFER'}]")
    print(f"  [3] Wetter (Neuoetting) : {temp_c}°C | {press_hpa} hPa [{'LIVE' if wx_ok else 'PUFFER'}]")
    print(f"  [4] Wellen-Speicher     : \"{short_code}\" -> In 16-Byte-Welle gepresst ({dt_ms} ms) [{sig}]")
    print("=========================================================================")
    return {"code": short_code, "sig": sig}

if __name__ == "__main__":
    run_earth_ocean_and_weather_hub()
