import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer

def optimize_browser_logistics(browser_name: str = "opera"):
    dna = CellCheckpointGuard().register_dna("MIKA_LOGISTICS_HUB", "SMART_LANES_V2")
    wk = MikaWindkesselBuffer(compliance=0.75, resistance=0.20, target_flow=30.0)

    try:
        out = subprocess.check_output(
            ["ps", "-C", browser_name, "-o", "pid=,%cpu=,rss="],
            stderr=subprocess.DEVNULL, text=True
        ).splitlines()
    except Exception:
        out = []

    express_pids, idle_pids = [], []
    total_cpu = 0.0

    for line in out:
        parts = line.strip().split()
        if len(parts) == 3:
            pid, cpu, rss = parts[0], float(parts[1]), int(parts[2])
            total_cpu += cpu
            # Aktive Tabs/Renderer (> 1.5% CPU oder > 250 MB RAM) auf die Express-Spur
            if cpu > 1.5 or rss > 250000:
                express_pids.append(pid)
                subprocess.run(["renice", "-n", "-5", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                subprocess.run(["ionice", "-c", "2", "-n", "0", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                idle_pids.append(pid)
                subprocess.run(["renice", "-n", "5", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                subprocess.run(["ionice", "-c", "3", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    flow = wk.process_pulse(total_cpu)
    sig = UrspracheMessage("LOGISTICS", "TWO_LANE_SPLIT", browser_name.upper(), f"EXP:{len(express_pids)}|IDLE:{len(idle_pids)}", is_delta=True).signature

    print("=========================================================================")
    print(f" MIKA LOGISTIK-ZENTRALE – ZWEI-SPUREN-VERTEILUNG | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print(f"  Gesamt-Flotte      : {len(express_pids) + len(idle_pids)} Prozesse ({browser_name.capitalize()})")
    print(f"  Express-Spur (Aktiv): {len(express_pids):>2} Prozesse -> Maximale Reaktions-Vorfahrt")
    print(f"  Park-Spur (Schlaf) : {len(idle_pids):>2} Prozesse -> Energiespar-Puffer (Idle)")
    print(f"  Windkessel-Flow    : {flow['smoothed_output']} (Rohlast: {round(total_cpu, 1)}% CPU)")
    print(f"  Ursprache-Audit    : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    optimize_browser_logistics("opera")
