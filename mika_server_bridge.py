import os
import json
import time
import base64
import socket
import hashlib
import threading
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

HOST = "127.0.0.1"
PORT = 9944

def derive_session_aes_key(shared_secret: str) -> AESGCM:
    # Leitet einen 256-Bit-Schluessel (32 Bytes) deterministisch aus dem Knoten-Geheimnis ab
    key_bytes = hashlib.pbkdf2_hmac("sha256", shared_secret.encode("utf-8"), b"MIKA_VAULT_NET_SALT", 100_000, dklen=32)
    return AESGCM(key_bytes)

def encrypt_packet(aes: AESGCM, payload_dict: dict) -> bytes:
    nonce = os.urandom(12)
    plaintext = json.dumps(payload_dict).encode("utf-8")
    ciphertext = aes.encrypt(nonce, plaintext, None)
    return base64.b64encode(nonce + ciphertext)

def decrypt_packet(aes: AESGCM, raw_b64: bytes) -> dict:
    raw = base64.b64decode(raw_b64)
    nonce, ciphertext = raw[:12], raw[12:]
    plaintext = aes.decrypt(nonce, ciphertext, None)
    return json.loads(plaintext.decode("utf-8"))

class EncryptedMikaServer:
    """Empfaengt & entschluesselt AES-256-GCM-Pakete auf Server-Seite."""
    def __init__(self, shared_secret: str, host: str = HOST, port: int = PORT):
        self.host = host
        self.port = port
        self.aes = derive_session_aes_key(shared_secret)
        self.dna = CellCheckpointGuard().register_dna("MIKA_AES_SERVER", "GCM_TUNNEL_V2")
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
                    raw = conn.recv(8192)
                    if not raw:
                        continue
                    try:
                        pkt = decrypt_packet(self.aes, raw)
                    except Exception:
                        conn.sendall(b"AUTH_ERROR")
                        continue

                    if pkt.get("type") == "KILL_SWITCH":
                        self.running = False
                        conn.sendall(encrypt_packet(self.aes, {"status": "AES_KILL_SWITCH_ACK"}))
                    elif pkt.get("type") == "1BIT_DELTA":
                        self.received_deltas += 1
                        conn.sendall(encrypt_packet(self.aes, {"status": "OK_BIT=0 (AES-GCM)"}))
                    else:
                        self.received_blocks += 1
                        ack_sig = UrspracheMessage("AES_SERVER", "SYNC_OK", "CLIENT", pkt.get("sig", ""), is_delta=True).signature
                        conn.sendall(encrypt_packet(self.aes, {"status": "DECRYPTED_SYNC", "server_sig": ack_sig}))

class EncryptedMikaClient:
    """Verschluesselt alle Datenbloecke & 1-Bit-Deltas mit AES-256-GCM vor dem Versand."""
    def __init__(self, shared_secret: str, host: str = HOST, port: int = PORT):
        self.host = host
        self.port = port
        self.aes = derive_session_aes_key(shared_secret)
        self.last_hash = ""

    def send_secure_pulse(self, state_payload: str) -> dict:
        if state_payload == self.last_hash:
            msg = {"type": "1BIT_DELTA", "bit": 0}
        else:
            self.last_hash = state_payload
            sig = UrspracheMessage("AES_CLIENT", "ENC_DATA", "SERVER", state_payload, is_delta=True).signature
            msg = {"type": "DATA_BLOCK", "payload": state_payload, "sig": sig}

        wire_bytes = encrypt_packet(self.aes, msg)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cli:
            cli.connect((self.host, self.port))
            cli.sendall(wire_bytes)
            reply = decrypt_packet(self.aes, cli.recv(8192))
        return {"mode": msg["type"], "wire_preview": wire_bytes[:22].decode("ascii") + "...", "reply": reply}

    def trigger_secure_kill_switch(self) -> dict:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cli:
            cli.connect((self.host, self.port))
            cli.sendall(encrypt_packet(self.aes, {"type": "KILL_SWITCH"}))
            return decrypt_packet(self.aes, cli.recv(8192))

def run_encrypted_bridge_demo():
    # Split-Key-Zusammenfuehrung aus Knoten A (Client) + Knoten B (Server)
    session_secret = "SPLIT_KEY_A_980TI::SPLIT_KEY_B_VAULT_2026"
    server = EncryptedMikaServer(session_secret)
    server.start_background()
    client = EncryptedMikaClient(session_secret)

    print("=========================================================================")
    print(f" 🔐 MIKA AES-256-GCM SERVER-TUNNEL (VAULT-TRANSPORT) | DNA:[{server.dna[:8]}]")
    print("=========================================================================")

    states = [
        "GPU:200W|HZ:165|KERN:RUHIG",
        "GPU:200W|HZ:165|KERN:RUHIG",
        "SPLIT_KEY_NODE_SYNC_VERIFIED",
        "SPLIT_KEY_NODE_SYNC_VERIFIED",
        "PHAGE_AND_BRUTALTRUPP_STATUS_OK"
    ]

    t0 = time.perf_counter()
    for idx, st in enumerate(states, 1):
        res = client.send_secure_pulse(st)
        print(f"  Takt {idx}/5 | {res['mode']:<10} | Chiffre: {res['wire_preview']:<26} -> {res['reply']}")
    dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    ack = client.trigger_secure_kill_switch()
    print("-------------------------------------------------------------------------")
    print(f"  Bilanz : {server.received_blocks} AES-Bloecke | {server.received_deltas} verschluesselte 1-Bit-Deltas ({dt_ms} ms)")
    print(f"  Kill-Switch : {ack} -> Tunnel geschlossen & Speicher bereinigt.")
    print("=========================================================================")

if __name__ == "__main__":
    run_encrypted_bridge_demo()
