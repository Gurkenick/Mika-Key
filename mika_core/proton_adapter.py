import os
import re
import time
import hashlib

class ProtonBridge:
    def __init__(self):
        self.steam_apps = self._find_steam_apps()

    def _find_steam_apps(self):
        candidates = [
            os.path.expanduser("~/.steam/steam/steamapps"),
            os.path.expanduser("~/.local/share/Steam/steamapps"),
            os.path.expanduser("~/.var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps")
        ]
        for p in candidates:
            if os.path.exists(p):
                return p
        return None

    def tangent_scan_prefix(self, appid: str) -> dict:
        if not self.steam_apps:
            return {"error": "Kein Steam-Verzeichnis gefunden."}
        
        pfx_path = os.path.join(self.steam_apps, "compatdata", appid)
        if not os.path.exists(pfx_path):
            return {"error": f"AppID {appid} nicht gefunden."}

        t0 = time.perf_counter()
        ver_file = os.path.join(pfx_path, "version")
        proton_ver = open(ver_file, "r").read().strip() if os.path.exists(ver_file) else "N/A"
        entries = sorted(os.listdir(pfx_path))
        sig = hashlib.sha256(f"{appid}|{proton_ver}|{'|'.join(entries)}".encode()).hexdigest()[:10]
        elapsed_ms = (time.perf_counter() - t0) * 1000

        return {
            "appid": appid,
            "proton_version": proton_ver,
            "tangent_hash": sig,
            "scan_ms": round(elapsed_ms, 3)
        }

# TODO: libraryfolders.vdf auslesen, um weitere Steam-Laufwerke einzubinden
# IDEA: Automatischer Rollback-Worker fuer Symlinks mit SHA256-Pruefung
