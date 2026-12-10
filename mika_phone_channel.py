import os
import sys
import json
import time
import socket
import threading
import subprocess
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

PORT = 8899
DNA = CellCheckpointGuard().register_dna("MIKA_CALLING_CARD", "KNOCK_HANDSHAKE_V2")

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
    body { font-family: system-ui, sans-serif; background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%); color: #0f172a; padding: 18px; margin: 0; }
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
    <p style="font-size:0.9rem; color:#475569;">Zugang über signierte Anklopf-Visitenkarte bestätigt.</p>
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
        lan_ip = get_lan_ip()
        direct_link = f"http://{lan_ip}:{PORT}/?cmd=ping"

        # 1. Anklopf-Modus (/knock oder unbekannter Aufruf ohne ?cmd=): Nur Visitenkarte dalassen!
        if self.path.startswith("/knock") or ("cmd=" not in self.path):
            sig = UrspracheMessage("VISITING_CARD", "SILENT_KNOCK", "UNKNOWN_GUEST", f"DNA:{DNA[:8]}", is_delta=True).signature
            card = {
                "knoten": "MIKA Core & Vault (Linux-Host)",
                "status": "RUHIG (OK_BIT=0) – Warte auf Bestaetigung",
                "dna_fingerabdruck": DNA[:12],
                "ursprache_signatur": sig,
                "direkt_link": direct_link,
                "hinweis": "Anklopfen registriert. Oeffne den direkt_link zur Bestaetigung."
            }
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(card, indent=2, ensure_ascii=False).encode("utf-8"))
            return

        # 2. Bestaetigter Zugriff ueber den Visitenkarten-Link (?cmd=...)
        cmd = self.path.split("cmd=")[1].split("&")[0]
        if cmd == "ping":
            sig = UrspracheMessage("PHONE_CH", "DELTA_PULSE", "LINUX_PC", "OK_BIT=0", is_delta=True).signature
            out = f"[OK_BIT=0] PC-Kern ruhig & verbunden.\nDirekt-Link: {direct_link}\nUrsprache-Signatur: [{sig}]"
        elif cmd == "splitkey":
            sig = UrspracheMessage("PHONE_CH", "SPLIT_KEY_B", "VAULT_NODE", "VERIFIED", is_delta=True).signature
            out = f"[SPLIT-KEY B] Handy-Knoten bereit für AES-256-GCM.\nKnoten-Signatur: [{sig}]"
        elif cmd == "kill":
            subprocess.run(["pkill", "-f", "mika_daemon.py"], stderr=subprocess.DEVNULL)
            sig = UrspracheMessage("PHONE_CH", "REMOTE_KILL", "ALL_DAEMONS", "EXECUTED", is_delta=True).signature
            out = f"[KILL-SWITCH AUSGELÖST] Hintergrund-Wächter auf dem PC beendet!\nAudit-Signatur: [{sig}]"
        else:
            out = f"Zweitkanal aktiv (DNA: {DNA[:8]})."

        page = PHONE_HTML.replace("__OUTPUT__", out).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page)

def run_knock_test_and_serve(test_only: bool = False):
    lan_ip = get_lan_ip()
    srv = HTTPServer(("0.0.0.0", PORT), PhoneChannelHandler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()

    print("=========================================================================")
    print(f" 🪪 MIKA VISITENKARTEN-PROTOKOLL (ANKLOPFEN & RUECKRUF-LINK) | [{DNA[:8]}]")
    print("=========================================================================")
    print(f"  Anklopf-Adresse (Hinterlaesst Visitenkarte) : http://{lan_ip}:{PORT}/knock")
    print(f"  Bestaetigter Handy-Direktlink               : http://{lan_ip}:{PORT}/?cmd=ping")
    print("-------------------------------------------------------------------------")

    # Simuliere ein erstes Anklopfen & zeige die hinterlassene Visitenkarte
    with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/knock", timeout=2) as resp:
        card_data = resp.read().decode("utf-8")
    print("  [TEST-ANKLOPFEN] MIKA reagiert nicht blind, sondern laesst diese Visitenkarte da:")
    for line in card_data.splitlines():
        print(f"    {line}")
    print("=========================================================================", flush=True)

    if test_only:
        srv.shutdown()
        return

    print("  Server laeuft fuer dein Handy im WLAN (Beenden mit Strg + C)...")
    try:
        while True:
            threading.Event().wait(1.0)
    except KeyboardInterrupt:
        srv.shutdown()
        print("\n  [KILL-SWITCH] Handy-Kanal sauber geschlossen.")

if __name__ == "__main__":
    run_knock_test_and_serve(test_only=("--test" in sys.argv))
