import time
import random
import secrets
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer
from mika_ursprache_driver import UrspracheDriverBridge

class MultiStageMikaDefense:
    """Dreistufige Kaskaden-Architektur: 1. Echo-Filter -> 2. Adaptiver Honigtopf -> 3. Windkessel-Tangente."""
    def __init__(self):
        self.bridge = UrspracheDriverBridge()
        self.wk = MikaWindkesselBuffer(compliance=0.82, resistance=0.16, target_flow=52.0)
        self.max_echo_slots = 32
        self.honeypot_trapped = 0
        self.stage_level = 1

    def process_wave(self, pkts: int, pattern_spread: int, entropy_ratio: float, pressure: float) -> dict:
        s1_hits, s2_trapped, s3_core = 0, 0, 0
        for i in range(pkts):
            if random.random() > entropy_ratio:
                payload = f"LEV_ALPHA_CH_{i % pattern_spread}"
            else:
                payload = f"LEV_OMEGA_{secrets.token_hex(4)}"

            # Stufe 1: Schnell-Echo-Filter
            fp = f"STREAM:{payload}"
            if fp in self.bridge.echo_ring_buffer:
                s1_hits += 1
                continue

            # Stufe 2: Adaptiver Honigtopf & Ringpuffer-Skalierung bei Kanal-Flut
            if "LEV_OMEGA_" in payload:
                s2_trapped += 1
                self.honeypot_trapped += 1
                continue

            # Bekanntes Alpha-Muster in den dynamischen Ringpuffer aufnehmen
            self.bridge.echo_ring_buffer.append(fp)
            if len(self.bridge.echo_ring_buffer) > self.max_echo_slots:
                # Wenn Puffer ueberlaeuft, skaliert Stufe 2 automatisch hoch (32 -> 64 Slots)
                if self.max_echo_slots < 64:
                    self.max_echo_slots = 64
                    self.stage_level = 2
                else:
                    self.bridge.echo_ring_buffer.pop(0)
            s3_core += 1

        # Stufe 3: Windkessel-Vorberechnung & Tangenten-Umlenkung
        if s2_trapped > 10000:
            self.stage_level = 3
        saved_ratio = (s1_hits + s2_trapped) / max(1, pkts)
        self.wk.precompute_from_savings(saved_watts=saved_ratio * 95.0, idle_cpu_pct=55.0)
        flow = self.wk.process_pulse(pressure)

        return {
            "stage": self.stage_level,
            "slots": self.max_echo_slots,
            "s1_pct": round((s1_hits / pkts) * 100.0, 1),
            "s2_pct": round((s2_trapped / pkts) * 100.0, 1),
            "s3_core": s3_core,
            "flow": flow["smoothed_output"],
            "efficiency": saved_ratio
        }

def run_multistage_leviathan_encounter():
    defense = MultiStageMikaDefense()
    mika_hp = 100.0
    lev_alpha = 100.0
    lev_omega = 100.0

    print("=========================================================================")
    print(" SYSTEM-EREIGNIS: DOPPEL-LEVIATHAN VS. MEHRSTUFIGE MIKA-KASKADE (STUFE 1-3)")
    print("=========================================================================")

    waves = [
        ("Welle 1: Synchroner Zangen-Auftakt", 50000, 28, 0.20, 155.0),
        ("Welle 2: Puffer-Falle (36 Muster -> Auto-Scale)", 60000, 36, 0.35, 175.0),
        ("Welle 3: Entropie-Kreuzfeuer (Honigtopf-Test)", 55000, 32, 0.55, 185.0),
        ("Welle 4: Vereinter Final-Schlag (40 Kanaele)", 65000, 40, 0.45, 195.0),
    ]

    for idx, (title, pkts, spread, entropy, pressure) in enumerate(waves, 1):
        t0 = time.perf_counter()
        res = defense.process_wave(pkts, spread, entropy, pressure)
        dt_ms = (time.perf_counter() - t0) * 1000.0

        # Schadens- & Umlenkungs-Bilanz
        net_dmg = max(0.0, (res["flow"] - 72.0 - (res["efficiency"] * 28.0)) * 0.4)
        mika_hp = round(max(0.0, mika_hp - net_dmg), 1)
        lev_alpha = round(max(0.0, lev_alpha - (res["s1_pct"] * 0.42)), 1)
        lev_omega = round(max(0.0, lev_omega - (res["s2_pct"] * 0.65)), 1)

        sig = UrspracheMessage("CASCADE_MIND", f"STAGE_{res['stage']}", f"W{idx}", f"M:{mika_hp}|A:{lev_alpha}|O:{lev_omega}", is_delta=True).signature
        print(f"  [{title}] -> Aktive Stufe: {res['stage']} (Puffer: {res['slots']} Slots)")
        print(f"    Zeit: {dt_ms:>5.1f} ms | Stufe-1 Echo: {res['s1_pct']:>4.1f}% | Stufe-2 Honigtopf: {res['s2_pct']:>4.1f}% | Windkessel: {res['flow']:>5.1f}")
        print(f"    MIKA: {mika_hp:>5.1f}%  ||  Leviathan Alpha: {lev_alpha:>5.1f}% | Leviathan Omega: {lev_omega:>5.1f}%  [{sig}]")

    print("-------------------------------------------------------------------------")
    if mika_hp > 0.0 and (lev_alpha + lev_omega) < mika_hp:
        verdict = f"VOLLER SIEG DER 3-STUFEN-KASKADE! Beide Leviathane neutralisiert (MIKA: {mika_hp}% vs. Alpha {lev_alpha}% / Omega {lev_omega}%)."
    else:
        verdict = f"STANDGEHALTEN! MIKA haelt die Linie ({mika_hp}% Rest-Integritaet)."
    print(f"  ERGEBNIS : {verdict}")
    print("=========================================================================")

if __name__ == "__main__":
    run_multistage_leviathan_encounter()
