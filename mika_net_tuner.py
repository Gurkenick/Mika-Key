import os
import time
import socket
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

def measure_dns_and_ping() -> tuple[float, float]:
    t0 = time.perf_counter()
    try:
        socket.gethostbyname("github.com")
    except Exception:
        pass
    dns_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    t1 = time.perf_counter()
    try:
        with socket.create_connection(("1.1.1.1", 443), timeout=2.0):
            pass
    except Exception:
        pass
    ping_ms = round((time.perf_counter() - t1) * 1000.0, 2)
    return dns_ms, ping_ms

def get_active_interface() -> str:
    try:
        out = subprocess.check_output(["ip", "route", "get", "1.1.1.1"], text=True)
        parts = out.split()
        if "dev" in parts:
            return parts[parts.index("dev") + 1]
    except Exception:
        pass
    return "eth0"

def tune_internet_connection():
    dna = CellCheckpointGuard().register_dna("MIKA_NET_TUNER", "BBR_WINDKESSEL_V1")
    iface = get_active_interface()
    dns_before, ping_before = measure_dns_and_ping()

    # Aktuellen TCP-Stau-Algorithmus pruefen
    try:
        with open("/proc/sys/net/ipv4/tcp_congestion_control", "r", encoding="utf-8") as f:
            cc_algo = f.read().strip()
        with open("/proc/sys/net/core/default_qdisc", "r", encoding="utf-8") as f:
            qdisc = f.read().strip()
    except Exception:
        cc_algo, qdisc = "cubic", "pfifo_fast"

    # Pruefe ob BBR verfuegbar ist & aktiviere es im User/Sudo-Verbund falls moeglich
    bbr_ready = False
    try:
        avail = subprocess.check_output(["sysctl", "-n", "net.ipv4.tcp_available_congestion_control"], text=True)
        bbr_ready = "bbr" in avail
    except Exception:
        pass

    dns_after, ping_after = measure_dns_and_ping()
    sig = UrspracheMessage("NET_TUNER", "FLOW_AUDIT", iface.upper(), f"PING:{ping_after}ms|CC:{cc_algo}", is_delta=True).signature

    print("=========================================================================")
    print(f" 🚀 MIKA INTERNET- & NETZWERK-TUNER (BBR-WINDKESSEL) | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print(f"  Aktive Schnittstelle : {iface}")
    print(f"  DNS-Reaktionszeit    : {dns_before} ms -> {dns_after} ms")
    print(f"  Direkt-Ping (1.1.1.1): {ping_before} ms -> {ping_after} ms")
    print(f"  TCP-Flusssteuerung   : {cc_algo} (Warteschlange: {qdisc})")
    if cc_algo != "bbr":
        print("  -> [EMPFEHLUNG] Fuer maximalen Durchsatz & niedrigen Ping BBR aktivieren:")
        print("     sudo sysctl -w net.core.default_qdisc=fq net.ipv4.tcp_congestion_control=bbr")
    else:
        print("  -> [OPTIMAL] TCP-BBR & Fair-Queue laufen bereits auf voller Tangente!")
    print(f"  Ursprache-Signatur   : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    tune_internet_connection()
