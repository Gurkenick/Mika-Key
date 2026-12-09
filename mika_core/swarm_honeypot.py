import os
import shutil

class SwarmGuardian:
    def __init__(self, honeypot_dir="/tmp/mika_shadow_honeypot", max_msgs_per_tick=2):
        self.honeypot_dir = honeypot_dir
        self.max_msgs = max_msgs_per_tick
        self.isolated_agents = set()
        self.probation_agents = set()
        self.immune_signatures = set()
        self.public_ledger = []
        self._tick_counts = {}

    def reset_tick_gatekeeper(self):
        self._tick_counts.clear()

    def edge_gatekeeper_allow(self, sender: str) -> bool:
        # Blockiert Spam VOR der teuren SHA256-Hash-Berechnung!
        count = self._tick_counts.get(sender, 0) + 1
        self._tick_counts[sender] = count
        return count <= self.max_msgs

    def setup_honeypot(self):
        os.makedirs(self.honeypot_dir, exist_ok=True)

    def revoke_all(self):
        if os.path.exists(self.honeypot_dir):
            shutil.rmtree(self.honeypot_dir)
        self.isolated_agents.clear()
        self.probation_agents.clear()
        self.public_ledger.clear()
        self._tick_counts.clear()

    def evaluate_swarm(self, messages: list) -> dict:
        ok_bits = 0
        alerts = []

        for msg in messages:
            if not msg.verify():
                alerts.append(f"[SIGNATUR-BRUCH] Manipulierte Nachricht von {msg.sender} verworfen!")
                continue

            self.public_ledger.append(msg.to_dict())
            if len(self.public_ledger) > 200:
                self.public_ledger.pop(0)  # Ringbuffer im Logbuch

            if not msg.is_delta and msg.action == "OK_BIT":
                ok_bits += 1
            else:
                alerts.append(msg)

        return {"ok_bits": ok_bits, "alerts": alerts}

    def route_to_honeypot(self, agent_id: str, payload: str):
        self.setup_honeypot()
        self.isolated_agents.add(agent_id)
        self.immune_signatures.add(payload)
        with open(os.path.join(self.honeypot_dir, "captured_anomalies.log"), "a") as f:
            f.write(f"{agent_id}: {payload}\n")

    def rehabilitate_as_double_agent(self, agent_id: str):
        if agent_id in self.isolated_agents:
            self.isolated_agents.remove(agent_id)
            self.probation_agents.add(agent_id)
