import os
import math
import time
import socket
import subprocess
from mika_core.ursprache import UrspracheMessage
from mika_router_guard import scan_lan_neighbors, check_gateway_pulse

try:
    from mika_wave_memory import WaveMemory
except ImportError:
    WaveMemory = None

try:
    from mika_seti_echolot import SetiEcholot
except ImportError:
    SetiEcholot = None

def get_wifi_waves() -> list[dict]:
    waves = []
    try:
        out = subprocess.check_output(["nmcli", "-t", "-f", "SSID,SIGNAL,FREQ,BSSID", "dev", "wifi"], stderr=subprocess.DEVNULL).decode()
        for line in out.strip().splitlines():
            parts = line.split(":")
            if len(parts) >= 3:
                ssid = parts[0] or "<Verdecktes Netz>"
                sig = int(parts[1]) if parts[1].isdigit() else 50
                freq = parts[2]
                waves.append({"name": ssid, "signal": sig, "freq": freq, "type": "WLAN-Welle"})
    except Exception:
        pass
    return waves

def get_socket_waves() -> list[dict]:
    waves = []
    try:
        out = subprocess.check_output(["ss", "-tun"], stderr=subprocess.DEVNULL).decode()
        for line in out.strip().splitlines()[1:]:
            cols = line.split()
            if len(cols) >= 5:
                proto = cols[0]
                state = cols[1]
                peer = cols[4]
                waves.append({"name": peer, "signal": 85 if state == "ESTAB" else 40, "freq": proto.upper(), "type": "Socket-Echo"})
    except Exception:
        pass
    return waves

def render_echolot_radar(targets: list[dict], width: int = 56, height: int = 22):
    grid = [[" " for _ in range(width)] for _ in range(height)]
    cx, cy = width // 2, height // 2

    # Radar-Ringe & Fadenkreuz zeichnen
    for y in range(height):
        for x in range(width):
            dx = (x - cx) / 2.1
            dy = y - cy
            dist = math.sqrt(dx * dx + dy * dy)
            if abs(dist - 4.0) < 0.35 or abs(dist - 8.5) < 0.35:
                grid[y][x] = "·"
            if x == cx or y == cy:
                grid[y][x] = "+" if (x == cx and y == cy) else ("|" if x == cx else "-")

    grid[cy][cx] = "◉"  # MIKA Kern

    # Wellen & Echos anhand Signalstärke (Distanz) und Hash (Winkel) platzieren
    for idx, t in enumerate(targets[:24]):
        sig = max(10, min(100, t["signal"]))
        radius = ((100 - sig) / 100.0) * 8.5 + 1.2
        angle = (sum(ord(c) for c in t["name"]) + idx * 47) % 360
        rad = math.radians(angle)
        px = int(cx + math.cos(rad) * radius * 2.1)
        py = int(cy + math.sin(rad) * radius)
        if 0 <= px < width and 0 <= py < height:
            marker = "W" if t["type"] == "WLAN-Welle" else ("L" if t["type"] == "LAN-Knoten" else "S")
            grid[py][px] = marker

    print("\n".join("  " + "".join(row) for row in grid))

def run_wave_echolot_test():
    t0 = time.perf_counter()
    gw_ip, gw_ms = check_gateway_pulse()
    lan_nodes = scan_lan_neighbors()
    wifi_waves = get_wifi_waves()
    socket_waves = get_socket_waves()

    all_waves = []
    for node in lan_nodes:
        all_waves.append({"name": str(node), "signal": 92, "freq": "ARP/LAN", "type": "LAN-Knoten"})
    all_waves.extend(wifi_waves)
    all_waves.extend(socket_waves[:12])

    # 16-Byte Wellen-Kompression berechnen
    wave_vector = [w["signal"] for w in all_waves[:16]]
    while len(wave_vector) < 16:
        wave_vector.append(0)
    wave_16b = bytes([min(255, max(0, v)) for v in wave_vector]).hex()

    msg = UrspracheMessage(sender="ECHOLOT_MAP", intent="WAVE_SCAN", payload={"count": len(all_waves), "hex": wave_16b})
    dt_ms = (time.perf_counter() - t0) * 1000.0

    print("=" * 75)
    print(f" 📡 MIKA ALL-WELLEN ECHOLOT-KARTE & SPEKTRAL-RADAR | [{msg.signature[:8]}]")
    print("=" * 75)
    print(f"  Zentrum (MIKA ◉)     : Gateway {gw_ip} ({gw_ms:.2f} ms)")
    print(f"  Erfasste Wellen      : {len(all_waves)} Gesamt ({len(wifi_waves)} WLAN | {len(lan_nodes)} LAN | {len(socket_waves)} Sockets)")
    print(f"  16-Byte Wellen-Kern  : {wave_16b}")
    print("-" * 75)
    render_echolot_radar(all_waves)
    print("-" * 75)
    print("  Legende: [◉] MIKA-Kern | [W] WLAN-Funkwelle | [L] LAN-Knoten | [S] Socket-Echo")
    print("-" * 75)
    for w in all_waves[:10]:
        print(f"  • [{w['type']:<11}] {w['name']:<28} | Pegel: {w['signal']:>3}% | Band: {w['freq']}")
    print("-" * 75)
    print(f"  Scan-Dauer & Siegel  : {dt_ms:.1f} ms | Ursprache-Signatur: [{msg.signature[:10]}]")
    print("=" * 75)

if __name__ == "__main__":
    run_wave_echolot_test()
