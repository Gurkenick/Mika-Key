import os
import json
import time
import hmac
import hashlib
import secrets

class TransparentBlock:
    def __init__(self, index: int, actor: str, action: str, data_commitment: str, prev_hash: str):
        self.index = index
        self.timestamp = round(time.time(), 4)
        self.actor = actor
        self.action = action
        self.data_commitment = data_commitment  # DSGVO/PCI-konformer Hash statt Klartext
        self.prev_hash = prev_hash
        self.block_hash = self.compute_hash()

    def compute_hash(self) -> str:
        raw = f"{self.index}|{self.timestamp}|{self.actor}|{self.action}|{self.data_commitment}|{self.prev_hash}"
        return hashlib.sha256(raw.encode()).hexdigest()

class EnterpriseCryptoLedger:
    def __init__(self):
        # Zwei getrennte Schluessel-Haelften (Split-Key-Prinzip: Niemand kann allein entschluesseln)
        self.key_part_finance = secrets.token_bytes(32)
        self.key_part_reception = secrets.token_bytes(32)
        self.chain = [TransparentBlock(0, "GENESIS_ANCHOR", "INIT_LEDGER", "0"*64, "0"*64)]
        self.honeypot_chain = []

    def derive_joint_session_key(self, finance_approved: bool, reception_approved: bool) -> str:
        # Nur wenn BEIDE Instanzen freigeben, entsteht durch XOR der gueltige Sitzungsschluessel
        if not (finance_approved and reception_approved):
            return ""
        joint_bytes = bytes(a ^ b for a, b in zip(self.key_part_finance, self.key_part_reception))
        return hashlib.sha256(joint_bytes).hexdigest()[:16]

    def create_blinded_commitment(self, sensitive_data: str) -> str:
        # Erzeugt einen transparenten, aber datenschutzkonformen Beweis-Hash (HMAC)
        salt = self.chain[-1].block_hash.encode()
        return hmac.new(salt, sensitive_data.encode(), hashlib.sha256).hexdigest()

    def verify_chain_integrity(self) -> dict:
        # "Alle sind nackt": Jeder Knoten kann die gesamte Kette auf Manipulation pruefen
        for i in range(1, len(self.chain)):
            curr = self.chain[i]
            prev = self.chain[i - 1]
            if curr.prev_hash != prev.block_hash or curr.block_hash != curr.compute_hash():
                return {"valid": False, "corrupted_block": i}
        return {"valid": True, "blocks_verified": len(self.chain)}

    def process_enterprise_event(self, actor: str, action: str, sensitive_payload: str, fin_ok: bool, rec_ok: bool, is_fraud: bool = False):
        commitment = self.create_blinded_commitment(sensitive_payload)
        
        # 1. Betrugsversuch -> Stille Umleitung in die Honigtopf-Schattenkette
        if is_fraud:
            fake_block = TransparentBlock(len(self.honeypot_chain), actor, f"SHADOW_{action}", commitment, "HONEYPOT_ROOT")
            self.honeypot_chain.append(fake_block)
            print(f"  [HONIGTOPF] {actor} umgeleitet! Schein-Block [{fake_block.block_hash[:12]}] erstellt (Echte Kette unberuehrt).")
            return

        # 2. Split-Key-Pruefung (Zwei-Augen-Verschluesselung)
        session_key = self.derive_joint_session_key(fin_ok, rec_ok)
        if not session_key:
            print(f"  [SPLIT-VETO] {action} von {actor} blockiert! Fehlende Schluesselhaelfte (Finance:{fin_ok} | Reception:{rec_ok}).")
            return

        # 3. Verifizierten Block an die transparente Haupt-Blockchain anhaengen
        prev_hash = self.chain[-1].block_hash
        new_block = TransparentBlock(len(self.chain), actor, f"{action} [Key:{session_key}]", commitment, prev_hash)
        self.chain.append(new_block)
        print(f"  [BLOCK #{new_block.index:02d}] {actor:<16} -> {new_block.action:<32} | Hash: {new_block.block_hash[:12]}")

if __name__ == "__main__":
    print("=========================================================================")
    print("   MIKA ENTERPRISE PROTOYPE: TRANSPARENTE BLOCKCHAIN & SPLIT-CRYPTO      ")
    print("=========================================================================\n")

    ledger = EnterpriseCryptoLedger()

    # Fall 1: Regulaerer Check-in (Beide Schluesselhaelften stimmen zu)
    ledger.process_enterprise_event("PMS_Terminal_01", "GRANT_RFID_KEY_402", "CARD_4532_XXXX_9912", fin_ok=True, rec_ok=True)

    # Fall 2: Synkopen-Test / Alleingang ohne Zahlungs-Freigabe -> Split-Veto!
    ledger.process_enterprise_event("Kiosk_Lobby_02", "GRANT_RFID_KEY_105", "CARD_UNVERIFIED", fin_ok=False, rec_ok=True)

    # Fall 3: Manipulierte Kreditkarte -> Stille Umleitung in Honigtopf-Kette
    ledger.process_enterprise_event("External_API_Bot", "GRANT_MASTER_KEY", "STOLEN_CC_PAYLOAD", fin_ok=True, rec_ok=True, is_fraud=True)

    # Fall 4: Zweiter regulaerer Vorgang
    ledger.process_enterprise_event("Mobile_Checkin", "GRANT_NFC_KEY_308", "CARD_5412_XXXX_4410", fin_ok=True, rec_ok=True)

    # Transparenz-Audit der gesamten Blockchain
    audit = ledger.verify_chain_integrity()
    print(f"\n[TRANSPARENZ-AUDIT] Haupt-Blockchain intakt: {audit['valid']} ({audit['blocks_verified']} Bloecke verifiziert)")
    print(f"[DECEPTION-REPORT ] Isolierte Betrugs-Bloecke im Honigtopf: {len(ledger.honeypot_chain)}")
