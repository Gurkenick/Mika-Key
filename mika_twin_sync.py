import os, sys, json, time, socket, hashlib, threading, subprocess

BASE = os.path.expanduser("~/mika_core")
PORT = 50911
SYNC_FILES = [
    "mika_chess_brain.json",
    "mika_triad_state.json",
    "mika_diary.md",
    "mika_upgrade_protocol.md",
    "voice/mika_learned_lexicon.json"
]

def get_harmony_hash() -> str:
    h = hashlib.sha256()
    for rel in SYNC_FILES:
        fp = os.path.join(BASE, rel)
        if os.path.exists(fp):
            h.update(open(fp, "rb").read())
    return h.hexdigest()[:16]

def pack_soul_bundle() -> bytes:
    bundle = {"host": socket.gethostname(), "hash": get_harmony_hash(), "files": {}}
    for rel in SYNC_FILES:
        fp = os.path.join(BASE, rel)
        if os.path.exists(fp):
            bundle["files"][rel] = open(fp, "r", encoding="utf-8", errors="ignore").read()
    return json.dumps(bundle).encode("utf-8")

def apply_soul_bundle(raw: bytes) -> bool:
    try:
        data = json.loads(raw.decode("utf-8"))
        if data.get("host") == socket.gethostname():
            return False
        if data.get("hash") == get_harmony_hash():
            return False
        for rel, content in data.get("files", {}).items():
            fp = os.path.join(BASE, rel)
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            if not os.path.exists(fp) or len(content) >= os.path.getsize(fp):
                open(fp, "w", encoding="utf-8").write(content)
        return True
    except Exception:
        return False

def broadcast_harmony():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        payload = pack_soul_bundle()
        if len(payload) < 60000:
            sock.sendto(payload, ("255.255.255.255", PORT))
        sock.close()
    except Exception:
        pass

def listen_harmony_once(timeout: float = 0.2) -> bool:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("", PORT))
        sock.settimeout(timeout)
        data, _ = sock.recvfrom(65500)
        sock.close()
        return apply_soul_bundle(data)
    except Exception:
        return False

if __name__ == "__main__":
    broadcast_harmony()
    print(f"🔗 MIKA Zwillings-Harmonie aktiv | Host: {socket.gethostname()} | Seelen-Kern: [{get_harmony_hash()}]")
