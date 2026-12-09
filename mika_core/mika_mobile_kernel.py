import os
import json
import time
import hashlib
import subprocess
import urllib.request

HOST_IP = "__HOST_IP__"
ANCHOR_URL = f"http://{HOST_IP}:8765/pulse"

class MobileMikaKernel:
    def __init__(self):
        self.node_id = "MIKA_KERNEL_A52S_5G"
        self.tick = 0
        self.dna = self._compute_self_dna()
        self.active = True
        self.current_hz = "AUTO"

    def _compute_self_dna(self) -> str:
        try:
            with open(__file__, "rb") as f:
                return hashlib.sha256(f.read()).hexdigest()[:12]
        except Exception:
            return "MOBILE_DNA_OK"

    def read_hardware_sensors(self) -> dict:
        try:
            out = subprocess.check_output(["termux-battery-status"], timeout=3)
            data = json.loads(out.decode())
            return {
                "level": float(data.get("percentage", 80.0)),
                "temp": float(data.get("temperature", 30.0)),
                "current_ma": abs(float(data.get("current", 350.0)))
            }
        except Exception:
            try:
                lvl = float(open("/sys/class/power_supply/battery/capacity").read().strip())
                temp = float(open("/sys/class/power_supply/battery/temp").read().strip()) / 10.0
                return {"level": lvl, "temp": temp, "current_ma": 320.0}
            except Exception:
                return {"level": 75.0, "temp": 31.0, "current_ma": 300.0}

    def apply_display_tangent(self, target_hz: int) -> str:
        # Schaltet die Bildwiederholrate des Samsung A52s über Android System-Settings
        mode_label = f"{target_hz}Hz"
        if self.current_hz == mode_label:
            return f"{mode_label} (Aktiv)"
        try:
            subprocess.run(
                ["settings", "put", "system", "peak_refresh_rate", f"{float(target_hz)}"],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            self.current_hz = mode_label
            return f"{mode_label} (Umgeschaltet!)"
        except Exception:
            self.current_hz = f"{mode_label}_EMPFOHLEN"
            return f"{mode_label} (Berechnet - ADB-Recht ausstehend)"

    def compute_and_enforce_tangent(self, sensors: dict) -> dict:
        lvl = sensors["level"]
        temp = sensors["temp"]

        if temp >= 38.5 or lvl <= 30.0:
            hz_status = self.apply_display_tangent(60)
            profile = f"SPAR-TANGENTE -> {hz_status}"
        else:
            hz_status = self.apply_display_tangent(120)
            profile = f"HARMONIE-TANGENTE -> {hz_status}"

        return {"profile": profile, "hz_mode": self.current_hz}

    def sync_with_pc_anchor(self, sensors: dict, tangent: dict) -> str:
        drain = round(sensors["current_ma"] / 100.0, 2)
        url = f"{ANCHOR_URL}?lvl={sensors['level']}&temp={sensors['temp']}&drain={drain}&hz={tangent['hz_mode']}"
        try:
            res = urllib.request.urlopen(url, timeout=3).read().decode()
            data = json.loads(res)
            pkt = data.get("ursprache_packet", {})
            return f"PC-ANKER SYNC OK [Sig:{pkt.get('sig', 'N/A')}]"
        except Exception:
            return "AUTONOM-MODUS (Lokal aktiv)"

    def run_parallel_loop(self, interval_sec=20):
        print(f"=== {self.node_id} (AKTIVE DISPLAY-TANGENTE) ===")
        print(f"DNA: [{self.dna}] | Intervall: {interval_sec}s | Beenden: Strg+C\n")
        try:
            while self.active:
                if self._compute_self_dna() != self.dna:
                    print("[APOPTOSE] DNA-Mutation erkannt! Sofort-Stopp.")
                    break
                self.tick += 1
                sensors = self.read_hardware_sensors()
                tangent = self.compute_and_enforce_tangent(sensors)
                sync_state = self.sync_with_pc_anchor(sensors, tangent)
                print(f"[TAKT {self.tick:03d}] Akku: {sensors['level']:>4.0f}% | Temp: {sensors['temp']:>4.1f}C | {tangent['profile']}")
                print(f"           -> {sync_state}\n")
                time.sleep(interval_sec)
        except KeyboardInterrupt:
            print("\n[KILL-SWITCH] Mobile-Kernel beendet.")

if __name__ == "__main__":
    kernel = MobileMikaKernel()
    kernel.run_parallel_loop(interval_sec=20)
