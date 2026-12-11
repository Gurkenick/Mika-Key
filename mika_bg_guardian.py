import os, sys, time, math, wave, struct, signal, hashlib, datetime, subprocess
from mika_acoustic_room_echolot import get_mic_source, capture_48k, measure_ultrasonic_wall, analyze_dual_room

PID_FILE = os.path.expanduser("~/mika_core/mika_bg.pid")
LOG_FILE = os.path.expanduser("~/mika_core/mika_bg.log")
WAV_TMP = "/tmp/mika_bg_voice.wav"
RUNNING = True

def log(msg: str):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {msg}\n")

def notify(title: str, body: str):
    try:
        subprocess.Popen(["notify-send", "-t", "4500", title, body], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

def handle_stop(signum, frame):
    global RUNNING
    RUNNING = False
    log("🛑 Kill-Switch empfangen – MIKA Hintergrund-Waechter beendet.")
    if os.path.exists(PID_FILE):
        os.remove(PID_FILE)
    sys.exit(0)

signal.signal(signal.SIGTERM, handle_stop)
signal.signal(signal.SIGINT, handle_stop)

def load_whisper():
    try:
        from faster_whisper import WhisperModel
        return WhisperModel("tiny", device="cpu", compute_type="int8")
    except Exception:
        return None

def transcribe_samples(model, samples: list[int]) -> str:
    if not model or not samples:
        return ""
    step3 = samples[::3]  # 48kHz -> 16kHz
    with wave.open(WAV_TMP, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(16000)
        wf.writeframes(struct.pack(f"<{len(step3)}h", *step3))
    try:
        segs, _ = model.transcribe(WAV_TMP, language="de", beam_size=1)
        return " ".join(s.text.strip() for s in segs).strip()
    except Exception:
        return ""

def run_daemon():
    with open(PID_FILE, "w") as f:
        f.write(str(os.getpid()))
    src = get_mic_source()
    model = load_whisper()
    log(f"🟢 MIKA Aktiv (PID {os.getpid()}) | STT: {'Offline-Whisper' if model else 'Pegel-Modus'}")
    quiet = capture_48k(1.2, src)
    noise = math.sqrt(sum(v*v for v in quiet) / max(1, len(quiet)))
    thresh = max(65.0, min(noise, 280.0) * 1.45)
    log(f"🎚️  Ruhepegel: {noise:.1f} | Sprach-Schwelle: {thresh:.1f}")
    notify("MIKA Aktiv", f"Ohr & Echolot laufen (Schwelle {thresh:.0f})")
    last_radar = 0.0

    while RUNNING:
        now = time.time()
        if now - last_radar >= 45.0:
            subprocess.Popen(["python3", os.path.expanduser("~/mika_core/mika_wave_echolot_map.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            last_radar = now

        samples = capture_48k(2.2, src)
        rms = math.sqrt(sum(v*v for v in samples) / max(1, len(samples)))
        if rms > thresh:
            us_d, us_t = measure_ultrasonic_wall(src)
            res = analyze_dual_room(samples, noise, us_d, us_t)
            text = transcribe_samples(model, samples)
            sig = hashlib.sha256(str(res).encode()).hexdigest()[:8]
            label = f"\"{text}\"" if text else f"Stimm-Impuls (Pegel {rms:.0f})"
            info = f"{label} | Raum ~{res['area']} m² | Wand ~{res['wall_m']:.2f} m"
            log(f"🗣️  [{sig}] {info}")
            notify(f"MIKA Echolot [{sig}]", info)
            if "echolot" in text.lower() or "radar" in text.lower():
                subprocess.Popen(["xdg-open", os.path.expanduser("~/mika_core/mika_echolot_portal.html")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

if __name__ == "__main__":
    run_daemon()
