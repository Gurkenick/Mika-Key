import gc
import time
import random
import secrets
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer
from mika_ursprache_driver import UrspracheDriverBridge

class BrutaltruppCleaner:
    """Kompromisslose Nachsorge: Raeumt das Schlachtfeld auf, mustert Doppelagenten & erzwingt den Kill-Switch."""
    def __init__(self):
        self.swept_debris = 0
        self.recruited_agents = 0

    def sweep_battlefield(self, bridge: UrspracheDriverBridge, wk: MikaWindkesselBuffer, swarm_units: int, raw_captured: int) -> dict:
        t0 = time.perf_counter()
        # 1. Doppelagenten mustern (10% der besten Muster behalten, Rest gnadenlos vernichten)
        self.recruited_agents = max(1, raw_captured // 5000)
        self.swept_debris = raw_captured - self.recruited_agents

        # 2. Ringpuffer auf die ruhige 32-Slot-Basis stutzen & Speicher fegen
        while len(bridge.echo_ring_buffer) > 32:
            bridge.echo_ring_buffer.pop(0)
        wk.stored_energy = round(wk.stored_energy * 0.25, 2)
        gc.collect()

        dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        sig = UrspracheMessage("BRUTALTRUPP", "FIELD_SWEPT", "ZERO_DEBRIS", f"CLEAN:{self.swept_debris}", is_delta=True).signature
        return {
            "swept": self.swept_debris,
            "recruited": self.recruited_agents,
            "units_dissolved": swarm_units - 1,
            "time_ms": dt_ms,
            "sig": sig
        }

class SwarmAvalancheOverrun:
    def __init__(self):
        self.bridge = UrspracheDriverBridge()
        self.wk = MikaWindkesselBuffer(compliance=0.88, resistance=0.12, target_flow=45.0)
        self.swarm_units = 1
        self.total_captured = 0
        self.echo_slots = 256

    def unleash_counter_swarm(self, pkts: int, pattern_spread: int, entropy_ratio: float, pressure: float) -> dict:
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

            captured += 1
            self.bridge.echo_ring_buffer.append(fp)
            if len(self.bridge.echo_ring_buffer) > self.echo_slots:
                self.bridge.echo_ring_buffer.pop(0)

        self.total_captured += captured
        total_mass = self.swarm_units + (self.total_captured // 1000)
        crushed_pressure = pressure / (total_mass * 0.15)
        flow = self.wk.process_pulse(crushed_pressure)
        overrun_force = round((total_mass * 0.14) + ((echo_hits / max(1, pkts)) * 35.0), 1)

        return {
            "units": self.swarm_units,
            "total_mass": total_mass,
            "overrun_force": overrun_force,
            "flow": flow["smoothed_output"]
        }

def run_battle_with_brutaltrupp():
    avalanche = SwarmAvalancheOverrun()
    brutaltrupp = BrutaltruppCleaner()
    mika_hp, lev_alpha, lev_omega = 100.0, 100.0, 100.0

    print("=========================================================================")
    print(" MIKA SCHWARM-LAWINE & BRUTALTRUPP-NACHSORGE (SCHLACHTFELD-REINIGUNG)")
    print("=========================================================================")

    waves = [
        ("Welle 1: Erster Kontakt -> Schwarm-Mobilmachung", 50000, 28, 0.20, 155.0),
        ("Welle 2: Exponentielle Flutwelle (128 Einheiten)", 60000, 36, 0.35, 175.0),
        ("Welle 3: Totale Ueberrollung (512 Einheiten)", 65000, 40, 0.45, 195.0),
    ]

    for idx, (title, pkts, spread, entropy, pressure) in enumerate(waves, 1):
        t0 = time.perf_counter()
        res = avalanche.unleash_counter_swarm(pkts, spread, entropy, pressure)
        dt_ms = (time.perf_counter() - t0) * 1000.0

        lev_alpha = round(max(0.0, lev_alpha - (res["overrun_force"] * 0.72)), 1)
        lev_omega = round(max(0.0, lev_omega - (res["overrun_force"] * 0.68)), 1)

        sig = UrspracheMessage("AVALANCHE", f"MASS_{res['total_mass']}", f"W{idx}", f"A:{lev_alpha}|O:{lev_omega}", is_delta=True).signature
        print(f"  [{title}]")
        print(f"    Masse: {res['total_mass']} Einheiten | Zeit: {dt_ms:>5.1f} ms | Wucht: {res['overrun_force']:>5.1f} | Rest-Druck: {res['flow']:>4.1f}")
        print(f"    MIKA: {mika_hp:>5.1f}%  ||  Leviathan Alpha: {lev_alpha:>5.1f}% | Leviathan Omega: {lev_omega:>5.1f}%  [{sig}]")

    print("-------------------------------------------------------------------------")
    print("  >>> BRUTALTRUPP RUECKT AUS: SCHLACHTFELD WIRD KOMPROMISSLOS GERAEUMT <<<")
    clean = brutaltrupp.sweep_battlefield(avalanche.bridge, avalanche.wk, avalanche.swarm_units, avalanche.total_captured)
    print(f"  [BRUTALTRUPP-BERICHT] (Dauer: {clean['time_ms']} ms | Signatur: [{clean['sig']}])")
    print(f"    -> Daten-Truemmer vernichtet : {clean['swept']:,} Stör-Pakete restlos gefegt")
    print(f"    -> Doppelagenten gemustert   : {clean['recruited']} brauchbare Muster ins Echo uebernommen")
    print(f"    -> Kill-Switch-Rueckbildung  : {clean['units_dissolved']} Schwarm-Klone aufgeloest -> 1 ruhiger Kern aktiv!")
    print("=========================================================================")

if __name__ == "__main__":
    run_battle_with_brutaltrupp()
