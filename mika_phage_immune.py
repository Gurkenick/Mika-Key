import time
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

class MikaBacteriophage:
    """Gezielter Immun-Jaeger: Ignoriert gesunde Zellen, vermehrt sich im Stoerer & loest sich danach selbst auf."""
    def __init__(self, target_signature: str):
        self.target_signature = target_signature
        self.active_phages = 0

    def scan_and_neutralize(self, processes: list[dict]) -> list[str]:
        report = []
        for proc in processes:
            name = proc["name"]
            load = proc["cpu"]
            is_pathogen = proc.get("malicious", False)

            # Gesunde Prozesse werden voellig in Ruhe gelassen (1-Bit-Delta: OK_BIT=0)
            if not is_pathogen:
                report.append(f"  [GESUND]  {name:<18} ({load:>4.1f}% CPU) -> Phagen ignorieren Zelle (OK_BIT=0)")
                continue

            # Phage dockt an Stoerer an & nutzt dessen eigene Energie zur Vermehrung
            spawned = int(load * 2.5)
            self.active_phages += spawned
            sig = UrspracheMessage("PHAGE_LYSIS", "TARGET_LOCKED", name.upper(), f"PHAGES:{spawned}", is_delta=True).signature
            report.append(f"  [STOERER] {name:<18} ({load:>4.1f}% CPU) -> {spawned} Phagen docken an & loesen Stoerer auf! [{sig}]")

        # Biologischer Kill-Switch: Nach Beseitigung der Wirte zerfallen alle Phagen rueckstandsfrei
        dissolved = self.active_phages
        self.active_phages = 0
        report.append("-------------------------------------------------------------------------")
        report.append(f"  [BIOLOGISCHER KILL-SWITCH] Alle {dissolved} Phagen mangels Wirten selbst aufgeloest (0 Reste).")
        return report

def run_phage_demo():
    dna = CellCheckpointGuard().register_dna("MIKA_PHAGE_LAB", "TARGETED_LYSIS_V1")
    phage_unit = MikaBacteriophage("ENTROPY_PATHOGEN")

    # Gemischtes System-Umfeld: Gesunde Prozesse + 2 eingeschleuste Stoerer
    ecosystem = [
        {"name": "Opera_Express", "cpu": 18.5, "malicious": False},
        {"name": "Linux_Kernel_Sync", "cpu": 4.2, "malicious": False},
        {"name": "Rogue_Miner_X", "cpu": 88.0, "malicious": True},
        {"name": "GTX980Ti_165Hz", "cpu": 22.0, "malicious": False},
        {"name": "Spam_Flood_Daemon", "cpu": 64.0, "malicious": True},
    ]

    print("=========================================================================")
    print(f" MIKA BAKTERIOPHAGEN-IMMUNSYSTEM (GEZIELTE ZELL-ABWEHR) | [{dna[:8]}]")
    print("=========================================================================")
    for line in phage_unit.scan_and_neutralize(ecosystem):
        print(line)
    print("=========================================================================")

if __name__ == "__main__":
    run_phage_demo()
