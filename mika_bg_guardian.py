import os, sys, re, time, math, struct, signal, datetime, subprocess
import numpy as np
from mika_acoustic_room_echolot import get_mic_source
from mika_voice_learner import learn_and_predict, get_active_context, write_diary_entry
from mika_seamless_compiler import seamless_compile_all
from mika_chess_trainer import train_blocked
from mika_solar_triad_shadows import compute_triad_shadows, load_offsets, STATE_FILE
from mika_triad_hotboot_bench import hotboot_single_shadow
import json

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
    log("🛑 Kill-Switch – MIKA Gesamtkreislauf beendet sich rueckstandsfrei.")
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

def handle_shadow_voice(txt: str) -> str:
    low = txt.lower()
    if "schatten" not in low:
        return ""
    slot = 1 if ("eins" in low or "1" in low or "alpha" in low) else (2 if ("zwei" in low or "2" in low or "tangente" in low) else (3 if ("drei" in low or "3" in low or "omega" in low) else 0))
    if slot == 0:
        return ""
    if any(k in low for k in ["boot", "neustart", "neu starten", "reset", "runter"]):
        r = hotboot_single_shadow(slot)
        return f"Schatten {slot} Hotboot in {r['total_ms']:.3f} ms abgeschlossen (Tripel: {r['triad_hex']})"
    m = re.search(r"(plus|minus|\+|\-)\s*(\d+)", low)
    if m:
        sign = -1.0 if m.group(1) in ("minus", "-") else 1.0
        offs = load_offsets()
        offs[str(slot)] = round(offs.get(str(slot), 0.0) + sign * float(m.group(2)), 1)
        json.dump({"offsets": offs}, open(STATE_FILE, "w"))
        st = compute_triad_shadows(quiet=True)
        return f"Schatten {slot} angepasst -> Tripel-Kern: {st['triad_hex'].upper()}"
    return ""

if __name__ == "__main__":
    open(PID_FILE, "w").write(str(os.getpid()))
    src = get_mic_source()
    from faster_whisper import WhisperModel
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    q = capture_48k(1.2, src)
    noise = math.sqrt(sum(v*v for v in q) / max(1, len(q)))
    thresh = max(120.0, min(noise, 550.0) * 1.32)
    log(f"🌗 MIKA Voll-Kreislauf aktiv (PID {os.getpid()}) | 3-Schatten + Ohr + Echolot + Schach + Compiler")
    last_cycle = 0.0

    while RUNNING:
        now = time.time()
        if now - last_cycle >= 60.0:
            tri = compute_triad_shadows(quiet=True)
            comp = seamless_compile_all(quiet=True)
            train_blocked(15)
            subprocess.Popen(["python3", os.path.expanduser("~/mika_core/mika_wave_echolot_map.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            last_cycle = now
            log(f"🔄 Takt: Tripel {tri['triad_hex'].upper()} (Sonne {tri['solar_elev']:+.1f}°) | {comp['total']} Module | +15 Schach-Partien")

        s = capture_48k(2.4, src)
        if math.sqrt(sum(v*v for v in s) / max(1, len(s))) > thresh:
            arr = np.array(s[::3], dtype=np.float32) / 32768.0
            segs, _ = model.transcribe(arr, language="de", beam_size=1, vad_filter=True)
            txt = " ".join(x.text.strip() for x in segs).strip()
            if txt:
                sh_msg = handle_shadow_voice(txt)
                if sh_msg:
                    log(f"⚡ Schatten-Steuerung: {sh_msg}")
                    notify("MIKA Schatten-Tripel", sh_msg)
                ctx = get_active_context()
                res = learn_and_predict(txt, s)
                write_diary_entry(txt, res, ctx)
                log(f"📓 Mitschrift: \"{txt}\" | [{res['intent']}] -> Naechstes ({res['conf']}%): {res['pred']}")
                notify(f"MIKA ({res['conf']}%)", f"Naechstes: {res['pred']}")
