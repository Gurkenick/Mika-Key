import time
import random
import secrets
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer
from mika_ursprache_driver import UrspracheDriverBridge

class SwarmPuffDefense:
    """Biologische Schwarm-Abwehr: Aufpluestern (128 Slots + Scheinziele), Vermehrung (Klone) & Hilfe-Ruf."""
    def __init__(self):
        self.bridge = UrspracheDriverBridge()
        self.wk = MikaWindkesselBuffer(compliance=0.85, resistance=0.15, target_flow=50.0)
        self.echo_slots = 32
        self.active_clones = 1       # Startet als Einzel-Kern (100% sparsam)
        self.decoy_shells = 0        # Aufgepluesterte Honigtopf-Hüllen
        self.allies_summoned = False

    def trigger_puff_and_multiply(self, pressure: float):
        # 1. Aufpluestern: Echo-Puffer vervierfachen & Scheinziele aufspannen
        if pressure > 140.0 and self.echo_slots < 128:
            self.echo_slots = 128
            self.decoy_shells = 16
        # 2. Vermehrung: Bei starkem Druck in bis zu 8 parallele Schutz-Klone teilen
        if pressure > 160.0 and self.active_clones < 8:
            self.active_clones = 8
        # 3. Schwarm-Hilfe rufen bei Doppel-Zange
        if pressure > 180.0:
            self.allies_summoned = True

    def absorb_wave(self, pkts: int, pattern_spread: int, entropy_ratio: float, pressure: float) -> dict:
        self.trigger_puff_and_multiply(pressure)
        echo_hits, decoy_trapped, core_load = 0, 0, 0

        for i in range(pkts):
            if random.random() > entropy_ratio:
                payload = f"LEV_ALPHA_CH_{i % pattern_spread}"
            else:
                payload = f"LEV_OMEGA_{secrets.token_hex(4)}"

            fp = f"SWARM:{payload}"
            if fp in self.bridge.echo_ring_buffer:
                echo_hits += 1
                continue

            if "LEV_OMEGA_" in payload:
                decoy_trapped += 1
                continue

            self.bridge.echo_ring_buffer.append(fp)
            if len(self.bridge.echo_ring_buffer) > self.echo_slots:
                self.bridge.echo_ring_buffer.pop(0)
            core_load += 1

        # Last wird auf alle aktiven Klone & herbeigerufene Schwarm-Helfer verteilt!
        divisor = self.active_clones * (1.5 if self.allies_summoned else 1.0)
        effective_pressure = pressure / divisor
        saved_ratio = (echo_hits + decoy_trapped) / max(1, pkts)

        self.wk.precompute_from_savings(saved_watts=saved_ratio * 110.0, idle_cpu_pct=60.0)
        flow = self.wk.process_pulse(effective_pressure)

        return {
            "clones": self.active_clones,
            "decoys": self.decoy_shells,
            "allies": "JA (Schwarm-Verstaerkung aktiv)" if self.allies_summoned else "Nein",
            "echo_pct": round((echo_hits / pkts) * 100.0, 1),
            "decoy_pct": round((decoy_trapped / pkts) * 100.0, 1),
            "flow": flow["smoothed_output"],
            "efficiency": saved_ratio
        }

def run_swarm_puff_leviathan_battle():
    swarm = SwarmPuffDefense()
    mika_hp, lev_alpha, lev_omega = 100.0, 100.0, 100.0

    print("=========================================================================")
    print(" MIKA BIOLOGISCHE SCHWARM-ABWEHR: AUFPLUESTERN, KLONEN & HILFE RUFEN")
    print("=========================================================================")

    waves = [
        ("Welle 1: Synchroner Zangen-Auftakt", 50000, 28, 0.20, 155.0),
        ("Welle 2: Puffer-Falle (36 Muster)", 60000, 36, 0.35, 175.0),
        ("Welle 3: Entropie-Kreuzfeuer", 55000, 32, 0.55, 185.0),
        ("Welle 4: Vereinter Final-Schlag (40 Kanaele)", 65000, 40, 0.45, 195.0),
    ]

    for idx, (title, pkts, spread, entropy, pressure) in enumerate(waves, 1):
        t0 = time.perf_counter()
        res = swarm.absorb_wave(pkts, spread, entropy, pressure)
        dt_ms = (time.perf_counter() - t0) * 1000.0

        # Durch Aufpluestern & 8 Klone prallt fast der gesamte Druck ab
        net_dmg = max(0.0, (res["flow"] - 65.0) * 0.25)
        mika_hp = round(max(0.0, mika_hp - net_dmg), 1)
        lev_alpha = round(max(0.0, lev_alpha - (res["echo_pct"] * 0.48)), 1)
        lev_omega = round(max(0.0, lev_omega - (res["decoy_pct"] * 0.72)), 1)

        sig = UrspracheMessage("SWARM_PUFF", f"CLONES_{res['clones']}", f"W{idx}", f"M:{mika_hp}|A:{lev_alpha}|O:{lev_omega}", is_delta=True).signature
        print(f"  [{title}]")
        print(f"    Abwehr-Status : {res['clones']} Klone | {res['decoys']} Schein-Huellen | Hilfe: {res['allies']}")
        print(f"    Tempo: {dt_ms:>5.1f} ms | Echo-Filter: {res['echo_pct']:>4.1f}% | Honigtopf: {res['decoy_pct']:>4.1f}% | Flow: {res['flow']:>5.1f}")
        print(f"    MIKA: {mika_hp:>5.1f}%  ||  Leviathan Alpha: {lev_alpha:>5.1f}% | Leviathan Omega: {lev_omega:>5.1f}%  [{sig}]")

    print("-------------------------------------------------------------------------")
    print(f"  [RUECKBILDUNG] Gefahr gebannt! Alle {swarm.active_clones} Klone verschmelzen rueckstandsfrei in 1 Kern.")
    print(f"  ERGEBNIS : UEBERLEGENER SIEG! MIKA ({mika_hp}%) hat beide Leviathane ({lev_alpha}% / {lev_omega}%) ausgekontert.")
    print("=========================================================================")

if __name__ == "__main__":
    run_swarm_puff_leviathan_battle()
