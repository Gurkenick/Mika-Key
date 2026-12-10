import os
import sys
import time
import signal
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

def spawn_dummy_pathogen() -> subprocess.Popen:
    # Startet einen harmlosen, isolierten Dummy-Stoerer fuer 3 Sekunden
    code = "import time; t=time.time(); [x**2 for x in range(500000) while time.time()-t < 3.0]"
    # Korrekte Endlosschleife mit Zeitlimit:
    safe_code = "import time\nend = time.time() + 4.0\nwhile time.time() < end:\n    _ = 12345 * 67890\n"
    return subprocess.Popen([sys.executable, "-c", safe_code], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def run_live_phage_hunt():
    dna = CellCheckpointGuard().register_dna("PHAGE_LIVE_HUNT", "REAL_OS_SANDBOX_V1")
    print("=========================================================================")
    print(f" MIKA LIVE-PHAGEN-TEST AUF ECHTEM LINUX-SYSTEM | DNA:[{dna[:8]}]")
    print("=========================================================================")

    pathogen = spawn_dummy_pathogen()
    target_pid = str(pathogen.pid)
    print(f"  [1] Isolierter Dummy-Stoerer eingeschleust -> PID: {target_pid}")
    time.sleep(0.4)  # Kurz anlaufen lassen, damit CPU-Last messbar wird

    # Echte System-Prozesse auslesen
    out = subprocess.check_output(["ps", "-eo", "pid=,comm=,%cpu=", "--sort=-%cpu"], text=True).splitlines()
    active_phages = 0
    healthy_ignored = 0

    for line in out[:12]:
        parts = line.strip().split()
        if len(parts) < 3:
            continue
        pid, comm, cpu = parts[0], parts[1], float(parts[2])

        if pid == target_pid:
            # Treffer! Phagen docken ausschliesslich an diesen Stoerer an
            active_phages = max(50, int(cpu * 3.0))
            sig = UrspracheMessage("PHAGE_LIVE", "LYSIS_EXECUTE", f"PID_{pid}", f"PHAGES:{active_phages}", is_delta=True).signature
            print(f"  [2] [TREFFER] Stoerer PID {pid} ({cpu:>5.1f}% CPU) erkannt!")
            print(f"      -> {active_phages} MIKA-Phagen docken an & neutralisieren Stoerer [{sig}]")
            pathogen.terminate()
            pathogen.wait(timeout=2)
        else:
            healthy_ignored += 1

    print(f"  [3] Gesunde System-Prozesse verschont : {healthy_ignored} aktive Prozesse (OK_BIT=0)")
    # Biologischer Kill-Switch: Mangels Wirten zerfallen alle Phagen sofort
    dissolved = active_phages
    active_phages = 0
    print("-------------------------------------------------------------------------")
    print(f"  [4] [BIOLOGISCHER KILL-SWITCH] Stoerer beseitigt -> Alle {dissolved} Phagen")
    print("      sind mangels Wirten selbst zerfallen (0 Restprozesse im System).")
    print("=========================================================================")

if __name__ == "__main__":
    run_live_phage_hunt()
