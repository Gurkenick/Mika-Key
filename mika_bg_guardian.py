import os, sys, re, json, time, math, struct, signal, hashlib, datetime, subprocess
import numpy as np
from mika_acoustic_room_echolot import get_mic_source
from mika_voice_learner import learn_and_predict, get_active_context, write_diary_entry
from mika_seamless_compiler import seamless_compile_all
from mika_chess_trainer import train_blocked
from mika_solar_triad_shadows import compute_triad_shadows
from mika_triad_hotboot_bench import hotboot_single_shadow
from mika_ssd_lighthouse import run_lighthouse
from mika_3d_sonar_layers import map_3d_volume, build_3d_portal

PID_FILE = os.path.expanduser("~/mika_core/mika_bg.pid")
LOG_FILE = os.path.expanduser("~/mika_core/mika_bg.log")
RUNNING = True

def log(msg: str):
    open(LOG_FILE, "a", encoding="utf-8").write(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")

def notify(title: str, body: str):
    subprocess.Popen(["notify-send", "-t", "4000", title, body], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def handle_stop(s, f):
    global RUNNING
    RUNNING = False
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

def handle_commands(txt: str) -> bool:
    low = txt.lower()
    if any(k in low for k in ["neustart", "reboot", "optimier", "verbesser"]):
        log("🔄 Sprachbefehl: Starte Selbst-Optimierung & Roll-Reboot...")
        subprocess.Popen(["python3", os.path.expanduser("~/mika_core/mika_rolling_reboot.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return True
    if "schatten" in low:
        slot = 1 if ("eins" in low or "1" in low) else (2 if ("zwei" in low or "2" in low) else (3 if ("drei" in low or "3" in low) else 0))
        if slot and any(k in low for k in ["boot", "reset", "runter"]):
            r = hotboot_single_shadow(slot)
            notify("MIKA Schatten-Hotboot", f"Schatten {slot} in {r['total_ms']:.2f} ms neu gebootet")
            return True
    return False

if __name__ == "__main__":
    open(PID_FILE, "w").write(str(os.getpid()))
    src = get_mic_source()
    from faster_whisper import WhisperModel
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    q = capture_48k(1.2, src)
    thresh = max(120.0, min(math.sqrt(sum(v*v for v in q)/max(1, len(q))), 550.0) * 1.32)
    log(f"🌐 MIKA 4-Ebenen-Kreislauf aktiv (PID {os.getpid()}) | Leuchtturm + 3D-Sonar + Tripel + Ohr")
    last_cycle = 0.0

    while RUNNING:
        if time.time() - last_cycle >= 60.0:
            compute_triad_shadows(quiet=True)
            seamless_compile_all(quiet=True)
            train_blocked(15)
            nodes = map_3d_volume()
            build_3d_portal(nodes, hashlib.sha256(str(len(nodes)).encode()).hexdigest()[:10])
            subprocess.Popen(["python3", os.path.expanduser("~/mika_core/mika_ssd_lighthouse.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.Popen(["python3", os.path.expanduser("~/mika_core/mika_wave_echolot_map.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            last_cycle = time.time()
            log(f"🔄 4-Ebenen-Takt: {len(nodes)} 3D-Knoten (Feuer/Luft/Wasser/Vakuum) | Leuchtturm & Tripel synchron")

        s = capture_48k(2.4, src)
        if math.sqrt(sum(v*v for v in s)/max(1, len(s))) > thresh:
            segs, _ = model.transcribe(np.array(s[::3], dtype=np.float32)/32768.0, language="de", beam_size=1, vad_filter=True)
            txt = " ".join(x.text.strip() for x in segs).strip()
            if txt and not handle_commands(txt):
                res = learn_and_predict(txt, s)
                write_diary_entry(txt, res, get_active_context())
                log(f"📓 Mitschrift: \"{txt}\" -> Naechstes ({res['conf']}%): {res['pred']}")
