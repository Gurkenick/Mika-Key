import hashlib
from mika_core.ursprache import UrspracheMessage
from mika_enterprise_ledger import EnterpriseCryptoLedger

class UniversalHotelLockBridge:
    def __init__(self):
        self.ledger = EnterpriseCryptoLedger()
        # Hinterlegte Schliesssysteme der verschiedenen Hotel-Standorte
        self.vendor_protocols = {
            "SALTO_SVN": "XML_SOAP_ENC",
            "ASSA_ABLOY_V1": "BINARY_BLE_TLV",
            "DORMAKABA_NEO": "REST_JSON_JWT"
        }

    def issue_room_key(self, room: str, vendor: str, guest_token: str, fin_ok: bool, rec_ok: bool, is_fraud: bool = False) -> dict:
        if vendor not in self.vendor_protocols:
            return {"status": "ERROR", "msg": f"Unbekanntes Schliesssystem: {vendor}"}

        # 1. Pruefung ueber Split-Key-Blockchain & Honigtopf
        session_key = self.ledger.derive_joint_session_key(fin_ok, rec_ok)
        self.ledger.process_enterprise_event(
            actor=f"LOCK_BRIDGE_{vendor}",
            action=f"ISSUE_KEY_ROOM_{room}",
            sensitive_payload=guest_token,
            fin_ok=fin_ok,
            rec_ok=rec_ok,
            is_fraud=is_fraud
        )

        if is_fraud or not session_key:
            return {"status": "DENIED", "room": room, "vendor": vendor}

        # 2. Uebersetzung der Ursprache in das native Hersteller-Protokoll
        proto = self.vendor_protocols[vendor]
        rfid_payload = hashlib.sha256(f"{room}:{vendor}:{session_key}".encode()).hexdigest()[:16].upper()
        native_cmd = f"[{vendor} | {proto}] WRITE_CARD -> ROOM:{room} | TOKEN:{rfid_payload}"

        msg = UrspracheMessage("Hotel_Bridge", "KEY_WRITTEN", f"ROOM_{room}", native_cmd, is_delta=True)
        return {
            "status": "ISSUED",
            "room": room,
            "vendor": vendor,
            "native_command": native_cmd,
            "ursprache_sig": msg.signature
        }

if __name__ == "__main__":
    print("=========================================================================")
    print("   MIKA HOTEL-BRIDGE: EINHEITLICHE URSPRACHE FUER RFID/NFC-SCHLOESSER    ")
    print("=========================================================================\n")

    bridge = UniversalHotelLockBridge()

    # Standort Berlin (Salto) - Gueltiger Check-in
    r1 = bridge.issue_room_key("402", "SALTO_SVN", "GUEST_BER_8812", fin_ok=True, rec_ok=True)
    if r1["status"] == "ISSUED":
        print(f"    -> Karte codiert: {r1['native_command']} [Sig:{r1['ursprache_sig']}]\n")

    # Standort Wien (Assa Abloy) - Gueltiger Check-in
    r2 = bridge.issue_room_key("118", "ASSA_ABLOY_V1", "GUEST_VIE_3309", fin_ok=True, rec_ok=True)
    if r2["status"] == "ISSUED":
        print(f"    -> Karte codiert: {r2['native_command']} [Sig:{r2['ursprache_sig']}]\n")

    # Standort Paris (Dormakaba) - Betrugsversuch mit gestohlener Karte -> Honigtopf!
    bridge.issue_room_key("901_PENTHOUSE", "DORMAKABA_NEO", "STOLEN_CARD_999", fin_ok=True, rec_ok=True, is_fraud=True)

    # Transparenz-Check der Blockchain am Ende
    audit = bridge.ledger.verify_chain_integrity()
    print(f"\n[BLOCKCHAIN-INTEGRITAET] Alle Standorte geprueft: {audit['valid']} ({audit['blocks_verified']} Bloecke)")
