import os
import time
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer

def get_top_process() -> tuple[str, float]:
    ignore = {"ps", "python3"}
    try:
        out = subprocess.check_output(
            ["ps", "-eo", "comm,%cpu", "--sort=-%cpu"],
            stderr=subprocess.DEVNULL, text=True
        ).splitlines()
        for line in out[1:]:
            parts = line.strip().rsplit(None, 1)
            if len(parts) == 2 and parts[0] not in ignore:
                return parts[0], float(parts[1])
    except Exception:
        pass
    return "kernel_idle", 1.0

def count_tcp_sockets() -> int:
    try:
        with open("/proc/net/tcp", "r") as f:
            return max(0, len(f.readlines()) - 1)
    except Exception:
        return 0

def run_system_babyphon(cycles: int = 5):
    dna = CellCheckpointGuard().register_dna("MIKA_SYS_BABYPHON", "DEEP_TELEMETRY_V2")
    wk = MikaWindkesselBuffer(compliance=0.72, resistance=0.22, target_flow=25.0)

    print("=========================================================================")
    print(f" MIKA SYSTEM-BABYPHON (PASSIVER ROENTGENBLICK) | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print("  Modus : 100% passives Lesen (/proc & ps) | Kein Eingriff ins System")
    print("-------------------------------------------------------------------------")

    for step in range(1, cycles + 1):
        proc_name, cpu_pct = get_top_process()
        sockets = count_tcp_sockets()
        flow = wk.process_pulse(cpu_pct)

        alert = flow["smoothed_output"] > 65.0
        state = f"ALARM_BIT=1 ({proc_name} schreit!)" if alert else "OK_BIT=0 (Ruhiger Schlaf)"
        sig = UrspracheMessage("BABYPHON", "SYS_PULSE", proc_name[:12], f"CPU:{cpu_pct}|TCP:{sockets}", is_delta=True).signature

        print(f"  [Takt {step}/{cycles}] Top-Prozess: {proc_name:<15} ({cpu_pct:>5.1f}% CPU) | TCP: {sockets:>2} | Flow: {flow['smoothed_output']:>5.1f} -> {state} [{sig}]")
        if step < cycles:
            time.sleep(1.0)

    print("-------------------------------------------------------------------------")
    print("  [KILL-SWITCH] System-Beobachtung sauber beendet.")
    print("=========================================================================")

if __name__ == "__main__":
    run_system_babyphon()
