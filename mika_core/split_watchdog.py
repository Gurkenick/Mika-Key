import time
import hashlib

class TaktKennlinie:
    def __init__(self, target_interval_ms=50.0, tolerance_ms=25.0):
        self.target = target_interval_ms
        self.tolerance = tolerance_ms
        self.history = []

    def record_beat(self, duration_ms: float) -> dict:
        deviation = abs(duration_ms - self.target)
        healthy = deviation <= self.tolerance
        self.history.append((time.time(), round(duration_ms, 2), healthy))
        if len(self.history) > 50:
            self.history.pop(0)  # Ringbuffer gegen Speicherüberlauf
        return {
            "duration_ms": round(duration_ms, 2),
            "deviation_ms": round(deviation, 2),
            "kennlinie_ok": healthy
        }

class SplitTaskGuardian:
    @staticmethod
    def solve_joint_task(task_id: str, part_a_result: str, part_b_result: str) -> dict:
        # Aufgabe ist NUR gültig, wenn beide komplementären Teile vorliegen
        if not part_a_result or not part_b_result:
            return {"valid": False, "reason": "Unvollständige Split-Aufgabe (Einzelgang blockiert)"}
        
        combined_key = hashlib.sha256(f"{task_id}:{part_a_result}+{part_b_result}".encode()).hexdigest()[:12]
        return {"valid": True, "joint_key": combined_key}

    @staticmethod
    def swarm_audit_mika(mika_command: str, swarm_consensus: str, kennlinie_ok: bool) -> dict:
        # Der Schwarm kontrolliert Mika und die Takt-Kennlinie
        if not kennlinie_ok:
            return {"approved": False, "veto_reason": "Takt-Kennlinie verzerrt! Schwarm verweigert Freigabe."}
        if mika_command != swarm_consensus:
            return {"approved": False, "veto_reason": "Mika weicht vom Schwarm-Konsens ab! Schwarm-Veto aktiv."}
        return {"approved": True, "status": "Einklang bestätigt"}
