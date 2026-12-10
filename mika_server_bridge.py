import socket
import threading
import time
import json
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_core.windkessel_buffer import MikaWindkesselBuffer

HOST = "127.0.0.1"
PORT = 9944

class MikaServerNode:
    """Empfaengt 1-Bit-Delta-Impulse & Tangenten-Bloecke auf Server-Seite."""
    def __init__(self, host: str = HOST, port: int = PORT):
        self.host = host
        self.port = port
        self.dna = CellCheckpointGuard().register_dna("MIKA_SERVER_NODE", "TANGENT_NET_V1")
        self.running = True
        self.received_deltas = 0
        self.received_blocks = 0

    def start_background(self):
        t = threading.Thread(target=self._serve, daemon=True)
        t.start()
        time.sleep(0.15)

    def _serve(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            srv.bind((self.host, self.port))
            srv.listen(5)
            srv.settimeout(0.5)
            while self.running:
                try:
                    conn, _ = srv.accept()
                except socket.timeout:
                    continue
                with conn:
                    data = conn.recv(4096).decode("utf-8")
                    if not data:
                        continue
                    pkt = json.loads(data)
                    if pkt.get("type") == "KILL_SWITCH":
                        self.running = False
                        conn.sendall(b'{"status":"KILL_SWITCH_ACK"}')
                    elif pkt.get("type") == "1BIT_DELTA":
                        self.received_deltas += 1
                        conn.sendall(b'{"status":"OK_BIT=0"}')
                    else:
                        self.received_blocks += 1
                        ack_sig = UrspracheMessage("SERVER_NODE", "BLOCK_SYNCED", "CLIENT", pkt.get("sig", ""), is_delta=True).signature
                        conn.sendall(json.dumps({"status": "SYNCED", "server_sig": ack_sig}).encode("utf-8"))

class MikaClientBridge:
    """Sendet nur bei echter Aenderung Nutzdaten, sonst ultraleichte 1-Bit-Delta-Signale."""
    def __init__(self, host: str = HOST, port: int = PORT):
        self.host = host
        self.port = port
        self.wk = MikaWindkesselBuffer(compliance=0.80, resistance=0.15, target_flow=30.0)
        self.last_payload_hash = ""

    def send_pulse(self, state_payload: str) -> dict:
        if state_payload == self.last_payload_hash:
            msg = {"type": "1BIT_DELTA", "bit": 0}
        else:
            self.last_payload_hash = state_payload
            sig = UrspracheMessage("CLIENT_BRIDGE", "DATA_SYNC", "SERVER", state_payload, is_delta=True).signature
            msg = {"type": "DATA_BLOCK", "payload": state_payload, "sig": sig}

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cli:
            cli.connect((self.host, self.port))
            cli.sendall(json.dumps(msg).encode("utf-8"))
            reply = json.loads(cli.recv(4096).decode("utf-8"))
        return {"sent_type": msg["type"], "reply": reply}

    def trigger_remote_kill_switch(self) -> str:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cli:
            cli.connect((self.host, self.port))
            cli.sendall(b'{"type":"KILL_SWITCH"}')
            return cli.recv(4096).decode("utf-8")

def run_server_bridge_demo():
    server = MikaServerNode()
    server.start_background()
    client = MikaClientBridge()

    print("=========================================================================")
    print(f" 🌐 MIKA SERVER-VERBINDUNGSMODELL (1-BIT-DELTA & TANGENTEN-SYNC) | [{server.dna[:8]}]")
    print("=========================================================================")

    # Simuliere 6 System-Zustaende (4 davon unveraendert -> 1-Bit-Delta-Kurzschluss!)
    states = [
        "GPU:200W|HZ:165|KERN:RUHIG",
        "GPU:200W|HZ:165|KERN:RUHIG",
        "GPU:200W|HZ:165|KERN:RUHIG",
        "VAULT_SPLIT_KEY_PART_B_SYNC",
        "VAULT_SPLIT_KEY_PART_B_SYNC",
        "PHAGE_IMMUNE_SIGNATURE_UPDATE"
    ]

    t0 = time.perf_counter()
    for idx, st in enumerate(states, 1):
        res = client.send_pulse(st)
        print(f"  Takt {idx}/6 | Mode: {res['sent_type']:<10} -> Server-Antwort: {res['reply']}")
    dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    ack = client.trigger_remote_kill_switch()
    print("-------------------------------------------------------------------------")
    print(f"  Bilanz : {server.received_blocks} Daten-Bloecke | {server.received_deltas} ultraleichte 1-Bit-Deltas ({dt_ms} ms)")
    print(f"  Kill-Switch : {ack} -> Verbindung sauber & rueckstandsfrei beendet.")
    print("=========================================================================")

if __name__ == "__main__":
    run_server_bridge_demo()
