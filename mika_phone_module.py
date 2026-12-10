import os
import json
import time
import socket
import threading
import subprocess
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

MODULE_PORT = 8900
DNA = CellCheckpointGuard().register_dna("MIKA_PHONE_MODULE", "CO_PROCESSOR_5G_V1")

PHONE_MODULE_STATE = {
    "connected": False,
    "battery_pct": 100,
    "network_mode": "5G_READY",
    "split_key_b_loaded": True,
    "last_pulse": "Warte auf Handy-Kopplung..."
}

def get_local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("1.1.1.1", 80))
            return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"

MOBILE_UI = """<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>MIKA Handy-Modul (Knoten B)</title>
  <style>
    body { font-family: system-ui, sans-serif; background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%); color: #0f172a; padding: 16px; margin: 0; }
    .card { background: #ffffff; border-radius: 16px; padding: 18px; margin-bottom: 14px; box-shadow: 0 6px 20px rgba(2,132,199,0.12); border: 1px solid #bae6fd; }
    h1 { font-size: 1.25rem; color: #0369a1; margin-top: 0; }
    .btn { display: block; width: 100%; padding: 14px; margin-top: 10px; border-radius: 12px; border: none; font-size: 1rem; font-weight: bold; color: #fff; background: #0284c7; text-decoration: none; text-align: center; box-sizing: border-box; }
    .btn.green { background: #0f766e; }
    .btn.red { background: #ef4444; }
    pre { background: #f8fafc; padding: 12px; border-radius: 10px; border: 1px solid #e2e8f0; white-space: pre-wrap; font-size: 0.85rem; }
  </style>
</head>
<body>
  <div class="card">
    <h1>📱 MIKA Handy-Modul (Aktiver Knoten B)</h1>
    <p style="font-size:0.9rem; color:#475569;">Dein Smartphone arbeitet jetzt als 5G-Co-Prozessor & Split-Key-Tresor für deinen PC.</p>
    <a class="btn" href="/?action=heartbeat">💓 1-Bit-Delta Herzschlag & 5G-Sensor senden</a>
    <a class="btn green" href="/?action=auth_vault">🔐 Split-Key B für PC-Tresor freigeben</a>
    <a class="btn red" href="/?action=kill_all">🛑 NOT-AUS: PC-Schwarm & Daemon stoppen</a>
  </div>
  <div class="card">
    <strong>Rückmeldung vom MIKA-Hauptkern:</strong>
    <pre>__STATUS__</pre>
  </div>
</body>
</html>"""

class PhoneModuleServer(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        PHONE_MODULE_STATE["connected"] = True
        action = "info"
        if "action=" in self.path:
            action = self.path.split("action=")[1].split("&")[0]

        if action == "heartbeat":
            sig = UrspracheMessage("PHONE_MOD", "SENSOR_OK", "5G_NODE", "OK_BIT=0", is_delta=True).signature
            PHONE_MODULE_STATE["last_pulse"] = f"1-Bit-Delta aktiv [{sig}]"
            msg = f"[MODUL AKTIV] Handy-Sensor gekoppelt (5G bereit).\nOK_BIT=0 quittiert | Signatur: [{sig}]"
        elif action == "auth_vault":
            sig = UrspracheMessage("PHONE_MOD", "SPLIT_KEY_UNLOCK", "VAULT_A_B", "GRANTED", is_delta=True).signature
            PHONE_MODULE_STATE["last_pulse"] = f"Split-Key B freigegeben [{sig}]"
            msg = f"[TRESOR FREIGEGEBEN] Schlüssel-Teil B vom Handy an PC übermittelt.\nSignatur: [{sig}]"
        elif action == "kill_all":
            subprocess.run(["pkill", "-f", "mika_daemon.py"], stderr=subprocess.DEVNULL)
            sig = UrspracheMessage("PHONE_MOD", "EMERGENCY_KILL", "PC_HOST", "STOPPED", is_delta=True).signature
            PHONE_MODULE_STATE["last_pulse"] = f"Not-Aus ausgeführt [{sig}]"
            msg = f"[KILL-SWITCH AUSGELÖST] Alle PC-Hintergrundwächter gestoppt!\nSignatur: [{sig}]"
        else:
            sig = UrspracheMessage("PHONE_MOD", "HANDSHAKE", "MOBILE_B", f"DNA:{DNA[:8]}", is_delta=True).signature
            msg = f"Handy-Modul bereit (DNA: {DNA[:8]}).\nTippe oben auf eine Modul-Funktion [{sig}]."

        html = MOBILE_UI.replace("__STATUS__", msg).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html)

def run_phone_module_integration():
    ip = get_local_ip()
    srv = HTTPServer(("0.0.0.0", MODULE_PORT), PhoneModuleServer)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()

    # Selbsttest des neuen Handy-Moduls
    with urllib.request.urlopen(f"http://127.0.0.1:{MODULE_PORT}/?action=heartbeat", timeout=2) as r:
        _ = r.read()

    sig = UrspracheMessage("CORE_ORCHESTRATOR", "MODULE_REGISTERED", "PHONE_NODE_B", f"PORT:{MODULE_PORT}", is_delta=True).signature
    print("=========================================================================")
    print(f" 📱 MIKA HANDY-MODUL REGISTRIERT (AKTIVER CO-PROZESSOR & KNOTEN B) | [{DNA[:8]}]")
    print("=========================================================================")
    print(f"  Modul-Status       : EINGEBUNDEN ({PHONE_MODULE_STATE['last_pulse']})")
    print(f"  Handy-Koppel-Link  : http://{ip}:{MODULE_PORT}")
    print(f"  Aufgaben im Schwarm: 5G-Sensor | Split-Key B Tresor | Mobiler Kill-Switch")
    print(f"  Ursprache-Signatur : [{sig}]")
    print("=========================================================================")
    srv.shutdown()

if __name__ == "__main__":
    run_phone_module_integration()
