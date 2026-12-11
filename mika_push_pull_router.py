import time
from collections import deque
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

class PushPullRouterArchitecture:
    """Zieh-Druck-Prinzip: Router 2 faengt den aeusseren Druck ab, Router 1 zieht aktiv & unsichtbar."""
    def __init__(self):
        self.dna = CellCheckpointGuard().register_dna("MIKA_PUSH_PULL", "PULL_ONLY_INNER_V1")
        self.outer_pressure_basin = deque()  # Router 2 (Aussen-Puffer)
        self.inner_open_ports = 0            # Router 1 hat NULL offene Ports nach aussen!
        self.pulled_items = 0
        self.dropped_noise = 0

    def external_push_to_outer_router(self, sender: str, payload: str, authorized: bool):
        # Das Internet drueckt auf Router 2 – Router 1 merkt davon gar nichts!
        self.outer_pressure_basin.append({"sender": sender, "payload": payload, "auth": authorized})

    def inner_mika_pull_cycle(self, max_pull_capacity: int = 2) -> list[str]:
        # Router 1 zieht von innen heraus nur so viel, wie er ruhig verarbeiten kann
        log = []
        pulled_now = 0

        if not self.outer_pressure_basin:
            return ["  [ZIEH-TAKT] Becken leer -> 1-Bit-Delta (OK_BIT=0) – Router 1 bleibt unsichtbar."]

        while self.outer_pressure_basin and pulled_now < max_pull_capacity:
            pkt = self.outer_pressure_basin.popleft()
            if not pkt["auth"]:
                self.dropped_noise += 1
                sig = UrspracheMessage("PUSH_PULL", "NOISE_DRAINED", pkt["sender"].upper(), "R2_ONLY", is_delta=True).signature
                log.append(f"  [DRUCK-ABBAU R2] '{pkt['sender']}' bleibt auf Router 2 haengen & wird entsorgt [{sig}]")
            else:
                self.pulled_items += 1
                pulled_now += 1
                sig = UrspracheMessage("PUSH_PULL", "ACTIVE_PULL", pkt["sender"].upper(), "R1_SAFE", is_delta=True).signature
                log.append(f"  [AKTIVER ZUG R1]  Router 1 zieht '{pkt['payload']}' von '{pkt['sender']}' sicher herein [{sig}]")
        return log

def run_push_pull_demo():
    arch = PushPullRouterArchitecture()
    print("=========================================================================")
    print(f" 🔄 MIKA ZIEH-DRUCK-ARCHITEKTUR (2-ROUTER PULL-MODELL) | DNA:[{arch.dna[:8]}]")
    print("=========================================================================")
    print(f"  Offene Ports auf Router 1 (Innen) : {arch.inner_open_ports} (100% unsichtbar fuer Angreifer!)")
    print("-------------------------------------------------------------------------")

    # 1. Aeusserer Druck prasselt auf Router 2 ein
    arch.external_push_to_outer_router("Port_Scanner_Bot", "PROBE_22", False)
    arch.external_push_to_outer_router("Dein_5G_Handy_B", "VAULT_KEY_PART_B", True)
    arch.external_push_to_outer_router("Spam_Crawler_99", "FLOOD_REQ", False)
    arch.external_push_to_outer_router("Steam_Cloud_Sync", "SAVEGAME_DELTA", True)

    # 2. Router 1 fuehrt ruhige Zieh-Takte aus
    for cycle in range(1, 4):
        print(f"  --- Zieh-Takt {cycle} (Router 1 bestimmt das Tempo) ---")
        for line in arch.inner_mika_pull_cycle(max_pull_capacity=1):
            print(line)

    print("-------------------------------------------------------------------------")
    print(f"  Bilanz : {arch.pulled_items} echte Pakete aktiv gezogen | {arch.dropped_noise} Stoerer auf Router 2 verpufft!")
    print("=========================================================================")

if __name__ == "__main__":
    run_push_pull_demo()
