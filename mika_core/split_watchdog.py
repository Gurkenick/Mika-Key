import time
import hashlib

class TaktKennlinie:
    def __init__(self, upper_tangent_ms=60.0):
        self.upper_tangent = upper_tangent_ms
        self.ema_ms = 20.0
        self.history = []

    def record_beat(self, duration_ms: float) -> dict:
        self.ema_ms = (0.4 * duration_ms) + (0.6 * self.ema_ms)
        healthy = self.ema_ms <= self.upper_tangent
        self.history.append((time.time(), round(duration_ms, 2), round(self.ema_ms, 2), healthy))
        if len(self.history) > 50:
            self.history.pop(0)
        return {
            "raw_ms": round(duration_ms, 2),
            "ema_ms": round(self.ema_ms, 2),
            "upper_tangent_ms": self.upper_tangent,
            "kennlinie_ok": healthy
        }

class SplitTaskGuardian:
    @staticmethod
    def solve_joint_task(task_id: str, part_a_result: str, part_b_result: str) -> dict:
        if not part_a_result or not part_b_result:
            return {"valid": False, "reason": "Unvollständige Split-Aufgabe"}
        combined_key = hashlib.sha256(f"{task_id}:{part_a_result}+{part_b_result}".encode()).hexdigest()[:12]
        return {"valid": True, "joint_key": combined_key}

    @staticmethod
    def swarm_audit_mika(mika_command: str, swarm_consensus: str, kennlinie_ok: bool) -> dict:
        if not kennlinie_ok:
            return {"approved": False, "veto_reason": "EMA-Takt-Tangente gerissen!"}
        if mika_command != swarm_consensus:
            return {"approved": False, "veto_reason": "Mika weicht vom Konsens ab!"}
        return {"approved": True, "status": "EINKLANG"}
