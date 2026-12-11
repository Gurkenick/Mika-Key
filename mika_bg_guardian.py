import os, sys, time, math, struct, signal, hashlib, datetime, subprocess
import numpy as np
from mika_acoustic_room_echolot import get_mic_source
from mika_voice_learner import learn_and_predict, get_active_context, write_diary_entry
from mika_seamless_compiler import seamless_compile_all
from mika_chess_trainer import train_blocked
from mika_solar_triad_shadows import compute_triad_shadows
from mika_twin_sync import broadcast_harmony, listen_harmony_once, get_harmony_hash

PID_FILE = os.path.expanduser("~/mika_core/mika_bg.pid")
LOG_FILE = os.path.expanduser("~/mika_core/mika_bg.log")
RUNNING = True
SLEEPING = False

def log(msg: str):
    open(LOG_FILE, "a", encoding="utf-8").write(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {msg}\n")

def notify(title: str, body: str):
    if not SLEEPING:
        subprocess.Popen(["notify-send", "-t", "4000", title, body], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def play_lullaby_chime():
    try:
        rate, buf = 16000, bytearray()
        for freq, dur in [(392.0, 0.35), (329.6, 0.40), (261.6, 0.55)]:
            n = int(rate * dur); fade = max(1, int(n * 0.35))
            for i in range(n):
                env = min(1.0, i / fade, (n - i) / fade)
                buf.extend(struct.pack("<h", int(32767 * 0.045 * env * math.sin(2 * math.pi * freq * i / rate))))
        p = subprocess.Popen(["paplay", "--raw", "--rate=16000", "--format=s16le", "--channels=1"], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        p.communicate(input=bytes(buf), timeout=2.5)
    except Exception:
        pass

def handle_stop(s, f):
    global RUNNING; RUNNING = False
    if os.path.exists(PID_FILE): os.remove(PID_FILE)
    sys.exit(0)

signal.signal(signal.SIGTERM, handle_stop); signal.signal(signal.SIGINT, handle_stop)

def set_sleep(state: bool):
    global SLEEPING; SLEEPING = state
    if state:
        log("🌙 Zu-Bett-geh-Routine: Sanfter Klang, Monitor aus, beide PCs im Fluester-Takt...")
        play_lullaby_chime(); os.nice(15)
        subprocess.call(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "1"], stderr=subprocess.DEVNULL)
        subprocess.Popen(["bash", "-c", "sleep 1.2 && xset dpms force off"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        subprocess.call(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "0"], stderr=subprocess.DEVNULL)
        subprocess.call(["xset", "dpms", "force", "on"], stderr=subprocess.DEVNULL)
        log("☀️ Guten Morgen! MIKA auf beiden Knoten im Tag-Takt.")
        notify("Guten Morgen Nick", "MIKA ist auf beiden PCs in Harmonie wach.")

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
    thresh = max(120.0, min(math.sqrt(sum(v*v for v in q)/max(1, len(q))), 550.0) * 1.32)
    log(f"🔗 MIKA Einheits-Seele & Zwillings-Harmonie aktiv (PID {os.getpid()}) | Kern: [{get_harmony_hash()}]")
    last_cycle = 0.0

    while RUNNING:
        if listen_harmony_once(0.15):
            log(f"✨ Harmonie-Abgleich vom Zwillings-PC empfangen -> Kern: [{get_harmony_hash()}]")
        interval = 300.0 if SLEEPING else 60.0
        if time.time() - last_cycle >= interval:
            compute_triad_shadows(quiet=True); seamless_compile_all(quiet=True)
            train_blocked(8 if SLEEPING else 15)
            broadcast_harmony()
            last_cycle = time.time()

        s = capture_48k(2.2, src)
        if math.sqrt(sum(v*v for v in s)/max(1, len(s))) > thresh:
            segs, _ = model.transcribe(np.array(s[::3], dtype=np.float32)/32768.0, language="de", beam_size=1, vad_filter=True)
            txt = " ".join(x.text.strip() for x in segs).strip()
            low = txt.lower()
            if not SLEEPING and any(k in low for k in ["gute nacht", "bett", "schlaf", "monitor aus", "ruhe"]):
                broadcast_harmony(); set_sleep(True)
            elif SLEEPING and any(k in low for k in ["guten morgen", "aufwachen", "wach auf", "tagmodus"]):
                set_sleep(False); broadcast_harmony()
            elif txt and not SLEEPING:
                if any(k in low for k in ["neustart", "reboot", "optimier"]):
                    subprocess.Popen(["python3", os.path.expanduser("~/mika_core/mika_rolling_reboot.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                else:
                    res = learn_and_predict(txt, s)
                    write_diary_entry(txt, res, get_active_context())
                    broadcast_harmony()
                    log(f"📓 Mitschrift: \"{txt}\" -> Naechstes ({res['conf']}%): {res['pred']}")
        if SLEEPING:
            time.sleep(1.5)
