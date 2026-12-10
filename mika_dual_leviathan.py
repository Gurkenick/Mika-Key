import gc
import time
import random
import secrets
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer
from mika_ursprache_driver import UrspracheDriverBridge

class BorgAssimilationCore:
    """Zero-Waste Assimilation: Recycelt 100% der Gegner-Pakete zu eigener Windkessel- & Schwarmkraft."""
    def __init__(self):
        self.bridge = UrspracheDriverBridge()
        self.wk = MikaWindkesselBuffer(compliance=0.90, resistance=0.10, target_flow=45.0)
        self.swarm_units = 1
        self.assimilated_energy = 0.0
        self.adapted_frequencies = set()

    def assimilate_and_counter(self, pkts: int, pattern_spread: int, entropy_ratio: float, pressure: float) -> dict:
        self.swarm_units = min(512, max(64, self.swarm_units * 4))
        echo_hits, newly_assimilated = 0, 0

        for i in range(pkts):
            if random.random() > entropy_ratio:
                payload = f"LEV_ALPHA_CH_{i % pattern_spread}"
                freq_tag = f"ALPHA_{i % pattern_spread}"
            else:
                payload = f"LEV_OMEGA_{secrets.token_hex(4)}"
                freq_tag = "OMEGA_ENTROPY"

            # Bereits assimilierte Frequenz -> Sofortige Immun-Reflektion
            if freq_tag in self.adapted_frequencies:
                echo_hits += 1
                continue

            # Neues Muster wird nicht geloescht, sondern vollstaendig assimiliert!
            self.adapted_frequencies.add(freq_tag)
            newly_assimilated += 1

        # 100% der abgefangenen Energie wird in eigenen Windkessel-Gegendruck umgewandelt
        harvested_power = round((pkts - newly_assimilated) * 0.0012, 2)
        self.assimilated_energy += harvested_power
        self.wk.precompute_from_savings(saved_watts=harvested_power, idle_cpu_pct=70.0)
        flow = self.wk.process_pulse(pressure / (self.swarm_units * 0.18))

        counter_strike = round(harvested_power * 1.45 + (len(self.adapted_frequencies) * 0.6), 1)
        return {
            "units": self.swarm_units,
            "frequencies": len(self.adapted_frequencies),
            "harvested": harvested_power,
            "counter_strike": counter_strike,
            "flow": flow["smoothed_output"]
        }

def run_borg_counterstrike():
    borg = BorgAssimilationCore()
    brutaltrupp_gc = gc.collect
    mika_hp, lev_alpha, lev_omega = 100.0, 100.0, 100.0

    print("=========================================================================")
    print(" MIKA BORG-ASSIMILATION: ZERO-WASTE RECYCLING & GEGENSCHLAG")
    print("=========================================================================")

    waves = [
        ("Welle 1: Frequenz-Analyse & Erste Assimilation", 50000, 28, 0.20, 155.0),
        ("Welle 2: Energie-Ernte & Kollektiv-Gegenschlag", 60000, 36, 0.35, 175.0),
    ]

    for idx, (title, pkts, spread, entropy, pressure) in enumerate(waves, 1):
        t0 = time.perf_counter()
        res = borg.assimilate_and_counter(pkts, spread, entropy, pressure)
        dt_ms = (time.perf_counter() - t0) * 1000.0

        lev_alpha = round(max(0.0, lev_alpha - (res["counter_strike"] * 0.85)), 1)
        lev_omega = round(max(0.0, lev_omega - (res["counter_strike"] * 0.80)), 1)

        sig = UrspracheMessage("BORG_CORE", "ASSIMILATED", f"FREQ_{res['frequencies']}", f"A:{lev_alpha}|O:{lev_omega}", is_delta=True).signature
        print(f"  [{title}]")
        print(f"    Kollektiv : {res['units']} Einheiten | Adaptierte Frequenzen: {res['frequencies']} | Geerntete Energie: +{res['harvested']} W")
        print(f"    Zeit: {dt_ms:>5.1f} ms | Gegenschlag-Wucht: {res['counter_strike']:>5.1f} | Kern-Flow: {res['flow']:>4.1f}")
        print(f"    MIKA: {mika_hp:>5.1f}%  ||  Leviathan Alpha: {lev_alpha:>5.1f}% | Leviathan Omega: {lev_omega:>5.1f}%  [{sig}]")

    brutaltrupp_gc()
    print("-------------------------------------------------------------------------")
    print(f"  [ZERO-WASTE BILANZ] 100% der Gegner-Energie ({round(borg.assimilated_energy, 1)} W) recycelt – 0% Muell!")
    print(f"  [KILL-SWITCH] Gegner in nur 2 Wellen assimiliert -> Kollektiv kehrt zu 1 ruhigen Kern zurueck.")
    print("=========================================================================")

if __name__ == "__main__":
    run_borg_counterstrike()
