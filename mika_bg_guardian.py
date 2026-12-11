import os, sys, time, math, signal, hashlib, datetime, subprocess
from mika_acoustic_room_echolot import get_mic_source, capture_48k, measure_ultrasonic_wall, analyze_dual_room

PID_FILE = os.path.expanduser("~/mika_core/mika_bg.pid")
LOG_FILE = os.path.expanduser("~/mika_core/mika_bg.log")
RUNNING = True

def log(msg: str):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)

def handle_stop(signum, frame):
    global RUNNING
    RUNNING = False
    log("🛑 Kill-Switch empfangen – MIKA Hintergrund-Waechter beendet sich rueckstandsfrei.")
    if os.path.exists(PID_FILE):
        os.remove(PID_FILE)
    sys.exit(0)

signal.signal(signal.SIGTERM, handle_stop)
signal.signal(signal.SIGINT, handle_stop)

def run_daemon():
    with open(PID_FILE, "w") as f:
        f.write(str(os.getpid()))
    src = get_mic_source()
    log(f"🟢 MIKA Hintergrund-Dienst gestartet (PID {os.getpid()}) | Mikrofon: {src or 'Standard'}")
    quiet = capture_48k(1.2, src)
    noise = math.sqrt(sum(v*v for v in quiet) / max(1, len(quiet)))
    thresh = max(65.0, min(noise, 280.0) * 1.45)
    log(f"🎚️  Ruhepegel kalibriert: {noise:.1f} | Sprach-Schwelle: {thresh:.1f}")
    last_radar = 0.0

    while RUNNING:
        now = time.time()
        if now - last_radar >= 45.0:
            subprocess.Popen(["python3", os.path.expanduser("~/mika_core/mika_wave_echolot_map.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            last_radar = now
            log("📡 Echolot-Wellenkarte im Hintergrund aktualisiert.")

        samples = capture_48k(1.8, src)
        rms = math.sqrt(sum(v*v for v in samples) / max(1, len(samples)))
        if rms > thresh:
            us_d, us_t = measure_ultrasonic_wall(src)
            res = analyze_dual_room(samples, noise, us_d, us_t)
            sig = hashlib.sha256(str(res).encode()).hexdigest()[:8]
            log(f"🗣️  Stimm-Impuls [{sig}] (Pegel {rms:.0f}) -> Raum ~{res['area']} m² | Wand ~{res['wall_m']:.2f} m | RT60 ~{res['rt60']:.0f} ms")

if __name__ == "__main__":
    run_daemon()
