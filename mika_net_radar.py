import socket
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

COMMON_PORTS = {
    22: "SSH-Fernwartung",
    80: "HTTP-Webserver",
    443: "HTTPS-Webserver",
    3000: "Dev-Server",
    5000: "Python-API",
    8000: "Lokaler Web-Dienst",
    8080: "Proxy / Web-UI"
}

def scan_local_ports():
    open_ports = []
    for port, desc in COMMON_PORTS.items():
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.15)
            if s.connect_ex(("127.0.0.1", port)) == 0:
                open_ports.append((port, desc))
    return open_ports

def get_local_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "127.0.0.1 (Offline)"

def run_radar():
    dna = CellCheckpointGuard().register_dna("MIKA_NET_RADAR", "PORT_SHIELD_V1")
    local_ip = get_local_ip()
    open_ports = scan_local_ports()
    sig = UrspracheMessage("NET_RADAR", "PORT_AUDIT", local_ip, f"OPEN:{len(open_ports)}", is_delta=True).signature

    print("=========================================================================")
    print(f" MIKA NET-RADAR – NETZWERK- & PORT-UEBERWACHUNG | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print(f"  Lokale Knoten-IP  : {local_ip}")
    print(f"  Gepruefte Ports   : {len(COMMON_PORTS)} Standard-Dienste")
    if not open_ports:
        print("  Port-Status       : SAUBER (Keine offenen Standard-Ports gefunden)")
    else:
        for p, d in open_ports:
            print(f"  [!] OFFENER PORT  : {p:<5} -> {d}")
    print("-------------------------------------------------------------------------")
    print(f"  Ursprache-Audit   : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_radar()
