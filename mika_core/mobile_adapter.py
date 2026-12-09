import os
import json
from mika_core.ursprache import UrspracheMessage
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.tangent_engine import TangentOptimizer

class MobileAnchorNode:
    def __init__(self, device_name="Mobile_Node_01"):
        self.device_name = device_name
        self.cell_guard = CellCheckpointGuard()
        self.tangent = TangentOptimizer(baseline_val=100.0) # 100% Akku-Korridor
        self.anchor_dna = self.cell_guard.register_dna("Mobile_Anchor", "URSPRACHE_V1_BATTERY_NODE")

    def receive_anchor_pulse(self, level_pct: float, temp_c: float, drain_rate: float) -> dict:
        # 1. Zellschutz-Pruefung am Anker
        dna_check = self.cell_guard.check_division_checkpoint("Mobile_Anchor", "URSPRACHE_V1_BATTERY_NODE")
        if not dna_check["allowed"]:
            return {"status": "BLOCKED", "reason": dna_check["reason"]}

        # 2. Tangenten-Berechnung fuer den Akku-Korridor (Spar-These vs. Last-Antithese)
        alpha = [("DEEP_SLEEP", 100.0, 99.0), ("TANGENT_ECO", 82.0, 97.0), ("CRITICAL_LOW", 15.0, 40.0)]
        omega = [("IDLE_SYNC", 100.0, 100.0), ("5G_STREAM", 145.0, 88.0), ("THERMAL_SPIKE", 210.0, 30.0)]
        t_opt = self.tangent.compute_tangent(alpha, omega)

        # 3. Uebersetzung in die reine Ursprache (Dein Anker)
        is_anomaly = (temp_c > 40.0) or (drain_rate > 15.0)
        action = "BATTERY_DELTA_ALERT" if is_anomaly else "OK_BIT"
        payload = f"LVL:{level_pct}%|TEMP:{temp_c}C|DRAIN:{drain_rate}%/h|TANGENT:{t_opt['tangent_point']}"

        msg = UrspracheMessage(self.device_name, action, "MIKA_ANCHOR", payload, is_delta=is_anomaly)
        return {
            "status": "ANCHORED",
            "dna_verified": dna_check["dna"],
            "ursprache_packet": msg.to_dict()
        }

if __name__ == "__main__":
    node = MobileAnchorNode()
    print(node.receive_anchor_pulse(level_pct=78.0, temp_c=31.2, drain_rate=4.5))
