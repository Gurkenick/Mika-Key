import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer

def read_gpu_metrics() -> dict:
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,temperature.gpu,power.draw,power.limit,clocks.gr", "--format=csv,noheader,nounits"],
            stderr=subprocess.DEVNULL, text=True
        ).strip()
        name, temp, pwr, limit, clk = [x.strip() for x in out.split(",")]
        return {"name": name, "temp_c": float(temp), "power_w": float(pwr), "limit_w": float(limit), "clock_mhz": int(clk), "live": True}
    except Exception:
        return {"name": "NVIDIA GeForce GTX 980 Ti (Simuliert)", "temp_c": 69.0, "power_w": 65.5, "limit_w": 250.0, "clock_mhz": 1000, "live": False}

def run_gpu_tangent_tuner():
    dna = CellCheckpointGuard().register_dna("GTX980TI_TUNER", "WINDKESSEL_TANGENT_V1")
    gpu = read_gpu_metrics()

    # Windkessel-Puffer auf ruhige Ziel-Tangente (z.B. 185 W Gaming / 65 W Desktop) kalibrieren
    target_w = 185.0 if gpu["power_w"] > 110.0 else 65.0
    wk = MikaWindkesselBuffer(compliance=0.72, resistance=0.20, target_flow=target_w)
    flow = wk.process_pulse(gpu["power_w"])

    # Tangenten-Empfehlung fuer Power-Limit & Luefterkurve
    if gpu["temp_c"] >= 78.0:
        rec_limit = 180
        advice = "THERMISCHE BREMSE: Power-Limit auf 180 W begrenzen (spart ~15°C ohne spuerbaren FPS-Verlust)."
    elif gpu["temp_c"] >= 68.0:
        rec_limit = 200
        advice = "TANGENTEN-OPTIMUM: Power-Limit auf 200 W setzen -> glatter Frametime-Flow & leiserer Luefter."
    else:
        rec_limit = 220
        advice = "FREIER RAUM: Kuehle Basis (<68°C) -> 220 W Sweet-Spot aktiv."

    sig = UrspracheMessage("GPU_TUNER", "TANGENT_CHECK", "GTX980TI", f"T:{gpu['temp_c']}C|W:{gpu['power_w']}W", is_delta=True).signature

    print("=========================================================================")
    print(f" MIKA SCHRITT 1: GPU WINDKESSEL- & TANGENTEN-REGLER | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print(f"  Erkannte Hardware  : {gpu['name']} ({'Live-Sensor' if gpu['live'] else 'Fallback'})")
    print(f"  Aktuelle Werte     : {gpu['temp_c']} °C | {gpu['power_w']} W (Limit: {gpu['limit_w']} W) | Takt: {gpu['clock_mhz']} MHz")
    print(f"  Windkessel-Phase   : {flow['phase']}")
    print(f"  Geglaetteter Flow  : {flow['smoothed_output']} W (Puffer-Reserve: {flow['stored_buffer']} W)")
    print("-------------------------------------------------------------------------")
    print(f"  MIKA-Empfehlung    : {advice}")
    print(f"  Optionaler Befehl  : sudo nvidia-smi -pl {rec_limit}")
    print(f"  Ursprache-Audit    : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_gpu_tangent_tuner()
