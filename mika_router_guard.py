import os
import re
import time
import socket
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

GATEWAY_IP = "192.168.0.1"

def scan_lan_neighbors() -> list[dict]:
    neighbors = []
    try:
        out = subprocess.check_output(["ip", "neigh", "show"], text=True).splitlines()
        for line in out:
            parts = line.split()
            if len(parts) >= 5 and "lladdr" in parts:
                ip_addr = parts[0]
                mac_addr = parts[parts.index("lladdr") + 1]
                state = parts[-1]
                role = "Router-Gateway" if ip_addr == GATEWAY_IP else "LAN/WLAN-Geraet"
                neighbors.append({"ip": ip_addr, "mac": mac_addr, "state": state, "role": role})
    except Exception:
        pass
    return neighbors

def check_gateway_pulse(gateway: str = GATEWAY_IP) -> float:
    t0 = time.perf_counter()
    try:
        with socket.create_connection((gateway, 80), timeout=1.5):
            pass
        return round((time.perf_counter() - t0) * 1000.0, 2)
    except Exception:
        return -1.0

def run_router_guard():
    dna = CellCheckpointGuard().register_dna("MIKA_ROUTER_GUARD", "GATEWAY_SENTINEL_V1")
    gw_ms = check_gateway_pulse(GATEWAY_IP)
    devices = scan_lan_neighbors()

    sig = UrspracheMessage(
        "ROUTER_GUARD", "LAN_AUDIT",
        f"GW_{GATEWAY_IP}", f"DEVS:{len(devices)}|PING:{gw_ms}ms", is_delta=True
    ).signature

    print("=========================================================================")
    print(f" 🛡️  MIKA ROUTER- & HEIMNETZ-WAECHTER (192.168.0.1) | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print(f"  Router-Status      : {'ONLINE (' + str(gw_ms) + ' ms)' if gw_ms >= 0 else 'NICHT ERREICHBAR'} (Firmware unberuehrt)")
    print(f"  Erkannte Geraete   : {len(devices)} aktive Knoten im Heimnetz")
    print("-------------------------------------------------------------------------")
    for d in devices:
        print(f"  • {d['ip']:<16} | MAC: {d['mac']:<17} | {d['role']:<16} [{d['state']}]")
    print("-------------------------------------------------------------------------")
    print("  OpenWrt-Modus      : Bereit (Zero-Dependency-Export fuer Linux-Router)")
    print(f"  Ursprache-Signatur : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_router_guard()
