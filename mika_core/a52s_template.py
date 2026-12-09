import urllib.request
import json
import time
import subprocess

ANCHOR_URL = "http://__HOST_IP__:8765/pulse"

def get_a52s_battery():
    try:
        out = subprocess.check_output(["termux-battery-status"], timeout=3)
        data = json.loads(out.decode())
        return data.get("percentage", 80), data.get("temperature", 30.0), data.get("current", 0)
    except Exception:
        try:
            lvl = int(open("/sys/class/power_supply/battery/capacity").read().strip())
            temp = int(open("/sys/class/power_supply/battery/temp").read().strip()) / 10.0
            return lvl, temp, 3.0
        except Exception:
            return 75.0, 31.0, 3.5

print("=== MIKA ANKER-CLIENT: SAMSUNG GALAXY A52s 5G ===")
print(f"Verbunden mit PC-Anker: {ANCHOR_URL} (Beenden mit Strg+C)")

last_lvl = None
while True:
    lvl, temp, curr = get_a52s_battery()
    if lvl != last_lvl or temp > 38.0:
        drain = round(abs(curr) / 1000.0, 2) if isinstance(curr, (int, float)) and abs(curr) > 10 else 3.5
        url = f"{ANCHOR_URL}?lvl={lvl}&temp={temp}&drain={drain}"
        try:
            res = urllib.request.urlopen(url, timeout=4).read().decode()
            data = json.loads(res)
            pkt = data.get("ursprache_packet", {})
            print(f"[IMPULS GESENDET] Akku: {lvl}% | Temp: {temp}C -> Anker-Antwort: {pkt.get('action')}")
            last_lvl = lvl
        except Exception as e:
            print(f"[WARTE AUF ANKER] {e}")
    time.sleep(60)
