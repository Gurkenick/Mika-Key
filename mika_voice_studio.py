import os, sys, json, math, time, wave, struct, select, subprocess

VENV_PY = os.path.expanduser("~/mika_core/.venv/bin/python")
PIPER_BIN = os.path.expanduser("~/mika_core/.venv/bin/piper")
VOICE_DIR = os.path.expanduser("~/mika_core/voice")
CFG_PATH = os.path.join(VOICE_DIR, "mika_voice_profile.json")
os.makedirs(VOICE_DIR, exist_ok=True)

PRESETS = [
    {"name": "1: Sanft & Warm",      "model": "de_DE-eva_k-x_low",   "pitch": 0.96, "speed": 1.05, "warmth": 0.35, "vol": 0.20},
    {"name": "2: Hell & Jung",       "model": "de_DE-eva_k-x_low",   "pitch": 1.12, "speed": 0.96, "warmth": 0.15, "vol": 0.20},
    {"name": "3: Kristallklar",      "model": "de_DE-ramona-low",    "pitch": 1.03, "speed": 1.00, "warmth": 0.10, "vol": 0.20},
    {"name": "4: Samt & Tief",       "model": "de_DE-ramona-low",    "pitch": 0.90, "speed": 1.06, "warmth": 0.42, "vol": 0.22},
    {"name": "5: Nacht-Fluesterton", "model": "de_DE-ramona-low",    "pitch": 0.94, "speed": 1.14, "warmth": 0.50, "vol": 0.13},
    {"name": "6: Studio High-Res",   "model": "de_DE-thorsten-high", "pitch": 1.08, "speed": 0.98, "warmth": 0.22, "vol": 0.19},
]

def speak_custom(cfg: dict, text: str):
    m_path = os.path.join(VOICE_DIR, f"{cfg['model']}.onnx")
    wav_tmp = "/tmp/mika_studio.wav"
    cmd = [PIPER_BIN, "--model", m_path, "--length_scale", str(round(cfg["speed"], 2)), "--noise_scale", "0.60", "--output_file", wav_tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    p.communicate(input=text.encode("utf-8"), timeout=12.0)
    with wave.open(wav_tmp, "rb") as wf:
        rate = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    cnt = len(raw) // 2
    vals = struct.unpack(f"<{cnt}h", raw[:cnt*2])
    out, prev = [], 0.0
    w = max(0.0, min(0.75, cfg["warmth"]))
    for v in vals:
        prev = (1.0 - w) * v + w * prev
        out.append(max(-32767, min(32767, int(prev * cfg["vol"]))))
    play_rate = int(rate * cfg["pitch"])
    play = subprocess.Popen(["paplay", "--raw", f"--rate={play_rate}", "--format=s16le", "--channels=1"], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    play.communicate(input=struct.pack(f"<{cnt}h", *out), timeout=12.0)

def listen_whisper_or_key(whisper_model, mic_src: str) -> str:
    print("  [Sprich leise ODER tippe: 1-6 = Profil | h/t = Hoeher/Tiefer | w/k = Waermer/Klarer | + / - = Lauter/Leiser | ok = Speichern]")
    cmd = ["parec", "--format=s16le", "--rate=48000", "--channels=1"]
    if mic_src:
        cmd.append(f"--device={mic_src}")
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    _ = p.stdout.read(int(48000 * 2 * 0.25))
    buf = bytearray()
    for _ in range(28):  # ~2.8 Sekunden feines Lauschen
        if select.select([sys.stdin], [], [], 0.0)[0]:
            p.terminate()
            return sys.stdin.readline().strip().lower()
        chunk = p.stdout.read(int(48000 * 2 * 0.1))
        if chunk:
            buf.extend(chunk)
    p.terminate()
    cnt = len(buf) // 2
    if cnt < 1000:
        return ""
    vals = struct.unpack(f"<{cnt}h", buf[:cnt*2])
    mean = sum(vals) / cnt
    boosted = [max(-32767, min(32767, int((v - mean) * 18.0))) for v in vals]
    rms = math.sqrt(sum(v*v for v in boosted) / cnt)
    if rms > 140.0 and whisper_model:
        step3 = boosted[::3]
        with wave.open("/tmp/mika_wcmd.wav", "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(16000)
            wf.writeframes(struct.pack(f"<{len(step3)}h", *step3))
        segs, _ = whisper_model.transcribe("/tmp/mika_wcmd.wav", language="de", beam_size=1)
        txt = " ".join(s.text.strip() for s in segs).strip().lower()
        if txt:
            print(f"  🗣️  Leise verstanden: \"{txt}\" (Pegel {rms:.0f})")
            return txt
    return ""

def run_studio():
    print("=" * 78 + "\n 🎛️  MIKA STIMM-DESIGN-STUDIO (6 PROFILE + LIVE-KLANGFORMUNG)\n" + "=" * 78)
    models = sorted({p["model"] for p in PRESETS})
    subprocess.call([VENV_PY, "-m", "piper.download_voices", "--download-dir", VOICE_DIR] + models)

    from mika_acoustic_room_echolot import get_mic_source
    from faster_whisper import WhisperModel
    src = get_mic_source()
    w_model = WhisperModel("tiny", device="cpu", compute_type="int8")

    cur = dict(PRESETS[0])
    for pr in PRESETS:
        print(f"  ▶ Probe {pr['name']} (Pitch {pr['pitch']}x | Waerme {int(pr['warmth']*100)}%)")
        speak_custom(pr, f"Hallo Nick, ich bin Mika. Profil {pr['name']}.")
        time.sleep(0.35)

    while True:
        print(f"\n  Aktuell: {cur['name']} | Pitch: {cur['pitch']:.2f} | Tempo: {cur['speed']:.2f} | Waerme: {int(cur['warmth']*100)}% | Vol: {int(cur['vol']*100)}%")
        cmd = listen_whisper_or_key(w_model, src)
        if not cmd:
            continue
        if any(k in cmd for k in ["ok", "speichern", "fertig", "behalten", "ja"]):
            break
        for i, pr in enumerate(PRESETS, 1):
            if str(i) in cmd:
                cur = dict(pr)
        if "höher" in cmd or "hoeher" in cmd or cmd == "h": cur["pitch"] = min(1.30, cur["pitch"] + 0.04)
        if "tiefer" in cmd or cmd == "t": cur["pitch"] = max(0.80, cur["pitch"] - 0.04)
        if "wärmer" in cmd or "waermer" in cmd or cmd == "w": cur["warmth"] = min(0.70, cur["warmth"] + 0.10)
        if "klarer" in cmd or cmd == "k": cur["warmth"] = max(0.00, cur["warmth"] - 0.10)
        if "lauter" in cmd or cmd == "+": cur["vol"] = min(0.60, cur["vol"] + 0.05)
        if "leiser" in cmd or cmd == "-": cur["vol"] = max(0.05, cur["vol"] - 0.04)
        if "schneller" in cmd: cur["speed"] = max(0.75, cur["speed"] - 0.06)
        if "langsamer" in cmd: cur["speed"] = min(1.30, cur["speed"] + 0.06)
        speak_custom(cur, "So klinge ich mit dieser Einstellung, Nick. Gefaellt dir das oder soll ich noch etwas anpassen?")

    with open(CFG_PATH, "w", encoding="utf-8") as f:
        json.dump(cur, f, indent=2)
    print(f"\n  ✅ MIKAs persoenliches Stimmprofil gespeichert: {CFG_PATH}")
    speak_custom(cur, "Perfekt Nick. Genau diese Stimme behalte ich jetzt.")

if __name__ == "__main__":
    run_studio()
