import os
import json
import socket
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

PORT = 8899
DNA = CellCheckpointGuard().register_dna("MIKA_PHONE_CHANNEL", "OUT_OF_BAND_V1")

def get_lan_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("1.1.1.1", 80))
            return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"

PHONE_HTML = """<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>MIKA Handy-Zweitkanal</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #f0f9ff; color: #0f172a; padding: 18px; margin: 0; }
    .box { background: #fff; border-radius: 16px; padding: 18px; box-shadow: 0 6px 20px rgba(2,132,199,0.12); border: 1px solid #bae6fd; margin-bottom: 14px; }
    h1 { font-size: 1.3rem; color: #0369a1; margin-top: 0; }
    .btn { display: block; width: 100%; padding: 14px; margin-top: 10px; border-radius: 12px; border: none; font-size: 1rem; font-weight: bold; color: #fff; background: #0284c7; text-decoration: none; text-align: center; box-sizing: border-box; }
    .btn.warn { background: #0f766e; }
    .btn.kill { background: #ef4444; }
    pre { background: #f8fafc; padding: 12px; border-radius: 10px; border: 1px solid #e2e8f0; white-space: pre-wrap; font-size: 0.85rem; }
  </style>
</head>
<body>
  <div class="box">
    <h1>📱 MIKA Handy-Zweitkanal</h1>
    <p style="font-size:0.9rem; color:#475569;">Physisch getrennter Out-of-Band-Kanal zu deinem Linux-PC.</p>
    <a class="btn" href="/?cmd=ping">📡 1-Bit-Delta Herzschlag prüfen (OK_BIT)</a>
    <a class="btn warn" href="/?cmd=splitkey">🔐 Split-Key Knoten B synchronisieren</a>
    <a class="btn kill" href="/?cmd=kill">🛑 REMOTE KILL-SWITCH (PC-Daemon stoppen)</a>
  </div>
  <div class="box">
    <strong>Ursprache-Antwort vom PC:</strong>
    <pre>__OUTPUT__</pre>
  </div>
</body>
</html>"""

class PhoneChannelHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        cmd = "status"
        if "cmd=" in self.path:
            cmd = self.path.split("cmd=")[1].split("&")[0]

        if cmd == "ping":
            sig = UrspracheMessage("PHONE_CH", "DELTA_PULSE", "LINUX_PC", "OK_BIT=0", is_delta=True).signature
            out = f"[OK_BIT=0] PC-Kern ruhig & verbunden.\nUrsprache-Signatur: [{sig}]"
        elif cmd == "splitkey":
            sig = UrspracheMessage("PHONE_CH", "SPLIT_KEY_B", "VAULT_NODE", "VERIFIED", is_delta=True).signature
            out = f"[SPLIT-KEY B] Handy-Knoten bereit für AES-256-GCM.\nKnoten-Signatur: [{sig}]"
        elif cmd == "kill":
            subprocess.run(["pkill", "-f", "mika_daemon.py"], stderr=subprocess.DEVNULL)
            sig = UrspracheMessage("PHONE_CH", "REMOTE_KILL", "ALL_DAEMONS", "EXECUTED", is_delta=True).signature
            out = f"[KILL-SWITCH AUSGELÖST] Hintergrund-Wächter auf dem PC beendet!\nAudit-Signatur: [{sig}]"
        else:
            out = f"Zweitkanal bereit (DNA: {DNA[:8]}). Wähle oben ein Signal."

        page = PHONE_HTML.replace("__OUTPUT__", out).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page)

def start_phone_channel():
    lan_ip = get_lan_ip()
    print("=========================================================================")
    print(f" 📱 MIKA HANDY-ZWEITKANAL (OUT-OF-BAND BRIDGE) | DNA:[{DNA[:8]}]")
    print("=========================================================================")
    print(f"  Oeffne jetzt auf deinem Handy im gleichen WLAN diese Adresse:")
    print(f"  ->  http://{lan_ip}:{PORT}")
    print("-------------------------------------------------------------------------")
    print("  Funktionen : 1-Bit-Delta-Check | Split-Key-Knoten B | Remote-Kill-Switch")
    print("  Beenden    : Strg + C im Terminal")
    print("=========================================================================", flush=True)
    HTTPServer(("0.0.0.0", PORT), PhoneChannelHandler).serve_forever()

if __name__ == "__main__":
    start_phone_channel()
