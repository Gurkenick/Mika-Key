import json
import time
import urllib.request
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

LAT = 48.2410
LON = 12.6840

WEATHER_CODES = {
    0: "Klarer Himmel", 1: "Ueberwiegend klar", 2: "Teilweise bewoelkt", 3: "Bedeckt",
    45: "Nebel", 48: "Reifnebel", 51: "Leichter Nieselregen", 61: "Leichter Regen",
    63: "Maessiger Regen", 71: "Leichter Schneefall", 73: "Schneefall", 80: "Regenschauer",
    95: "Gewitter"
}

def fetch_neuoetting_weather() -> dict:
    url = (
        f"https://open-meteo.com{LAT}&longitude={LON}"
        "&current=temperature_2m,relative_humidity_2m,pressure_msl,wind_speed_10m,weather_code"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
        "&timezone=Europe%2FBerlin&forecast_days=2"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "MIKA-Weather-Sensor/1.0"})
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))

def run_weather_sensor_audit():
    dna = CellCheckpointGuard().register_dna("MIKA_WEATHER_SENS", "OPEN_METEO_LIVE_V1")
    t0 = time.perf_counter()

    try:
        data = fetch_neuoetting_weather()
        cur = data["current"]
        daily = data["daily"]
        temp_c = cur["temperature_2m"]
        hum_pct = cur["relative_humidity_2m"]
        press_hpa = cur["pressure_msl"]
        wind_kmh = cur["wind_speed_10m"]
        cond_text = WEATHER_CODES.get(cur["weather_code"], f"Code {cur['weather_code']}")

        today_max = daily["temperature_2m_max"][0]
        today_min = daily["temperature_2m_min"][0]
        rain_prob = daily["precipitation_probability_max"][0]
        tomorrow_max = daily["temperature_2m_max"][1]
        tomorrow_min = daily["temperature_2m_min"][1]

        dt_ms = round((time.perf_counter() - t0) * 1000.0, 1)
        speech_wx = f"W_T{int(round(temp_c))}|H{int(hum_pct)}|P{int(round(press_hpa))}|V{int(round(wind_kmh))}"
        sig = UrspracheMessage("WEATHER_SENS", "LIVE_METEO", "NEUOETTING", speech_wx, is_delta=True).signature

        print("=========================================================================")
        print(f" 🌦️  MIKA ECHTDATEN-WETTERSENSOR (NEUÖTTING, 48.24° N) | DNA:[{dna[:8]}]")
        print("=========================================================================")
        print(f"  Aktuelle Lage      : {cond_text} bei {temp_c}°C (Luftfeuchte: {hum_pct}%)")
        print(f"  Luftdruck & Wind   : {press_hpa} hPa | Wind: {wind_kmh} km/h")
        print(f"  Vorhersage Heute   : Min {today_min}°C / Max {today_max}°C | Regen-Risiko: {rain_prob}%")
        print(f"  Vorhersage Morgen  : Min {tomorrow_min}°C / Max {tomorrow_max}°C")
        print("-------------------------------------------------------------------------")
        print(f"  Ursprache-Wetter   : \"{speech_wx}\" ({dt_ms} ms) [{sig}]")
        print("=========================================================================")
    except Exception as exc:
        print(f"  [HINWEIS] Konnte Live-Wetterdaten gerade nicht abrufen: {exc}")

if __name__ == "__main__":
    run_weather_sensor_audit()
