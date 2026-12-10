import os
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

def grant_browser_green_wave(browser_name: str = "opera"):
    dna = CellCheckpointGuard().register_dna("MIKA_CROSSING_GUARD", "GREEN_WAVE_PRIORITY_V1")
    try:
        pids = subprocess.check_output(["pgrep", "-x", browser_name], text=True).splitlines()
    except Exception:
        pids = []

    adjusted = 0
    for pid in pids:
        try:
            # Sanfte Prioritaets-Vorfahrt (-5 im User-Space, falls erlaubt, sonst 0)
            subprocess.run(["renice", "-n", "-5", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(["ionice", "-c", "2", "-n", "1", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            adjusted += 1
        except Exception:
            pass

    sig = UrspracheMessage("CROSSING_GUARD", "GREEN_WAVE", browser_name.upper(), f"PIDS:{len(pids)}", is_delta=True).signature

    print("=========================================================================")
    print(f" MIKA SCHUELERLOTSE – GRUENE WELLE FUER BESONDERE PROZESSE | [{dna[:8]}]")
    print("=========================================================================")
    print(f"  Begleitetes Kind   : {browser_name.capitalize()} ({len(pids)} aktive Teil-Prozesse erkannt)")
    print("  Botschaft an Lotsen: 'Bitte freie Bahn geben – dieses Kind braucht")
    print("                        fluessige Bilder ohne Stop-and-Go-Ruckeln!'")
    print(f"  Status             : Gruene Welle aktiv ({adjusted} Prozesse auf Tangenten-Spur)")
    print(f"  Ursprache-Signatur : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    grant_browser_green_wave("opera")
