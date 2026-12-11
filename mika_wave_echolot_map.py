import os
import math
import time
import hashlib
import datetime
import subprocess
from mika_core.ursprache import UrspracheMessage
from mika_router_guard import scan_lan_neighbors, check_gateway_pulse

def sign_ursprache(sender: str, payload: dict) -> str:
    try:
        msg = UrspracheMessage(sender=sender, action="WAVE_SCAN", payload=payload)
        return getattr(msg, "signature", None) or msg.sign()
    except TypeError:
        try:
            msg = UrspracheMessage(sender, "WAVE_SCAN", payload)
            return getattr(msg, "signature", None) or msg.sign()
        except Exception:
            raw = f"{sender}:WAVE_SCAN:{payload}".encode("utf-8")
            return hashlib.sha256(raw).hexdigest()

def get_gateway_info() -> tuple[str, float]:
    gw_ip = "192.168.0.1"
    try:
        route = subprocess.check_output(["ip", "route", "show", "default"], stderr=subprocess.DEVNULL).decode()
        parts = route.split()
        if "via" in parts:
            gw_ip = parts[parts.index("via") + 1]
    except Exception:
        pass

    res = check_gateway_pulse()
    if isinstance(res, tuple):
        return str(res[0]), float(res[1])
    return gw_ip, float(res)

def get_wifi_waves() -> list[dict]:
    waves = []
    try:
        out = subprocess.check_output(["nmcli", "-t", "-f", "SSID,SIGNAL,FREQ", "dev", "wifi"], stderr=subprocess.DEVNULL).decode()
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
                waves.append({"name": peer, "signal": 85 if state == "ESTAB" else 42, "freq": proto.upper(), "type": "Socket-Echo"})
    except Exception:
        pass
    return waves

def get_env_and_cosmic_waves() -> list[dict]:
    waves = []
    try:
        with open("/proc/cpuinfo", "r") as f:
            for line in f:
                if "cpu MHz" in line:
                    mhz = float(line.split(":")[1].strip())
                    norm = min(100, max(20, int((mhz / 5000.0) * 100)))
                    waves.append({"name": f"CPU-Takt ({mhz:.0f} MHz)", "signal": norm, "freq": f"{mhz:.0f}MHz", "type": "System-Welle"})
                    break
    except Exception:
        pass

    now = datetime.datetime.now()
    day_frac = (now.hour * 3600 + now.minute * 60 + now.second) / 86400.0
    solar_wave = int((math.sin(day_frac * 2 * math.pi - math.pi / 2) + 1) * 50)
    waves.append({"name": "Solar-Tageswelle", "signal": max(15, solar_wave), "freq": "11.57µHz", "type": "Kosmos-Welle"})
    return waves

def render_echolot_radar(targets: list[dict], width: int = 58, height: int = 22):
    grid = [[" " for _ in range(width)] for _ in range(height)]
    cx, cy = width // 2, height // 2

    for y in range(height):
        for x in range(width):
            dx = (x - cx) / 2.1
            dy = y - cy
            dist = math.sqrt(dx * dx + dy * dy)
            if abs(dist - 4.0) < 0.35 or abs(dist - 8.5) < 0.35:
                grid[y][x] = "·"
            if x == cx or y == cy:
                grid[y][x] = "+" if (x == cx and y == cy) else ("|" if x == cx else "-")

    grid[cy][cx] = "◉"

    marker_map = {
        "WLAN-Welle": "W",
        "LAN-Knoten": "L",
        "Socket-Echo": "S",
        "System-Welle": "T",
        "Kosmos-Welle": "K"
    }

    for idx, t in enumerate(targets[:28]):
        sig = max(10, min(100, t["signal"]))
        radius = ((100 - sig) / 100.0) * 8.5 + 1.2
        angle = (sum(ord(c) for c in t["name"]) + idx * 43) % 360
        rad = math.radians(angle)
        px = int(cx + math.cos(rad) * radius * 2.1)
        py = int(cy + math.sin(rad) * radius)
        if 0 <= px < width and 0 <= py < height:
            grid[py][px] = marker_map.get(t["type"], "*")

    print("\n".join("  " + "".join(row) for row in grid))

def run_wave_echolot_test():
    t0 = time.perf_counter()
    gw_ip, gw_ms = get_gateway_info()
    lan_nodes = scan_lan_neighbors()
    wifi_waves = get_wifi_waves()
    socket_waves = get_socket_waves()
    extra_waves = get_env_and_cosmic_waves()

    all_waves = []
    for node in lan_nodes:
        all_waves.append({"name": str(node), "signal": 92, "freq": "ARP/LAN", "type": "LAN-Knoten"})
    all_waves.extend(extra_waves)
    all_waves.extend(wifi_waves)
    all_waves.extend(socket_waves[:12])

    wave_vector = [w["signal"] for w in all_waves[:16]]
    while len(wave_vector) < 16:
        wave_vector.append(0)
    wave_16b = bytes([min(255, max(0, v)) for v in wave_vector]).hex()

    sig_hex = sign_ursprache("ECHOLOT_MAP", {"count": len(all_waves), "hex": wave_16b})
    dt_ms = (time.perf_counter() - t0) * 1000.0

    print("=" * 78)
    print(f" 📡 MIKA ALL-WELLEN ECHOLOT-KARTE & SPEKTRAL-RADAR | [{sig_hex[:8]}]")
    print("=" * 78)
    print(f"  Zentrum (MIKA ◉)     : Gateway {gw_ip} ({gw_ms:.2f} ms)")
    print(f"  Erfasste Wellen      : {len(all_waves)} Gesamt ({len(wifi_waves)} WLAN | {len(lan_nodes)} LAN | {len(socket_waves)} Sockets | {len(extra_waves)} System/Kosmos)")
    print(f"  16-Byte Wellen-Kern  : {wave_16b}")
    print("-" * 78)
    render_echolot_radar(all_waves)
    print("-" * 78)
    print("  Legende: [◉] MIKA | [W] WLAN | [L] LAN | [S] Socket | [T] Takt | [K] Kosmos")
    print("-" * 78)
    for w in all_waves[:12]:
        print(f"  • [{w['type']:<12}] {w['name']:<28} | Pegel: {w['signal']:>3}% | Band: {w['freq']}")
    print("-" * 78)
    print(f"  Scan-Dauer & Siegel  : {dt_ms:.1f} ms | Ursprache-Signatur: [{sig_hex[:10]}]")
    print("=" * 78)

if __name__ == "__main__":
    run_wave_echolot_test()
