import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_gpu_tuner import run_gpu_tangent_tuner
from mika_port_guard import audit_active_connections
from mika_sys_doctor import run_doctor

def run_full_system_optimization():
    dna = CellCheckpointGuard().register_dna("MIKA_SYSTEM_SUITE", "UNIFIED_OPTIMIZER_V1")
    print("\n#########################################################################")
    print(f" MIKA SCHRITT 3: ZENTRALES SYSTEM-COCKPIT | DNA:[{dna[:8]}]")
    print("#########################################################################\n")

    run_doctor()
    print()
    run_gpu_tangent_tuner()
    print()
    audit_active_connections()

    sig = UrspracheMessage("SYSTEM_SUITE", "CYCLE_COMPLETE", "LOCAL_NODE", "CLEAN_EXIT", is_delta=True).signature
    print("\n=========================================================================")
    print(f" [KILL-SWITCH BEREIT] Alle Pruefungen abgeschlossen | Signatur: [{sig}]")
    print(" Kein Hintergrund-Ballast aktiv – System bleibt in der ruhigen Tangente.")
    print("=========================================================================")

if __name__ == "__main__":
    run_full_system_optimization()
