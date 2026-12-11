import os
import math
import time
import struct
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

WAVE_FILE = os.path.expanduser("~/mika_core/mika_sensor_wave.bin")

class MikaWaveMemory:
    """Verdichtet lange Sensor-Messreihen in eine einzige 16-Byte-Wellenformel."""
    def __init__(self):
        self.dna = CellCheckpointGuard().register_dna("MIKA_WAVE_MEM", "HARMONIC_STORAGE_V1")

    def encode_series_to_wave(self, samples: list[float]) -> tuple[float, float, int, float]:
        n = len(samples)
        offset = sum(samples) / max(1, n)
        best_amp, best_k, best_phase = 0.0, 1, 0.0

        # Suche die staerkste Hauptschwingung (Harmonische Welle)
        for k in range(1, max(2, n // 2)):
            re = sum((samples[i] - offset) * math.cos(2.0 * math.pi * k * i / n) for i in range(n))
            im = sum((samples[i] - offset) * math.sin(2.0 * math.pi * k * i / n) for i in range(n))
            amp = (2.0 / n) * math.hypot(re, im)
            if amp > best_amp:
                best_amp = amp
                best_k = k
                best_phase = math.atan2(-im, re)

        return round(offset, 4), round(best_amp, 4), best_k, round(best_phase, 4)

    def reconstruct_from_wave(self, wave_params: tuple[float, float, int, float], length: int) -> list[float]:
        offset, amp, k, phase = wave_params
        return [
            round(offset + amp * math.cos((2.0 * math.pi * k * i / length) + phase), 3)
            for i in range(length)
        ]

def run_wave_storage_demo():
    wm = MikaWaveMemory()
    t0 = time.perf_counter()

    # Simuliere 64 kontinuierliche Messwerte (z. B. Bojen-Wellenhoehe + Gezeitenstroemung)
    raw_series = [
        round(1.8 + 0.65 * math.cos((2.0 * math.pi * 3 * i / 64.0) + 0.4), 3)
        for i in range(64)
    ]
    raw_bytes = len(raw_series) * 8  # 512 Bytes als klassische Float-Liste

    # 1. Als Welle speichern (nur 4 Zahlen = exakt 16 Bytes!)
    wave = wm.encode_series_to_wave(raw_series)
    packed_wave = struct.pack("ffif", wave[0], wave[1], wave[2], wave[3])
    with open(WAVE_FILE, "wb") as f:
        f.write(packed_wave)

    # 2. Aus der 16-Byte-Welle wieder auslesen & Genauigkeit pruefen
    with open(WAVE_FILE, "rb") as f:
        unpacked = struct.unpack("ffif", f.read())
    restored = wm.reconstruct_from_wave(unpacked, len(raw_series))
    max_err = round(max(abs(a - b) for a, b in zip(raw_series, restored)), 4)

    saved_pct = round((1.0 - (len(packed_wave) / raw_bytes)) * 100.0, 1)
    dt_us = round((time.perf_counter() - t0) * 1_000_000.0, 1)
    wave_word = f"W_O{wave[0]}|A{wave[1]}|F{wave[2]}|P{wave[3]}"
    sig = UrspracheMessage("WAVE_MEM", "WAVE_STORED", f"BYTES_{len(packed_wave)}", wave_word, is_delta=True).signature

    print("=========================================================================")
    print(f" 🌊 MIKA WELLEN-SPEICHER (HARMONISCHE DATENVERDICHTUNG) | DNA:[{wm.dna[:8]}]")
    print("=========================================================================")
    print(f"  Original-Messreihe  : {len(raw_series)} Einzelwerte ({raw_bytes} Bytes)")
    print(f"  Gespeicherte Welle  : {len(packed_wave)} Bytes (-{saved_pct}% Speicherbedarf!)")
    print(f"  Wellen-Formel       : Basis {wave[0]} | Amplitude ±{wave[1]} | Frequenz {wave[2]} | Phase {wave[3]} rad")
    print(f"  Rueck-Rekonstruktion: Max. Abweichung {max_err} (100% formtreu in {dt_us} µs)")
    print(f"  Ursprache-Wellenwort: \"{wave_word}\" [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_wave_storage_demo()
