import time
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

# Das globale Ursprache-Woerterbuch fuer alle MIKA-Module (ersetzt schwere Datenpakete)
URSPRACHE_LEXICON = {
    "SYSTEM_NOMINAL_165HZ_200W": "S1",
    "ROUTER_PULL_CLEAN_NO_PORTS": "R1",
    "MOBILE_5G_NODE_B_READY": "M5",
    "VAULT_SPLIT_KEY_VERIFIED": "V2",
    "SPARK_SUPPRESSED_AT_BIRTH": "F0",
    "WAR_MINISTER_CINCINNATUS_END": "W9",
    "PHAGE_AND_BRUTALTRUPP_CLEAR": "P7",
    "TANGENT_GPS_5G_LOCKED": "G4",
}
REVERSE_LEXICON = {v: k for k, v in URSPRACHE_LEXICON.items()}

class UniversalUrspracheEngine:
    """Ersetzt im gesamten System schwere Datenpakete durch ultrakurze Ursprache-Silben."""
    def __init__(self):
        self.dna = CellCheckpointGuard().register_dna("MIKA_PURE_SPEECH", "LEXICON_CODEC_V1")
        self.last_syllable = ""
        self.raw_chars = 0
        self.speech_chars = 0

    def encode_system_event(self, full_packet_text: str) -> str:
        self.raw_chars += len(full_packet_text)
        syllable = URSPRACHE_LEXICON.get(full_packet_text, "U0")
        if syllable == self.last_syllable:
            token = "0"  # 1-Bit-Sprach-Echo: Identischer Zustand!
        else:
            self.last_syllable = syllable
            token = syllable
        self.speech_chars += len(token)
        return token

    def decode_speech_stream(self, speech_tokens: list[str]) -> list[str]:
        decoded = []
        current = ""
        for tok in speech_tokens:
            if tok != "0":
                current = REVERSE_LEXICON.get(tok, "UNKNOWN")
            decoded.append(current)
        return decoded

def run_pure_ursprache_system_test():
    engine = UniversalUrspracheEngine()
    t0 = time.perf_counter()

    # 12 typische System-Ereignisse aus allen MIKA-Modulen (bisher schwere Pakete)
    system_stream = [
        "SYSTEM_NOMINAL_165HZ_200W",
        "SYSTEM_NOMINAL_165HZ_200W",
        "SYSTEM_NOMINAL_165HZ_200W",
        "ROUTER_PULL_CLEAN_NO_PORTS",
        "MOBILE_5G_NODE_B_READY",
        "MOBILE_5G_NODE_B_READY",
        "VAULT_SPLIT_KEY_VERIFIED",
        "SPARK_SUPPRESSED_AT_BIRTH",
        "TANGENT_GPS_5G_LOCKED",
        "TANGENT_GPS_5G_LOCKED",
        "PHAGE_AND_BRUTALTRUPP_CLEAR",
        "WAR_MINISTER_CINCINNATUS_END",
    ]

    speech_tokens = [engine.encode_system_event(ev) for ev in system_stream]
    speech_sentence = " ".join(speech_tokens)
    restored = engine.decode_speech_stream(speech_tokens)

    saved_pct = round((1.0 - (engine.speech_chars / max(1, engine.raw_chars))) * 100.0, 1)
    dt_us = round((time.perf_counter() - t0) * 1_000_000.0, 2)
    sig = UrspracheMessage("PURE_SPEECH", "LEXICON_ACTIVE", f"SAVED_{saved_pct}%", speech_sentence.replace(" ", ""), is_delta=True).signature

    print("=========================================================================")
    print(f" 🗣️  MIKA SYSTEMWEITE URSPRACHE (PAKETE DURCH SPRACHE ERSETZT) | [{engine.dna[:8]}]")
    print("=========================================================================")
    print(f"  Alte Paket-Menge     : {len(system_stream)} schwere System-Pakete ({engine.raw_chars} Zeichen)")
    print(f"  Neuer Ursprache-Satz : \"{speech_sentence}\" ({engine.speech_chars} Zeichen)")
    print(f"  Daten-Ersparnis      : -{saved_pct}% Ballast | Uebersetzungszeit: {dt_us} µs")
    print(f"  Verlustfreie Pruefung: {'100% IDENTISCH REKONSTRUIERT' if restored == system_stream else 'ABWEICHUNG'}")
    print(f"  Ursprache-Signatur   : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_pure_ursprache_system_test()
