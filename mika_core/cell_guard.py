import hashlib
import inspect

class CellCheckpointGuard:
    def __init__(self):
        # Speichert die unveraenderliche "DNA" (SHA256-Bauplan) gesunder Module
        self.dna_registry = {}

    def register_dna(self, module_name: str, source_obj) -> str:
        # Extrahiert den Quellcode / Bauplan und bildet den DNA-Fingerabdruck
        blueprint = inspect.getsource(source_obj) if not isinstance(source_obj, str) else source_obj
        dna_hash = hashlib.sha256(blueprint.encode()).hexdigest()[:16]
        self.dna_registry[module_name] = dna_hash
        return dna_hash

    def check_division_checkpoint(self, module_name: str, candidate_source) -> dict:
        # G2-Checkpoint: Prueft VOR der Zellteilung (Instanziierung), ob die DNA mutiert ist
        if module_name not in self.dna_registry:
            return {"allowed": False, "action": "BLOCK_DIVISION", "reason": "Unbekannte DNA (Kein Bauplan registriert)"}

        blueprint = inspect.getsource(candidate_source) if not isinstance(candidate_source, str) else candidate_source
        current_dna = hashlib.sha256(blueprint.encode()).hexdigest()[:16]

        if current_dna != self.dna_registry[module_name]:
            # Mutation erkannt! Teilung wird verhindert und Apoptose eingeleitet
            return {
                "allowed": False,
                "action": "APOPTOSIS_TRIGGERED",
                "reason": f"DNA-Mutation erkannt! Soll:[{self.dna_registry[module_name]}] != Ist:[{current_dna}]. Zellteilung gestoppt."
            }

        return {
            "allowed": True,
            "action": "DIVISION_APPROVED",
            "dna": current_dna
        }

# Kurzer Selbsttest beim direkten Ausfuehren
if __name__ == "__main__":
    guard = CellCheckpointGuard()
    saubere_zelle = "def work(): return 'OK_BIT'"
    mutierte_zelle = "def work(): return 'STEAL_DATA'"

    dna = guard.register_dna("Worker_Zelle", saubere_zelle)
    print(f"[DNA-REGISTER] Bauplan registriert: {dna}")
    print("[TEST 1 - Gesunde Teilung] :", guard.check_division_checkpoint("Worker_Zelle", saubere_zelle))
    print("[TEST 2 - Mutierte Zelle ] :", guard.check_division_checkpoint("Worker_Zelle", mutierte_zelle))
