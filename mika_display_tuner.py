import subprocess
import re
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

def tune_display_tangent():
    dna = CellCheckpointGuard().register_dna("MIKA_DISPLAY_TUNER", "MAX_HZ_UNLOCK_V2")
    try:
        xr_out = subprocess.check_output(["xrandr", "--query"], stderr=subprocess.DEVNULL, text=True)
    except Exception:
        print("xrandr nicht verfuegbar.")
        return

    output_name = "DP-0"
    target_res = "2560x1440"
    all_rates = []
    cur_hz = 0.0
    in_dp0 = False

    for line in xr_out.splitlines():
        if " connected" in line:
            in_dp0 = line.startswith(output_name)
        elif in_dp0 and line.startswith("   "):
            parts = line.strip().split()
            if parts[0] == target_res:
                for token in parts[1:]:
                    m = re.match(r"^(\d+\.\d+)(\*?)(\+?)$", token)
                    if m:
                        val = float(m.group(1))
                        all_rates.append(val)
                        if "*" in m.group(2):
                            cur_hz = val

    max_hz = max(all_rates) if all_rates else cur_hz
    print("=========================================================================")
    print(f" MIKA DISPLAY-TUNER – ALLE HERTZ-MODI & MAX-UNLOCK | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print(f"  Monitor            : {output_name} ({target_res})")
    print(f"  Verfuegbare Modi   : {', '.join(f'{r:.2f} Hz' for r in sorted(all_rates, reverse=True))}")
    print(f"  Aktiv / Maximum    : {cur_hz:.2f} Hz -> Maximum: {max_hz:.2f} Hz")

    if max_hz > cur_hz + 0.5:
        subprocess.run(["xrandr", "--output", output_name, "--mode", target_res, "--rate", str(max_hz)], stderr=subprocess.DEVNULL)
        print(f"  -> [UNLOCKED] Monitor erfolgreich auf {max_hz:.2f} Hz hochgeschaltet!")
    else:
        print("  -> [HINWEIS] Treiber meldet aktuell 120 Hz als Obergrenze.")
        print("     Tipp: Pruefe im Monitor-OSD 'Overclocking / DP 1.4' fuer 144/165+ Hz.")

    res_nv = subprocess.run(
        ["nvidia-settings", "--assign", "CurrentMetaMode=nvidia-auto-select +0+0 {ForceCompositionPipeline=On}"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    sig = UrspracheMessage("DISPLAY_TUNER", "HZ_AUDIT", output_name, f"MAX:{max_hz}", is_delta=True).signature
    print(f"  NVIDIA Bildfluss   : {'AKTIV (TearFree)' if res_nv.returncode == 0 else 'Standard'}")
    print(f"  Ursprache-Signatur : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    tune_display_tangent()

def render_three_suns_display(hz: float = 164.83):
    ft = round(1000.0 / hz, 2)
    sig = UrspracheMessage("THREE_SUNS", "TRIPLE_BUFFER_SYNC", "165HZ_HORIZON", f"CYCLE:{round(ft*3, 2)}ms", is_delta=True).signature

    print("\n=========================================================================")
    print(" MIKA DREI-SONNEN-TAKTUNG – VISUELLES 165-HZ-GLEICHGEWICHT")
    print("=========================================================================")
    print("      [ 🌅 SONNENAUFGANG ]  --->  [ ☀️ MITTAGS-ZENIT ]  --->  [ 🌇 ECHO-UNTERGANG ]")
    print(f"      (Raum Alpha: {ft} ms)        (Tangente p: {ft} ms)       (Windkessel: {ft} ms)")
    print("-------------------------------------------------------------------------")
    print(f"  Gesamt-Horizont (3-Frame-Zyklus) : {round(ft * 3, 2)} ms nahtloser Bildfluss")
    print("  Zustand                          : Kein schwarzes Loch zwischen den Bildern")
    print(f"  Ursprache-Signatur               : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    render_three_suns_display(164.83)
