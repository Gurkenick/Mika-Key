import os, sys, math, time, wave, struct, subprocess

VENV_PY = os.path.expanduser("~/mika_core/.venv/bin/python")
PIPER_BIN = os.path.expanduser("~/mika_core/.venv/bin/piper")
VOICE_DIR = os.path.expanduser("~/mika_core/voice")
os.makedirs(VOICE_DIR, exist_ok=True)

CANDIDATES = [
    ("de_DE-eva_k-x_low", "1.04", "Stimme eins: Eva, weich und klar abgestimmt."),
    ("de_DE-ramona-low", "0.98", "Stimme zwei: Ramona, ruhig und warm abgestimmt.")
]

def speak_enhanced(model_name: str, speed: str, text: str, vol: float = 0.20):
    model_path = os.path.join(VOICE_DIR, f"{model_name}.onnx")
    wav_tmp = "/tmp/mika_audition.wav"
    cmd = [PIPER_BIN, "--model", model_path, "--length_scale", speed, "--noise_scale", "0.55", "--output_file", wav_tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    p.communicate(input=text.encode("utf-8"), timeout=12.0)
    with wave.open(wav_tmp, "rb") as wf:
        rate = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    cnt = len(raw) // 2
    vals = struct.unpack(f"<{cnt}h", raw[:cnt*2])
    smooth = []
    prev = 0.0
    for v in vals:
        prev = 0.72 * v + 0.28 * prev
        smooth.append(max(-32767, min(32767, int(prev * vol))))
    play = subprocess.Popen(["paplay", "--raw", f"--rate={rate}", "--format=s16le", "--channels=1"], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    play.communicate(input=struct.pack(f"<{cnt}h", *smooth), timeout=12.0)

def listen_choice() -> str:
    from mika_acoustic_room_echolot import get_mic_source, capture_48k
    from faster_whisper import WhisperModel
    src = get_mic_source()
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    print("  👂 MIKA hoert zu: Sag 'eins' (Eva) oder 'zwei' (Ramona)...")
    for _ in range(7):
        samples = capture_48k(2.4, src)
        rms = math.sqrt(sum(v*v for v in samples) / max(1, len(samples)))
        if rms > 340.0:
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

if __name__ == "__main__":
    print("=" * 74 + "\n 🎙️  MIKA STIMM-CASTING & AKTIVE KLANG-VEREDELUNG\n" + "=" * 74)
    subprocess.call([VENV_PY, "-m", "piper.download_voices", "--download-dir", VOICE_DIR] + [c[0] for c in CANDIDATES])
    for m_name, spd, desc in CANDIDATES:
        print(f"  ▶ {desc}")
        speak_enhanced(m_name, spd, f"Hallo Nick, ich bin Mika. {desc}")
        time.sleep(0.5)
    speak_enhanced(CANDIDATES[0][0], "1.04", "Welche Stimme gefaellt dir besser? Sag eins oder zwei.")
    choice = listen_choice()
    chosen = CANDIDATES[1] if any(k in choice for k in ["zwei", "ramona", "2"]) else CANDIDATES[0]
    with open(os.path.join(VOICE_DIR, "selected_voice.txt"), "w") as f:
        f.write(f"{chosen[0]}|{chosen[1]}")
    print(f"  ✅ Festgelegt: {chosen[0]} (Tempo {chosen[1]})")
    speak_enhanced(chosen[0], chosen[1], "Danke Nick. Ich habe diese Stimme gespeichert und gehe wieder in den Hintergrund.")
