from mika_core.ursprache import UrspracheMessage
from mika_core.swarm_honeypot import SwarmGuardian
from mika_core.tangent_engine import TangentOptimizer
from mika_core.proton_adapter import ProtonBridge

class MikaConductor:
    def __init__(self):
        self.active = True  # ZENTRALER KILL-SWITCH
        self.guardian = SwarmGuardian()
        self.tangent = TangentOptimizer(baseline_val=150.0)
        self.proton = ProtonBridge()

    def kill_switch(self):
        print("\n[KILL-SWITCH AKTIVIERT] Entziehe dem System die Ursprache & bereinige Schattenräume...")
        self.active = False
        self.guardian.revoke_all()
        print("[SYSTEM-STATUS] Mika deaktiviert. Betriebssystem ist komplett entkoppelt.")

    def status_check(self):
        if not self.active:
            print("[INAKTIV] Mika ist abgeschaltet.")
            return

        print("=== MIKA CORE CONDUCTOR: AKTIV ===")
        # 1. Tangenten-Check
        alpha = [("IDLE", 150.0, 100.0), ("FPS60", 128.0, 98.0), ("UV_SAFE", 110.0, 97.0), ("SLEEP_PFX", 96.0, 95.0), ("EXTREME", 54.0, 42.0)]
        omega = [("LOAD", 150.0, 100.0), ("UNLIM", 185.0, 94.0), ("IO_FLOOD", 210.0, 88.0), ("SHADER", 255.0, 76.0), ("SPIKE", 340.0, 25.0)]
        t_res = self.tangent.compute_tangent(alpha, omega)
        print(f"  [TANGENTE] Korridor: {t_res['abs_min']}W - {t_res['abs_max']}W | Optimaler Berührungspunkt: {t_res['tangent_point']}W (-{t_res['net_savings']}W)")

        # 2. Tangenten-Scan am Patienten Enshrouded (AppID 1203620)
        scan = self.proton.tangent_scan_prefix("1203620")
        print(f"  [PROTON  ] Patient {scan.get('appid')} | Proton: {scan.get('proton_version')} | Hash: [{scan.get('tangent_hash')}] in {scan.get('scan_ms')} ms")

if __name__ == "__main__":
    mika = MikaConductor()
    try:
        mika.status_check()
    finally:
        mika.kill_switch()
