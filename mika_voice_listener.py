import os, sys, math, time, wave, struct, hashlib, subprocess

AUDIO_TMP = "/tmp/mika_voice_chunk.wav"
GAIN = 8.0

def get_mic_source() -> str:
    try:
        out = subprocess.check_output(["pactl", "list", "short", "sources"], stderr=subprocess.DEVNULL).decode()
        for line in out.splitlines():
            cols = line.split("\t")
            if len(cols) >= 2 and ".monitor" not in cols[1]:
                subprocess.call(["pactl", "set-source-volume", cols[1], "115%"], stderr=subprocess.DEVNULL)
                return cols[1]
        return subprocess.check_output(["pactl", "get-default-source"], stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return ""

def soft_beep(freq: int = 440, ms: int = 75, vol: float = 0.025):
    try:
        rate = 16000
        samples = int(rate * (ms / 1000.0))
        fade = max(1, int(samples * 0.3))
        buf = bytearray()
        for i in range(samples):
            env = min(1.0, i / fade, (samples - i) / fade)
            val = int(32767 * vol * env * math.sin(2 * math.pi * freq * i / rate))
            buf.extend(struct.pack("<h", val))
        p = subprocess.Popen(["paplay", "--raw", "--rate=16000", "--format=s16le", "--channels=1"], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        p.communicate(input=bytes(buf), timeout=1.0)
        time.sleep(0.15)
    except Exception:
        pass

def record_slice(sec: float = 1.4, src: str = "") -> tuple[float, int, bytes]:
    cmd = ["parec", "--format=s16le", "--rate=16000", "--channels=1"]
    if src:
        cmd.append(f"--device={src}")
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    raw = p.stdout.read(int(16000 * 2 * sec))
    p.terminate()
    if not raw: return 0.0, 0, b""
    cnt = len(raw) // 2
    vals = struct.unpack(f"<{cnt}h", raw[:cnt*2])
    mean = sum(vals) / max(1, cnt)
    boosted = [max(-32767, min(32767, int((v - mean) * GAIN))) for v in vals]
    rms = math.sqrt(sum(v*v for v in boosted) / max(1, cnt))
    peak = max(abs(v) for v in boosted) if boosted else 0
    return rms, peak, struct.pack(f"<{cnt}h", *boosted)

def try_transcribe(raw: bytes) -> str:
    with wave.open(AUDIO_TMP, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(16000); wf.writeframes(raw)
    for tool in ["whisper", "whisper-cli"]:
        if subprocess.call(["which", tool], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
            try:
                return subprocess.check_output([tool, AUDIO_TMP, "--language", "de", "--output_format", "txt"], stderr=subprocess.DEVNULL).decode().strip()
            except Exception: pass
    return ""

def listen_loop():
    src = get_mic_source()
    print("=" * 78)
    print(f" 🎧 MIKA ULTRA-SENSIBEL-GEHOER (8x GAIN) | Mikrofon: {src or 'Standard'}")
    print("=" * 78)
    print("  Kalibriere feines Raum-Grundrauschen (1.5s)...")
    noise_rms, _, _ = record_slice(1.5, src)
    thresh = max(45.0, noise_rms * 1.38)
    print(f"  Ruhepegel: {noise_rms:.1f} | Ultra-Tangente: {thresh:.1f} | Boxen-Ton: 2.5%")
    print("  MIKA hoert jedes Fluestern! (Beenden mit Strg+C)\n" + "-" * 78)
    soft_beep(440, 80, 0.025)

    while True:
        rms, peak, raw = record_slice(1.4, src)
        bar = "█" * min(32, int((rms / max(thresh * 2.0, 150)) * 32))
        if rms > thresh:
            sig = hashlib.sha256(raw[:512]).hexdigest()[:8]
            text = try_transcribe(raw)
            soft_beep(560, 60, 0.025)
            if text:
                print(f"\n  🗣️  DU [{sig}]: \"{text}\" (Pegel {rms:.0f})")
                if "echolot" in text.lower() or "radar" in text.lower():
                    subprocess.Popen(["python3", os.path.expanduser("~/mika_core/mika_wave_echolot_map.py")])
            else:
                print(f"\n  🎙️  FLÜSTER-IMPULS [{sig}] | Pegel: {rms:>6.1f} | Peak: {peak:>5} | {bar}")
        else:
            sys.stdout.write(f"\r  👂 Lausche (8x)... Pegel: {rms:>5.1f} / {thresh:.1f} [{bar:<32}]")
            sys.stdout.flush()

if __name__ == "__main__":
    try: listen_loop()
    except KeyboardInterrupt: print("\n  🛑 MIKA Ohr sauber beendet.")
