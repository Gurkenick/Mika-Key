import os
import json
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from datetime import datetime

from mika_core.mobile_adapter import MobileAnchorNode
from mika_core.swarm_honeypot import SwarmGuardian

PORT = 8765
guardian = SwarmGuardian(max_msgs_per_tick=10)
mobile_node = MobileAnchorNode(device_name="Samsung_A52s_5G")

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def build_a52s_client_code(host_ip: str) -> str:
    tpl_path = os.path.join(os.path.dirname(__file__), "a52s_template.py")
    with open(tpl_path, "r", encoding="utf-8") as f:
        return f.read().replace("__HOST_IP__", host_ip)

class MikaAnchorHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, code: int, data: dict):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def do_GET(self):
        if os.path.exists(os.path.expanduser("~/mika_core/KILL_SWITCH")):
            self._send_json(503, {"status": "KILL_SWITCH_ACTIVE", "msg": "Anker getrennt."})
            return

        client_ip = self.client_address[0]
        guardian.reset_tick_gatekeeper()
        if not guardian.edge_gatekeeper_allow(client_ip):
            self._send_json(429, {"status": "RATE_LIMITED", "msg": "Edge-Gatekeeper aktiv."})
            return

        parsed = urlparse(self.path)

        if parsed.path == "/client":
            code = build_a52s_client_code(get_local_ip())
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(code.encode("utf-8"))
            print(f"  [ANKER-VERTEILUNG] Samsung A52s Client-Skript an {client_ip} ausgeliefert!")
            return

        params = parse_qs(parsed.query)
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
        print(f"  [{now}] [A52s IMPULS von {client_ip}] {pkt.get('action')} -> {pkt.get('value')} [Sig:{pkt.get('sig')}]")

        self._send_json(200, result)

def start_anchor_bridge():
    local_ip = get_local_ip()
    server = HTTPServer(("0.0.0.0", PORT), MikaAnchorHandler)
    print("=================================================================")
    print("   MIKA WLAN-ANKER-BRÜCKE (BEREIT FÜR SAMSUNG GALAXY A52s 5G)    ")
    print(f"   Lausche auf: http://{local_ip}:{PORT}")
    print(f"   Client-Code-Abruf: http://{local_ip}:{PORT}/client")
    print("=================================================================\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[KILL-SWITCH] WLAN-Anker-Brücke geschlossen.")
    finally:
        server.server_close()
        guardian.revoke_all()

if __name__ == "__main__":
    start_anchor_bridge()
