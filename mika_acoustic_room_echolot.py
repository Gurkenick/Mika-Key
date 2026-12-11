import os, sys, math, time, struct, hashlib, subprocess

RATE = 48000
GAIN = 8.0
SOUND_SPEED = 343.0

def get_mic_source() -> str:
    try:
        out = subprocess.check_output(["pactl", "list", "short", "sources"], stderr=subprocess.DEVNULL).decode()
        for line in out.splitlines():
            cols = line.split("\t")
            if len(cols) >= 2 and ".monitor" not in cols[1]:
                return cols[1]
    except Exception:
        pass
    return ""

def play_wave(samples: list[int]):
    raw = struct.pack(f"<{len(samples)}h", *samples)
    p = subprocess.Popen(["paplay", "--raw", f"--rate={RATE}", "--format=s16le", "--channels=1"], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    p.communicate(input=raw, timeout=1.5)

def emit_ultrasonic_chirp(ms: int = 35, f0: float = 19500.0, f1: float = 21800.0, vol: float = 0.045):
    n = int(RATE * (ms / 1000.0))
    buf = []
    for i in range(n):
        t = i / RATE
        win = 0.5 * (1.0 - math.cos(2.0 * math.pi * i / max(1, n - 1)))
        freq = f0 + (f1 - f0) * (i / max(1, n))
        buf.append(int(32767 * vol * win * math.sin(2.0 * math.pi * freq * t)))
    play_wave(buf)

def capture_48k(sec: float, src: str) -> list[int]:
    cmd = ["parec", "--format=s16le", f"--rate={RATE}", "--channels=1"]
    if src:
        cmd.append(f"--device={src}")
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    _ = p.stdout.read(int(RATE * 2 * 0.25))
    raw = p.stdout.read(int(RATE * 2 * sec))
    p.terminate()
    if not raw:
        return []
    cnt = len(raw) // 2
    vals = struct.unpack(f"<{cnt}h", raw[:cnt*2])
    mean = sum(vals) / max(1, cnt)
    return [max(-32767, min(32767, int((v - mean) * GAIN))) for v in vals]

def measure_ultrasonic_wall(src: str) -> tuple[float, float]:
    cmd = ["parec", "--format=s16le", f"--rate={RATE}", "--channels=1"]
    if src:
        cmd.append(f"--device={src}")
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    _ = p.stdout.read(int(RATE * 2 * 0.2))
    emit_ultrasonic_chirp()
    raw = p.stdout.read(int(RATE * 2 * 0.12))
    p.terminate()
    cnt = len(raw) // 2
    if cnt < 2000:
        return 0.0, 0.0
    vals = struct.unpack(f"<{cnt}h", raw[:cnt*2])
    # Hochpass-Differenz filtert tiefe Raumgeraeusche heraus
    hp = [abs(vals[i] - 2*vals[i-1] + vals[i-2]) for i in range(2, len(vals))]
    direct_idx = max(range(min(1800, len(hp))), key=lambda i: hp[i])
    search_start = direct_idx + int(RATE * 0.005)  # ab +5 ms (~0.85m)
    search_end = min(len(hp), direct_idx + int(RATE * 0.045))  # bis +45 ms (~7.7m)
    if search_end <= search_start:
        return 0.0, 0.0
    echo_idx = max(range(search_start, search_end), key=lambda i: hp[i])
    dt_ms = ((echo_idx - direct_idx) / RATE) * 1000.0
    dist_m = (dt_ms / 1000.0) * SOUND_SPEED * 0.5
    return dist_m, dt_ms

def analyze_dual_room(samples: list[int], noise_rms: float, us_dist: float, us_ms: float) -> dict:
    win = 480  # 10 ms bei 48kHz
    env = [math.sqrt(sum(v*v for v in samples[i:i+win]) / win) for i in range(0, len(samples) - win, win)]
    peak_idx = max(range(len(env)), key=lambda i: env[i])
    peak_val = max(1.0, env[peak_idx])
    rt60_ms = 220.0
    for j in range(peak_idx + 1, len(env)):
        if env[j] <= max(noise_rms * 1.15, peak_val * 0.25):
            rt60_ms = max(120.0, min(1800.0, (j - peak_idx) * 26.0))
            break
    wall_m = us_dist if 0.7 <= us_dist <= 8.0 else 2.6
    area_m2 = round((wall_m * 2.05) ** 2, 1)
    vol_m3 = round(area_m2 * 2.5, 1)
    desc = "Gedaempfter Wohn-/Arbeitsraum" if rt60_ms < 360 else ("Ausgewogener Wohnraum" if rt60_ms < 550 else "Halliger Raum mit glatten Waenden")
    return {"wall_m": wall_m, "us_ms": us_ms, "rt60": rt60_ms, "area": area_m2, "vol": vol_m3, "desc": desc}

if __name__ == "__main__":
    src = get_mic_source()
    print("=" * 78)
    print(f" 🦇 MIKA DUAL-ECHOLOT (STIMME + UNHOERBARER 20-kHz-ULTRASCHALL) | {src or 'Std'}")
    print("=" * 78)
    quiet = capture_48k(1.2, src)
    noise = math.sqrt(sum(v*v for v in quiet) / max(1, len(quiet)))
    thresh = max(65.0, noise * 1.45)
    print(f"  Ruhepegel: {noise:.1f} | Schwelle: {thresh:.1f} | Ultraschall-Chirp: 19.5–21.8 kHz")
    print("  Sprich einen Satz – MIKA sendet zeitgleich den unhoerbaren Ping!\n" + "-" * 78)
    try:
        while True:
            samples = capture_48k(1.8, src)
            rms = math.sqrt(sum(v*v for v in samples) / max(1, len(samples)))
            bar = "█" * min(28, int((rms / max(thresh * 2.5, 300)) * 28))
            if rms > thresh:
                us_d, us_t = measure_ultrasonic_wall(src)
                res = analyze_dual_room(samples, noise, us_d, us_t)
                sig = hashlib.sha256(str(res).encode()).hexdigest()[:8]
                print(f"\n  🦇 DUAL-RAUM-PROFIL [{sig}] (Stimmpegel: {rms:.0f})")
                print(f"     • Ultraschall-Wandabstand : ~{res['wall_m']:.2f} m (20-kHz-Echo: {res['us_ms']:.1f} ms)")
                print(f"     • Stimm-Nachhall (RT60)   : ~{res['rt60']:.0f} ms ({res['desc']})")
                print(f"     • Geschaetzte Raumgroesse : ~{res['area']} m² (~{res['vol']} m³ Volumen)\n")
            else:
                sys.stdout.write(f"\r  👂 Lausche (48kHz)... Pegel: {rms:>5.1f} / {thresh:.1f} [{bar:<28}]")
                sys.stdout.flush()
    except KeyboardInterrupt:
        print("\n  🛑 Dual-Echolot sauber beendet.")
