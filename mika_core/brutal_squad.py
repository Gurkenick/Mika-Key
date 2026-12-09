import os
import shutil
import hashlib
from datetime import datetime

class BrutalSquad:
    def __init__(self, vault_dir="/tmp/mika_antigen_vault"):
        self.vault_dir = vault_dir
        self.digested_signatures = set()
        self.neutralized_count = 0

    def engulf_and_digest(self, target_id: str, rogue_payload: str, swarm_veto_confirmed: bool) -> dict:
        # Sicherheits-Leitplanke: Der Brutaltrupp darf NUR auf ausdruecklichen Schwarm-Konsens zuschlagen!
        if not swarm_veto_confirmed:
            return {
                "status": "ABORTED",
                "reason": "Kein Schwarm-Konsens! Brutaltrupp-Eingriff verweigert."
            }

        # 1. Einkapselung & Zersetzung in Bruchstücke (Antigene)
        antigen_hash = hashlib.sha256(f"ANTIGEN:{target_id}:{rogue_payload}".encode()).hexdigest()[:12]
        fragments = [rogue_payload[i:i+4] for i in range(0, len(rogue_payload), 4)]
        self.digested_signatures.add(antigen_hash)
        self.neutralized_count += 1

        # 2. Antigen-Praesentation im Quarantaene-Tresor speichern
        os.makedirs(self.vault_dir, exist_ok=True)
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(os.path.join(self.vault_dir, "antigens.log"), "a") as f:
            f.write(f"[{ts}] TARGET:{target_id} | ANTIGEN:{antigen_hash} | FRAGMENTS:{fragments}\n")

        return {
            "status": "DIGESTED",
            "target": target_id,
            "antigen_hash": antigen_hash,
            "fragments_extracted": len(fragments),
            "msg": f"Der Brutaltrupp hat '{target_id}' eingekapselt, zersetzt und Antigen [{antigen_hash}] dem Schwarm praesentiert."
        }

    def purge_vault(self):
        if os.path.exists(self.vault_dir):
            shutil.rmtree(self.vault_dir)
        self.digested_signatures.clear()
