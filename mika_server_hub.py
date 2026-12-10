import os
import json
import time
import socket
import threading
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_server_bridge import derive_session_aes_key, encrypt_packet, decrypt_packet
from mika_dual_5g_channel import detect_network_channels

HUB_HOST = "0.0.0.0"
HUB_PORT = 9955

class MikaUnifiedServerHub:
    """Zentraler MIKA Server-Hub: Visitenkarten-Auth, AES-256-GCM Tunnel & Dual-Channel-Failover."""
    def __init__(self, secret: str):
        self.dna = CellCheckpointGuard().register_dna("MIKA_SERVER_HUB", "DUAL_AES_HUB_V1")
        self.aes = derive_session_aes_key(secret)
        self.running = True
        self.stats = {"cards_handed": 0, "deltas": 0, "blocks": 0, "rejected": 0}

    def start(self):
        t = threading.Thread(target=self._listen, daemon=True)
        t.start()
        time.sleep(0.15)

    def _listen(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            srv.bind((HUB_HOST, HUB_PORT))
            srv.listen(8)
            srv.settimeout(0.5)
            while self.running:
                try:
                    conn, addr = srv.accept()
                except socket.timeout:
                    continue
                with conn:
                    raw = conn.recv(8192)
                    if not raw:
                        continue
                    # 1. Offenes Anklopfen -> Nur Visitenkarte aushaendigen!
                    if raw.strip() == b"KNOCK":
                        self.stats["cards_handed"] += 1
                        sig = UrspracheMessage("SERVER_HUB", "VISITING_CARD", addr[0], f"DNA:{self.dna[:8]}", is_delta=True).signature
                        card = json.dumps({"hub": "MIKA-SERVER-HUB", "dna": self.dna[:10], "sig": sig, "mode": "AES-256-GCM"})
                        conn.sendall(card.encode("utf-8"))
                        continue

                    # 2. Verschluesselter AES-256-GCM Kanal
                    try:
                        pkt = decrypt_packet(self.aes, raw)
                    except Exception:
                        self.stats["rejected"] += 1
                        conn.sendall(b"REJECTED_INVALID_TAG")
                        continue

                    cmd = pkt.get("type")
                    if cmd == "KILL_SWITCH":
                        self.running = False
                        conn.sendall(encrypt_packet(self.aes, {"status": "HUB_SHUTDOWN_CLEAN"}))
                    elif cmd == "1BIT_DELTA":
                        self.stats["deltas"] += 1
                        conn.sendall(encrypt_packet(self.aes, {"status": "OK_BIT=0", "channel": pkt.get("channel")}))
                    else:
                        self.stats["blocks"] += 1
                        ack = UrspracheMessage("SERVER_HUB", "SYNC_VERIFIED", pkt.get("channel", "MAIN"), pkt.get("sig", ""), is_delta=True).signature
                        conn.sendall(encrypt_packet(self.aes, {"status": "BLOCK_COMMITTED", "hub_sig": ack}))

class MikaDualChannelClient:
    """Waehlt automatisch zwischen Hauptleitung & 5G-Zweitkanal und nutzt AES-256-GCM."""
    def __init__(self, secret: str, target_ip: str = "127.0.0.1", port: int = HUB_PORT):
        self.aes = derive_session_aes_key(secret)
        self.target_ip = target_ip
        self.port = port
        self.last_state = ""

    def knock_first(self) -> dict:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((self.target_ip, self.port))
            s.sendall(b"KNOCK")
            return json.loads(s.recv(4096).decode("utf-8"))

    def transmit(self, state_data: str, force_5g_backup: bool = False) -> dict:
        main_ch, mobile_5g = detect_network_channels()
        active_route = f"5G-Zweitkanal ({mobile_5g})" if (force_5g_backup and not mobile_5g.startswith("Kein")) else f"Hauptleitung ({main_ch})"

        if state_data == self.last_state:
            pkt = {"type": "1BIT_DELTA", "channel": active_route}
        else:
            self.last_state = state_data
            sig = UrspracheMessage("HUB_CLIENT", "STATE_PUSH", "SERVER_HUB", state_data, is_delta=True).signature
            pkt = {"type": "DATA_BLOCK", "payload": state_data, "channel": active_route, "sig": sig}

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((self.target_ip, self.port))
            s.sendall(encrypt_packet(self.aes, pkt))
            reply = decrypt_packet(self.aes, s.recv(8192))
        return {"route": active_route, "mode": pkt["type"], "reply": reply}

    def send_kill_switch(self) -> dict:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((self.target_ip, self.port))
            s.sendall(encrypt_packet(self.aes, {"type": "KILL_SWITCH"}))
            return decrypt_packet(self.aes, s.recv(8192))

def run_unified_server_model():
    secret = "MIKA_SPLIT_KEY_A_DESKTOP::MIKA_SPLIT_KEY_B_SERVER_2026"
    hub = MikaUnifiedServerHub(secret)
    hub.start()
    client = MikaDualChannelClient(secret)

    print("=========================================================================")
    print(f" 🌐 MIKA VEREINTES SERVER-MODELL (AES-256 + VISITENKARTE + DUAL-CHANNEL) | [{hub.dna[:8]}]")
    print("=========================================================================")

    # Schritt 1: Anklopfen & Visitenkarte pruefen
    card = client.knock_first()
    print(f"  [1] Anklopfen -> Server-Visitenkarte erhalten: {card['hub']} | Signatur: [{card['ursprache_signatur'] if 'ursprache_signatur' in card else card['sig']}]")

    # Schritt 2: Pulsierende Uebertragung mit automatischer Leitungs-Wahl
    events = [
        ("SYSTEM_TANGENT_200W_165HZ", False),
        ("SYSTEM_TANGENT_200W_165HZ", False),
        ("FAILOVER_TEST_5G_ZWEITKANAL", True),
        ("FAILOVER_TEST_5G_ZWEITKANAL", True),
    ]
    t0 = time.perf_counter()
    for idx, (ev, use_5g) in enumerate(events, 1):
        res = client.transmit(ev, force_5g_backup=use_5g)
        print(f"  [2.{idx}] {res['mode']:<10} ueber {res['route']:<30} -> {res['reply']}")
    dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    # Schritt 3: Sauberer Kill-Switch
    bye = client.send_kill_switch()
    print("-------------------------------------------------------------------------")
    print(f"  Bilanz : {hub.stats['blocks']} AES-Bloecke | {hub.stats['deltas']} 1-Bit-Deltas | {hub.stats['cards_handed']} Visitenkarten ({dt_ms} ms)")
    print(f"  Kill-Switch : {bye} -> Server-Hub sauber & rueckstandsfrei beendet.")
    print("=========================================================================")

if __name__ == "__main__":
    run_unified_server_model()
