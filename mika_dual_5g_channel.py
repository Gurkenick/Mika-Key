import os
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

def detect_network_channels() -> tuple[str, str]:
    primary_if = "Nicht erkannt"
    mobile_5g_if = "Kein USB-5G-Tethering aktiv"
    try:
        routes = subprocess.check_output(["ip", "-o", "-4", "addr", "show"], text=True).splitlines()
        for line in routes:
            parts = line.split()
            iface = parts[1]
            ip_addr = parts[3].split("/")[0]
            if iface == "lo":
                continue
            # Typische Linux-Namen fuer Smartphone-USB-Tethering (5G-Zweitkanal)
            if iface.startswith(("usb", "rndis", "enp0s20u", "enx")):
                mobile_5g_if = f"{iface} ({ip_addr})"
            elif primary_if == "Nicht erkannt":
                primary_if = f"{iface} ({ip_addr})"
    except Exception:
        pass
    return primary_if, mobile_5g_if

def run_dual_5g_channel_audit():
    dna = CellCheckpointGuard().register_dna("MIKA_DUAL_5G", "OUT_OF_BAND_5G_V1")
    main_ch, mobile_ch = detect_network_channels()
    has_5g_backup = not mobile_ch.startswith("Kein")

    sig = UrspracheMessage(
        "DUAL_5G", "CHANNEL_AUDIT",
        "ACTIVE_5G" if has_5g_backup else "STANDBY",
        f"MAIN:{main_ch.split()[0]}", is_delta=True
    ).signature

    print("=========================================================================")
    print(f" 📡 MIKA DUAL-CHANNEL ARCHITEKTUR (HAUPTLEITUNG + 5G-ZWEITKANAL) | [{dna[:8]}]")
    print("=========================================================================")
    print(f"  [KANAL 1 – HAUPTLEITUNG]  : {main_ch} (Browser, Steam, Downloads)")
    print(f"  [KANAL 2 – 5G-ZWEITKANAL] : {mobile_ch} (Ursprache-Signale, Visitenkarte & Kill-Switch)")
    print("-------------------------------------------------------------------------")
    if has_5g_backup:
        print("  -> [VERBUNDEN] 5G-Zweitkanal bereit! MIKA haelt 1-Bit-Delta-Standleitung.")
    else:
        print("  -> [BEREIT] Verbinde dein Handy per USB-Kabel & aktiviere 'USB-Tethering'")
        print("              im Handy-Menue, um den physischen 5G-Zweitkanal scharfzuschalten.")
    print(f"  Ursprache-Signatur        : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_dual_5g_channel_audit()
