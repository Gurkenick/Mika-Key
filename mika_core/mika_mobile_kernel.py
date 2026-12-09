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

    def _compute_self_dna(self) -> str:
        # Zellschutz: Berechnet Fingerabdruck des eigenen Kernel-Codes
        try:
            with open(__file__, "rb") as f:
                return hashlib.sha256(f.read()).hexdigest()[:12]
        except Exception:
            return "MOBILE_DNA_OK"

    def read_hardware_sensors(self) -> dict:
        # Echte A52s Akku- & Waermesensoren auslesen
        try:
            out = subprocess.check_output(["termux-battery-status"], timeout=3)
            data = json.loads(out.decode())
            return {
                "level": float(data.get("percentage", 80.0)),
                "temp": float(data.get("temperature", 30.0)),
                "status": data.get("status", "DISCHARGING"),
                "current_ma": abs(float(data.get("current", 350.0)))
            }
        except Exception:
            try:
                lvl = float(open("/sys/class/power_supply/battery/capacity").read().strip())
                temp = float(open("/sys/class/power_supply/battery/temp").read().strip()) / 10.0
                return {"level": lvl, "temp": temp, "status": "ACTIVE", "current_ma": 320.0}
            except Exception:
                return {"level": 75.0, "temp": 31.0, "status": "SIMULATED", "current_ma": 300.0}

    def compute_local_tangent(self, sensors: dict) -> dict:
        # Autonome Tangenten-Entscheidung direkt auf dem A52s
        lvl = sensors["level"]
        temp = sensors["temp"]

        if temp >= 39.0:
            profile = "THERMAL_SHIELD (60Hz + Sync-Pause)"
            target_draw = 180.0
        elif lvl <= 25.0:
            profile = "DEEP_TANGENT_ECO (60Hz + LTE-Mode)"
            target_draw = 210.0
        elif lvl <= 50.0:
            profile = "BALANCED_TANGENT (Adaptive Hz)"
            target_draw = 290.0
        else:
            profile = "FULL_HARMONY (120Hz AMOLED frei)"
            target_draw = 420.0

        return {"profile": profile, "target_ma": target_draw}

    def sync_with_pc_anchor(self, sensors: dict, tangent: dict) -> str:
        drain = round(sensors["current_ma"] / 100.0, 2)
        url = f"{ANCHOR_URL}?lvl={sensors['level']}&temp={sensors['temp']}&drain={drain}"
        try:
            res = urllib.request.urlopen(url, timeout=3).read().decode()
            data = json.loads(res)
            pkt = data.get("ursprache_packet", {})
            return f"PC-ANKER SYNC OK [Sig:{pkt.get('sig', 'N/A')}]"
        except Exception:
            return "AUTONOM-MODUS (Lokal aktiv, warte auf PC-WLAN)"

    def run_parallel_loop(self, interval_sec=30):
        print("=================================================================")
        print(f"   {self.node_id} GESTARTET (PARALLEL-MODUS)                  ")
        print(f"   Zellschutz-DNA: [{self.dna}] | Intervall: {interval_sec}s       ")
        print("   Beenden mit Strg+C (Zentraler Kill-Switch)                    ")
        print("=================================================================\n")

        try:
            while self.active:
                # 1. Zellschutz-Check vor jedem Takt
                if self._compute_self_dna() != self.dna:
                    print("[APOPTOSE] DNA-Mutation auf dem Handy erkannt! Kernel stoppt sofort.")
                    break

                self.tick += 1
                sensors = self.read_hardware_sensors()
                tangent = self.compute_local_tangent(sensors)
                sync_state = self.sync_with_pc_anchor(sensors, tangent)

                print(f"[TAKT {self.tick:03d}] Akku: {sensors['level']:>4.0f}% | Temp: {sensors['temp']:>4.1f}C | {tangent['profile']}")
                print(f"           -> {sync_state}\n")
                time.sleep(interval_sec)
        except KeyboardInterrupt:
            print("\n[KILL-SWITCH] Paralleler Mobile-Kernel sauber beendet.")

if __name__ == "__main__":
    kernel = MobileMikaKernel()
    kernel.run_parallel_loop(interval_sec=30)
