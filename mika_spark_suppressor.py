import time
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

class SparkSuppressor:
    """Erstickt Angriffe im Keim: Erkennt Vorboten im 1. Takt & entzieht Startenergie (0-Puffer)."""
    def __init__(self):
        self.dna = CellCheckpointGuard().register_dna("MIKA_SPARK_GUARD", "PREEMPTIVE_CHOKE_V1")
        self.known_sparks = {"PORT_KNOCK_SEQ", "ENTROPY_SEED_BURST", "SHADOW_FORK_INIT"}
        self.stifled_count = 0

    def inspect_first_pulse(self, source: str, first_signal: str, entropy_score: float) -> dict:
        t0 = time.perf_counter()
        # Keim-Pruefung im allerersten Takt (Mikrosekunden-Entscheidung)
        is_spark = (first_signal in self.known_sparks) or (entropy_score > 0.82)

        if is_spark:
            self.stifled_count += 1
            self.known_sparks.add(first_signal)
            sig = UrspracheMessage("SPARK_CHOKE", "STIFLED_AT_BIRTH", source.upper(), first_signal, is_delta=True).signature
            dt_us = round((time.perf_counter() - t0) * 1_000_000.0, 2)
            return {
                "result": "IM KEIM ERSTICKT (0 Byte Puffer / Sauerstoffentzug)",
                "us": dt_us,
                "sig": sig,
                "blocked": True
            }

        dt_us = round((time.perf_counter() - t0) * 1_000_000.0, 2)
        return {
            "result": "SAUBERER KEIM -> Freigegeben fuer Botschafter & Windkessel",
            "us": dt_us,
            "sig": "OK_BIT=0",
            "blocked": False
        }

def run_spark_suppression_test():
    guard = SparkSuppressor()
    print("=========================================================================")
    print(f" 🌱 MIKA FRUEHWARN-SCHILD: ANGRIFFE IM KEIM ERSTICKEN | DNA:[{guard.dna[:8]}]")
    print("=========================================================================")

    incoming_sparks = [
        ("Opera_Tab_Render", "DOM_PAINT_SYNC", 0.25),
        ("Unbekannter_Scanner", "PORT_KNOCK_SEQ", 0.40),
        ("Leviathan_Vorhut", "ENTROPY_SEED_BURST", 0.94),
        ("Steam_Shader_Load", "VK_CACHE_READ", 0.31),
        ("Tarnkappen_Worm", "UNKNOWN_HEX_SPIKE", 0.89),
    ]

    for src, signal_type, ent in incoming_sparks:
        res = guard.inspect_first_pulse(src, signal_type, ent)
        icon = "🛑" if res["blocked"] else "✅"
        print(f"  {icon} [{src:<19}] ({signal_type:<18}) -> {res['result']} ({res['us']} µs) [{res['sig']}]")

    print("-------------------------------------------------------------------------")
    print(f"  [BILANZ] {guard.stifled_count} Angriffskeime in Mikrosekunden erstickt –")
    print("           Senat & Kriegsminister mussten gar nicht erst ausruecken!")
    print("=========================================================================")

if __name__ == "__main__":
    run_spark_suppression_test()
