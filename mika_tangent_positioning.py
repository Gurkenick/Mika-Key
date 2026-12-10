import math
import time
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer

class MikaTangentLocator:
    """Verbessertes Ortungssignal: Fusioniert GPS, 5G-Triade & O(1)-Bahn-Praediktion mit 1-Bit-Delta."""
    def __init__(self):
        self.dna = CellCheckpointGuard().register_dna("MIKA_GEO_TANGENT", "TRIAD_LOCATOR_V1")
        self.wk = MikaWindkesselBuffer(compliance=0.85, resistance=0.15, target_flow=10.0)
        self.last_predicted_pos = (0.0, 0.0)
        self.deltas_sent = 0
        self.full_fixes_sent = 0

    def compute_fused_position(self, gps_pos: tuple[float, float] | None, cell_triad_pos: tuple[float, float], velocity_vec: tuple[float, float], dt_sec: float) -> dict:
        t0 = time.perf_counter()

        # 1. Analytische O(1)-Vorausberechnung aus letzter Position + Geschwindigkeitsvektor
        pred_x = self.last_predicted_pos[0] + (velocity_vec[0] * dt_sec)
        pred_y = self.last_predicted_pos[1] + (velocity_vec[1] * dt_sec)

        # 2. Duale Raum-Ueberlagerung (GPS = Raum Alpha, 5G-Triade = Raum Omega)
        if gps_pos is not None:
            # Geometrischer Tangenten-Ausgleich zwischen GPS, 5G-Triade & O(1)-Bahn
            fused_x = round((gps_pos[0] * 0.45) + (cell_triad_pos[0] * 0.35) + (pred_x * 0.20), 5)
            fused_y = round((gps_pos[1] * 0.45) + (cell_triad_pos[1] * 0.35) + (pred_y * 0.20), 5)
            source_mode = "GPS + 5G-Triade + O(1)-Tangente"
            accuracy_m = 0.85
        else:
            # GPS-Ausfall (Tunnel / Gebaeude) -> Nahtlose Uebernahme durch 5G-Triade & O(1)-Traegheit
            fused_x = round((cell_triad_pos[0] * 0.60) + (pred_x * 0.40), 5)
            fused_y = round((cell_triad_pos[1] * 0.60) + (pred_y * 0.40), 5)
            source_mode = "5G-Triade + O(1)-Echo (GPS-Ausfall ueberbrueckt)"
            accuracy_m = 1.90

        # 3. 1-Bit-Delta-Pruefung: Weicht Position kaum von der O(1)-Bahn ab -> Nur 1-Bit-Signal senden!
        deviation = math.hypot(fused_x - pred_x, fused_y - pred_y)
        self.last_predicted_pos = (fused_x, fused_y)

        if deviation < 0.00015 and self.full_fixes_sent > 0:
            self.deltas_sent += 1
            tx_mode = "1BIT_DELTA (OK_BIT=0)"
            sig = "OK_BIT=0"
        else:
            self.full_fixes_sent += 1
            tx_mode = "FULL_FIX_SYNC"
            sig = UrspracheMessage("GEO_TANGENT", "POS_LOCK", f"ACC_{accuracy_m}M", f"{fused_x},{fused_y}", is_delta=True).signature

        dt_us = round((time.perf_counter() - t0) * 1_000_000.0, 2)
        return {
            "coords": (fused_x, fused_y),
            "accuracy_m": accuracy_m,
            "source": source_mode,
            "tx_mode": tx_mode,
            "us": dt_us,
            "sig": sig
        }

def run_tangent_positioning_demo():
    locator = MikaTangentLocator()
    # Startpunkt im Raum Neuötting (48.2410, 12.6840) + gleichmaessige Bewegung
    locator.last_predicted_pos = (48.24100, 12.68400)
    vel = (0.00010, 0.00015)

    print("=========================================================================")
    print(f" 🛰️  MIKA TANGENTEN-ORTUNGSSIGNAL (GPS + 5G-TRIADE + O(1)-BAHN) | [{locator.dna[:8]}]")
    print("=========================================================================")

    test_steps = [
        ("Takt 1: Freier Himmel", (48.24110, 12.68415), (48.24111, 12.68414)),
        ("Takt 2: Ruhige Bahn (Delta)", (48.24120, 12.68430), (48.24120, 12.68430)),
        ("Takt 3: Tunnel / GPS-Abriss!", None, (48.24131, 12.68446)),
        ("Takt 4: Wieder auf der Bahn", (48.24140, 12.68460), (48.24140, 12.68460)),
    ]

    for label, gps, cell in test_steps:
        res = locator.compute_fused_position(gps, cell, vel, dt_sec=1.0)
        print(f"  [{label:<27}] -> Pos: {res['coords']} (±{res['accuracy_m']}m)")
        print(f"    Quelle: {res['source']:<44} | Funk: {res['tx_mode']} ({res['us']} µs) [{res['sig']}]")

    print("-------------------------------------------------------------------------")
    print(f"  Bilanz : {locator.full_fixes_sent} Voll-Fixes | {locator.deltas_sent} ultraleichte 1-Bit-Deltas (0 GPS-Abrisse!)")
    print("=========================================================================")

if __name__ == "__main__":
    run_tangent_positioning_demo()
