import os
import gc
import sys
import time
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

def spawn_dummy_pathogen() -> subprocess.Popen:
    safe_code = "import time\nend = time.time() + 4.0\nwhile time.time() < end:\n    _ = 12345 * 67890\n"
    return subprocess.Popen([sys.executable, "-c", safe_code], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def run_live_phage_hunt_with_brutaltrupp():
    dna = CellCheckpointGuard().register_dna("PHAGE_BRUTALTRUPP", "REAL_OS_SWEEP_V2")
    print("=========================================================================")
    print(f" MIKA LIVE-PHAGEN-JAGD & BRUTALTRUPP-NACHSORGE | DNA:[{dna[:8]}]")
    print("=========================================================================")

    pathogen = spawn_dummy_pathogen()
    target_pid = str(pathogen.pid)
    print(f"  [1] Isolierter Dummy-Stoerer eingeschleust -> PID: {target_pid}")
    time.sleep(0.4)

    out = subprocess.check_output(["ps", "-eo", "pid=,comm=,%cpu=", "--sort=-%cpu"], text=True).splitlines()
    active_phages = 0
    healthy_ignored = 0

    for line in out[:12]:
        parts = line.strip().split()
        if len(parts) < 3:
            continue
        pid, comm, cpu = parts[0], parts[1], float(parts[2])

        if pid == target_pid:
            active_phages = max(50, int(cpu * 3.0))
            sig = UrspracheMessage("PHAGE_LIVE", "LYSIS_EXECUTE", f"PID_{pid}", f"PHAGES:{active_phages}", is_delta=True).signature
            print(f"  [2] [TREFFER] Stoerer PID {pid} ({cpu:>5.1f}% CPU) erkannt!")
            print(f"      -> {active_phages} MIKA-Phagen docken an & loesen Stoerer auf [{sig}]")
            pathogen.terminate()
            pathogen.wait(timeout=2)
        else:
            healthy_ignored += 1

    print(f"  [3] Gesunde System-Prozesse verschont : {healthy_ignored} aktive Prozesse (OK_BIT=0)")
    dissolved = active_phages
    active_phages = 0
    print(f"  [4] [BIOLOGISCHER KILL-SWITCH] Alle {dissolved} Phagen mangels Wirten zerfallen.")

    # Stufe 5: Der Brutaltrupp rueckt zur kompromisslosen Endreinigung aus
    print("-------------------------------------------------------------------------")
    print("  >>> BRUTALTRUPP RUECKT AUS: KONTROLLE AUF ZOMBIE-PROZESSE & RESTE <<<")
    t_sweep = time.perf_counter()
    zombie_free = not os.path.exists(f"/proc/{target_pid}")
    collected_objs = gc.collect()
    dt_sweep = round((time.perf_counter() - t_sweep) * 1000.0, 2)
    b_sig = UrspracheMessage("BRUTALTRUPP", "PROC_VERIFIED_CLEAN", f"PID_{target_pid}", "ZERO_ZOMBIES", is_delta=True).signature

    print(f"  [5] [BRUTALTRUPP-ABSCHLUSS] ({dt_sweep} ms | Signatur: [{b_sig}])")
    print(f"      -> /proc/{target_pid}-Pruefung : {'RESTLOS GETILGT (Kein Zombie-Prozess)' if zombie_free else 'WARNUNG: Rest gefunden'}")
    print(f"      -> Speicher-Reinigung   : {collected_objs} verwaiste Objekte aus dem RAM gefegt")
    print("=========================================================================")

if __name__ == "__main__":
    run_live_phage_hunt_with_brutaltrupp()
