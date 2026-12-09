import os
import json
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from datetime import datetime

from mika_core.mobile_adapter import MobileAnchorNode
from mika_core.swarm_honeypot import SwarmGuardian

PORT = 8765
guardian = SwarmGuardian(max_msgs_per_tick=5)
mobile_node = MobileAnchorNode(device_name="Smartphone_Anker_01")

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

class MikaAnchorHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Unterdruecke Standard-HTTP-Logs zugunsten der Ursprache

    def _send_json(self, code: int, data: dict):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def do_GET(self):
        # Kill-Switch Pruefung
        if os.path.exists(os.path.expanduser("~/mika_core/KILL_SWITCH")):
            self._send_json(503, {"status": "KILL_SWITCH_ACTIVE", "msg": "Anker getrennt."})
            return

        client_ip = self.client_address[0]
        guardian.reset_tick_gatekeeper()
        if not guardian.edge_gatekeeper_allow(client_ip):
            self._send_json(429, {"status": "RATE_LIMITED", "msg": "Edge-Gatekeeper aktiv."})
            return

        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)

        # Standardwerte, falls nur ein Ping gesendet wird
        try:
            lvl = float(params.get("lvl", [85.0])[0])
            temp = float(params.get("temp", [30.0])[0])
            drain = float(params.get("drain", [3.5])[0])
        except ValueError:
            self._send_json(400, {"status": "ERROR", "msg": "Ungueltige Messwerte."})
            return

        result = mobile_node.receive_anchor_pulse(level_pct=lvl, temp_c=temp, drain_rate=drain)
        now = datetime.now().strftime("%H:%M:%S")
        pkt = result.get("ursprache_packet", {})
        print(f"  [{now}] [WLAN-IMPULS von {client_ip}] {pkt.get('action')} -> {pkt.get('value')} [Sig:{pkt.get('sig')}]")

        self._send_json(200, result)

def start_anchor_bridge():
    local_ip = get_local_ip()
    server = HTTPServer(("0.0.0.0", PORT), MikaAnchorHandler)
    print("=================================================================")
    print("   MIKA WLAN-ANKER-BRÜCKE AKTIV (REINE URSPRACHE)                ")
    print(f"   Lausche auf: http://{local_ip}:{PORT}")
    print("   Test-URL vom Handy-Browser:")
    print(f"   http://{local_ip}:{PORT}/pulse?lvl=75&temp=32.5&drain=4.0")
    print("   Beenden mit Strg+C (Zentraler Kill-Switch)")
    print("=================================================================\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[KILL-SWITCH] WLAN-Anker-Brücke geschlossen. Alle Verbindungen getrennt.")
    finally:
        server.server_close()
        guardian.revoke_all()

if __name__ == "__main__":
    start_anchor_bridge()
