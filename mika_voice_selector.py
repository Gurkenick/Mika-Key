import os, sys, math, time, wave, struct, subprocess

VENV_PY = os.path.expanduser("~/mika_core/.venv/bin/python")
PIPER_BIN = os.path.expanduser("~/mika_core/.venv/bin/piper")
VOICE_DIR = os.path.expanduser("~/mika_core/voice")
os.makedirs(VOICE_DIR, exist_ok=True)

CANDIDATES = [
    ("de_DE-eva_k-x_low", "Stimme eins: Eva. Klar und aufgeweckt."),
    ("de_DE-ramona-low", "Stimme zwei: Ramona. Ruhig und sanft.")
]

def speak_model(model_name: str, text: str, vol: float = 0.20):
    model_path = os.path.join(VOICE_DIR, f"{model_name}.onnx")
    wav_tmp = "/tmp/mika_audition.wav"
    p = subprocess.Popen([PIPER_BIN, "--model", model_path, "--output_file", wav_tmp], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    p.communicate(input=text.encode("utf-8"), timeout=10.0)
    with wave.open(wav_tmp, "rb") as wf:
        rate = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    cnt = len(raw) // 2
    vals = [max(-32767, min(32767, int(v * vol))) for v in struct.unpack(f"<{cnt}h", raw[:cnt*2])]
    play = subprocess.Popen(["paplay", "--raw", f"--rate={rate}", "--format=s16le", "--channels=1"], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    play.communicate(input=struct.pack(f"<{cnt}h", *vals), timeout=10.0)

def listen_choice() -> str:
    from mika_acoustic_room_echolot import get_mic_source, capture_48k
    from faster_whisper import WhisperModel
    src = get_mic_source()
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    print("  👂 MIKA lauscht auf deine Wahl (z.B. 'eins', 'zwei', 'Eva' oder 'Ramona')...")
    for _ in range(6):
        samples = capture_48k(2.6, src)
        rms = math.sqrt(sum(v*v for v in samples) / max(1, len(samples)))
        if rms > 350.0:
            step3 = samples[::3]
            with wave.open("/tmp/mika_choice.wav", "wb") as wf:
                wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(16000)
                wf.writeframes(struct.pack(f"<{len(step3)}h", *step3))
            segs, _ = model.transcribe("/tmp/mika_choice.wav", language="de", beam_size=1)
            txt = " ".join(s.text.strip() for s in segs).strip()
            if txt:
                print(f"  🗣️  Verstanden: \"{txt}\"")
                return txt.lower()
    return ""

def run_self_selection():
    print("=" * 74)
    print(" 🎙️  MIKA AUTONOMES STIMM-CASTING & SELBST-KONFIGURATION")
    print("=" * 74)
    print("  1. MIKA laedt ihre Stimm-Kandidaten selbststaendig herunter...")
    names = [c[0] for c in CANDIDATES]
    subprocess.call([VENV_PY, "-m", "piper.download_voices", "--download-dir", VOICE_DIR] + names)

    print("  2. MIKA stellt dir beide Stimmen leise vor...")
    for model_name, desc in CANDIDATES:
        print(f"     ▶ {desc}")
        speak_model(model_name, f"Hallo Nick, ich bin Mika. {desc}")
        time.sleep(0.6)

    speak_model(CANDIDATES[0][0], "Welche Stimme soll ich behalten? Sag eins oder zwei.")
    choice = listen_choice()

    chosen = CANDIDATES[1][0] if ("zwei" in choice or "ramona" in choice or "2" in choice) else CANDIDATES[0][0]
    with open(os.path.join(VOICE_DIR, "selected_voice.txt"), "w") as f:
        f.write(chosen)

    print(f"  ✅ MIKA hat ihre Stimme festgelegt: {chosen}")
    speak_model(chosen, "Alles klar Nick, ich behalte diese Stimme und laufe jetzt wieder im Hintergrund mit.")

if __name__ == "__main__":
    run_self_selection()
