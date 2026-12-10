import subprocess
import re
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

def tune_display_tangent():
    dna = CellCheckpointGuard().register_dna("MIKA_DISPLAY_TUNER", "REFRESH_TANGENT_V1")
    try:
        xr_out = subprocess.check_output(["xrandr", "--query"], stderr=subprocess.DEVNULL, text=True)
    except Exception:
        print("xrandr nicht verfuegbar (Wayland-Sitzung erkannt).")
        return

    connected_outputs = []
    current_out = None
    best_mode = None
    best_hz = 0.0
    cur_hz = 0.0

    for line in xr_out.splitlines():
        if " connected" in line:
            current_out = line.split()[0]
            best_mode, best_hz, cur_hz = None, 0.0, 0.0
        elif current_out and line.startswith("   "):
            parts = line.strip().split()
            res = parts[0]
            for token in parts[1:]:
                hz_match = re.match(r"^(\d+\.\d+)(\*?)(\+?)$", token)
                if hz_match:
                    hz = float(hz_match.group(1))
                    if "*" in hz_match.group(2):
                        cur_hz = hz
                    if not best_mode or res == best_mode:
                        best_mode = res
                        if hz > best_hz:
                            best_hz = hz
            if best_mode and res != best_mode:
                current_out = None

        if current_out and best_mode and best_hz > 0:
            if not any(x[0] == current_out for x in connected_outputs):
                connected_outputs.append([current_out, best_mode, cur_hz, best_hz])
            else:
                for item in connected_outputs:
                    if item[0] == current_out and item[1] == best_mode:
                        item[2] = max(item[2], cur_hz)
                        item[3] = max(item[3], best_hz)

    print("=========================================================================")
    print(f" MIKA DISPLAY-TUNER – MONITOR- & BILDWIEDERHOLRATEN-TANGENTE | [{dna[:8]}]")
    print("=========================================================================")

    for out_name, res, c_hz, b_hz in connected_outputs:
        print(f"  Monitor erkannt    : {out_name} ({res})")
        print(f"  Aktuelle Bildrate  : {c_hz:.2f} Hz | Maximal moeglich: {b_hz:.2f} Hz")
        if b_hz > c_hz + 1.0:
            subprocess.run(["xrandr", "--output", out_name, "--mode", res, "--rate", str(b_hz)], stderr=subprocess.DEVNULL)
            print(f"  -> [OPTIMIERT] Bildrate auf fluessige {b_hz:.2f} Hz angehoben!")
        else:
            print("  -> [OK] Monitor laeuft bereits auf maximaler Bildrate.")

    # Sanfte NVIDIA Composition-Pipeline gegen Scroll-Ruckler aktivieren (falls nvidia-settings aktiv)
    res_nv = subprocess.run(
        ["nvidia-settings", "--assign", "CurrentMetaMode=nvidia-auto-select +0+0 {ForceCompositionPipeline=On}"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    nv_status = "AKTIV (Weiches Scrollen ohne Tearing)" if res_nv.returncode == 0 else "Standard-Compositor aktiv"
    sig = UrspracheMessage("DISPLAY_TUNER", "SYNC_REFRESH", "MONITOR_OUT", f"COUNT:{len(connected_outputs)}", is_delta=True).signature

    print(f"  NVIDIA Bildfluss   : {nv_status}")
    print(f"  Ursprache-Signatur : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    tune_display_tangent()
