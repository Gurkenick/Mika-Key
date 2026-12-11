import os, sys, time, math, struct, signal, datetime, subprocess
import numpy as np
from mika_acoustic_room_echolot import get_mic_source
from mika_voice_learner import learn_and_predict, get_active_context, write_diary_entry

PID_FILE = os.path.expanduser("~/mika_core/mika_bg.pid")
LOG_FILE = os.path.expanduser("~/mika_core/mika_bg.log")
RUNNING = True

def log(msg: str):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    open(LOG_FILE, "a", encoding="utf-8").write(f"[{ts}] {msg}\n")

def notify(title: str, body: str):
    try:
        subprocess.Popen(["notify-send", "-t", "4000", title, body], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

def handle_stop(s, f):
    global RUNNING
    RUNNING = False
    log("🛑 Kill-Switch – MIKA beendet sich rueckstandsfrei.")
    if os.path.exists(PID_FILE): os.remove(PID_FILE)
    sys.exit(0)

signal.signal(signal.SIGTERM, handle_stop)
signal.signal(signal.SIGINT, handle_stop)

def capture_48k(sec: float, src: str) -> list[int]:
    cmd = ["parec", "--format=s16le", "--rate=48000", "--channels=1"] + ([f"--device={src}"] if src else [])
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    _ = p.stdout.read(int(48000 * 2 * 0.25))
    raw = p.stdout.read(int(48000 * 2 * sec))
    p.terminate()
    if not raw: return []
    vals = struct.unpack(f"<{len(raw)//2}h", raw[:(len(raw)//2)*2])
    m = sum(vals) / max(1, len(vals))
    return [max(-32767, min(32767, int((v - m) * 20.0))) for v in vals]

if __name__ == "__main__":
    open(PID_FILE, "w").write(str(os.getpid()))
    src = get_mic_source()
    from faster_whisper import WhisperModel
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    q = capture_48k(1.2, src)
    noise = math.sqrt(sum(v*v for v in q) / max(1, len(q)))
    thresh = max(120.0, min(noise, 550.0) * 1.32)
    log(f"📓 MIKA Tagebuch-Beobachter aktiv (PID {os.getpid()}) | Schwelle: {thresh:.1f}")
    while RUNNING:
        s = capture_48k(2.5, src)
        if math.sqrt(sum(v*v for v in s) / max(1, len(s))) > thresh:
            arr = np.array(s[::3], dtype=np.float32) / 32768.0
            segs, _ = model.transcribe(arr, language="de", beam_size=1, vad_filter=True)
            txt = " ".join(x.text.strip() for x in segs).strip()
            if txt:
                ctx = get_active_context()
                res = learn_and_predict(txt, s)
                write_diary_entry(txt, res, ctx)
                mark = "✅" if res["hit"] else "📓"
                info = f"[{res['intent']}] -> Naechstes ({res['conf']}%): {res['pred']} | Quote: {res['acc']}%"
                log(f"{mark} Mitschrift: \"{txt}\" | {info}")
                notify(f"MIKA schreibt mit ({res['conf']}%)", f"Naechstes: {res['pred']}")
