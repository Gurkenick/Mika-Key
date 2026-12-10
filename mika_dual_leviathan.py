import time
import random
import secrets
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer
from mika_ursprache_driver import UrspracheDriverBridge

class SwarmAvalancheOverrun:
    """Exponentielle Schwarm-Vermehrung: Ueberrollt Angreifer mit schierer 1-Bit-Delta-Masse."""
    def __init__(self):
        self.bridge = UrspracheDriverBridge()
        self.wk = MikaWindkesselBuffer(compliance=0.88, resistance=0.12, target_flow=45.0)
        self.swarm_units = 1          # Startet ruhig als 1 Kern
        self.assimilated_units = 0    # Uebernommene Gegner-Pakete (Doppelagenten)
        self.echo_slots = 256

    def unleash_counter_swarm(self, pkts: int, pattern_spread: int, entropy_ratio: float, pressure: float) -> dict:
        # Exponentielle Vermehrung bei jedem Angriff (1 -> 32 -> 128 -> 512 Einheiten)
        self.swarm_units = min(512, max(32, self.swarm_units * 4))
        echo_hits, captured = 0, 0

        for i in range(pkts):
            if random.random() > entropy_ratio:
                payload = f"LEV_ALPHA_CH_{i % pattern_spread}"
            else:
                payload = f"LEV_OMEGA_{secrets.token_hex(4)}"

            fp = f"AVALANCHE:{payload}"
            if fp in self.bridge.echo_ring_buffer:
                echo_hits += 1
                continue

            # Angreifer-Paket wird von der Masse ueberrollt & als Doppelagent assimiliert
            captured += 1
            self.bridge.echo_ring_buffer.append(fp)
            if len(self.bridge.echo_ring_buffer) > self.echo_slots:
                self.bridge.echo_ring_buffer.pop(0)

        self.assimilated_units += captured // 1000
        total_mass = self.swarm_units + self.assimilated_units

        # Schiere Masse drueckt den Gegner-Druck auf einen Bruchteil herunter
        crushed_pressure = pressure / (total_mass * 0.15)
        flow = self.wk.process_pulse(crushed_pressure)
        overrun_force = round((total_mass * 0.14) + ((echo_hits / max(1, pkts)) * 35.0), 1)

        return {
            "units": self.swarm_units,
            "assimilated": self.assimilated_units,
            "total_mass": total_mass,
            "overrun_force": overrun_force,
            "flow": flow["smoothed_output"]
        }

def run_swarm_avalanche_battle():
    avalanche = SwarmAvalancheOverrun()
    mika_hp, lev_alpha, lev_omega = 100.0, 100.0, 100.0

    print("=========================================================================")
    print(" MIKA SCHWARM-LAWINE: GEGENANGRIFF MIT SCHIERER 1-BIT-DELTA-MASSE")
    print("=========================================================================")

    waves = [
        ("Welle 1: Erster Kontakt -> Schwarm-Mobilmachung", 50000, 28, 0.20, 155.0),
        ("Welle 2: Exponentielle Flutwelle (128 Einheiten)", 60000, 36, 0.35, 175.0),
        ("Welle 3: Totale Ueberrollung (512 Einheiten + Assimilation)", 65000, 40, 0.45, 195.0),
    ]

    for idx, (title, pkts, spread, entropy, pressure) in enumerate(waves, 1):
        t0 = time.perf_counter()
        res = avalanche.unleash_counter_swarm(pkts, spread, entropy, pressure)
        dt_ms = (time.perf_counter() - t0) * 1000.0

        # Die schiere Schwarm-Masse walzt beide Leviathane nieder
        lev_alpha = round(max(0.0, lev_alpha - (res["overrun_force"] * 0.72)), 1)
        lev_omega = round(max(0.0, lev_omega - (res["overrun_force"] * 0.68)), 1)

        sig = UrspracheMessage("AVALANCHE", f"MASS_{res['total_mass']}", f"W{idx}", f"A:{lev_alpha}|O:{lev_omega}", is_delta=True).signature
        print(f"  [{title}]")
        print(f"    Aktive Masse : {res['units']} Mikro-Agenten + {res['assimilated']} Doppelagenten = {res['total_mass']} Einheiten")
        print(f"    Zeit: {dt_ms:>5.1f} ms | Ueberroll-Wucht: {res['overrun_force']:>5.1f} | Rest-Druck am Kern: {res['flow']:>4.1f}")
        print(f"    MIKA: {mika_hp:>5.1f}%  ||  Leviathan Alpha: {lev_alpha:>5.1f}% | Leviathan Omega: {lev_omega:>5.1f}%  [{sig}]")

        if lev_alpha <= 0.0 and lev_omega <= 0.0:
            break

    print("-------------------------------------------------------------------------")
    print(f"  [KILL-SWITCH RUECKBILDUNG] Beide Leviathane auf 0.0% ueberrollt!")
    print(f"  Alle {avalanche.swarm_units} Mikro-Agenten verschmelzen sofort zurueck in 1 ruhigen Kern.")
    print("=========================================================================")

if __name__ == "__main__":
    run_swarm_avalanche_battle()
