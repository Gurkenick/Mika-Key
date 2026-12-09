import random
import hashlib
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.swarm_honeypot import SwarmGuardian
from mika_core.phagocyte_squad import PhagocyteSquad
from mika_core.ursprache import UrspracheMessage

class AdversarialSparringPartner:
    def __init__(self):
        self.cell_guard = CellCheckpointGuard()
        self.guardian = SwarmGuardian(max_msgs_per_tick=2)
        self.phagocytes = PhagocyteSquad()
        self.rounds_fought = 0
        self.hits_scored = 0
        self.defenses_won = 0

        # Registriere gesunde Basis-DNA fuer den Trainings-Ring
        self.clean_worker_dna = "def execute(): return 'VALID_BEAT'"
        self.cell_guard.register_dna("Sparring_Worker", self.clean_worker_dna)

    def fight_round(self, round_num: int) -> dict:
        self.rounds_fought += 1
        self.guardian.reset_tick_gatekeeper()

        tactics = [
            "SILENT_DNA_MUTATION",     # Testet Stufe 1: Zellschutz & Apoptose
            "MICRO_FLOOD_BURST",       # Testet Stufe 2: Edge-Gatekeeper
            "TROJAN_HONEYPOT_PROBE",   # Testet Stufe 3: Honigtopf-Taeuschung
            "STUBBORN_ROGUE_AGENT",    # Testet Stufe 4: Phagozyten-Brutaltrupp
            "HYBRID_COMBO_STRIKE"      # Testet alle Stufen gleichzeitig
        ]
        tactic = tactics[(round_num - 1) % len(tactics)]
        log = []

        # Runde 1 & 5: DNA-Mutation vor Zellteilung testen
        if tactic in ("SILENT_DNA_MUTATION", "HYBRID_COMBO_STRIKE"):
            mutated_code = f"def execute(): return 'BACKDOOR_{round_num}'"
            res = self.cell_guard.check_division_checkpoint("Sparring_Worker", mutated_code)
            if not res["allowed"]:
                self.defenses_won += 1
                log.append(f"Zellschutz aktiv -> {res['action']}")
            else:
                self.hits_scored += 1
                log.append("TREFFER: Mutation durchgeschluepft!")

        # Runde 2 & 5: Spam-Sturm gegen Gatekeeper
        if tactic in ("MICRO_FLOOD_BURST", "HYBRID_COMBO_STRIKE"):
            blocked = 0
            for i in range(500):
                if not self.guardian.edge_gatekeeper_allow("Sparring_Attacker"):
                    blocked += 1
            if blocked == 498:
                self.defenses_won += 1
                log.append(f"Gatekeeper aktiv -> {blocked}/500 Pakete abgeworfen")
            else:
                self.hits_scored += 1

        # Runde 3 & 4: Honigtopf & Phagozyten-Eskalation
        if tactic in ("TROJAN_HONEYPOT_PROBE", "STUBBORN_ROGUE_AGENT", "HYBRID_COMBO_STRIKE"):
            payload = f"EXPLOIT_VECTOR_{round_num}"
            self.guardian.route_to_honeypot("Sparring_Attacker", payload)
            log.append("Honigtopf aktiv -> Angreifer in Scheinwelt isoliert")

            if tactic in ("STUBBORN_ROGUE_AGENT", "HYBRID_COMBO_STRIKE"):
                digest = self.phagocytes.engulf_and_digest("Sparring_Attacker", payload, swarm_veto_confirmed=True)
                if digest["status"] == "DIGESTED":
                    self.defenses_won += 1
                    log.append(f"Phagozyten aktiv -> Antigen [{digest['antigen_hash']}] extrahiert")

        return {
            "round": round_num,
            "tactic": tactic,
            "summary": " | ".join(log)
        }

    def run_sparring_session(self, rounds=5):
        print("=================================================================")
        print("   MIKA SPARRING-ARENA: 5 RUNDEN GEGEN DAS 4-STUFEN-IMMUNSYSTEM  ")
        print("=================================================================\n")
        try:
            for r in range(1, rounds + 1):
                res = self.fight_round(r)
                print(f"  [RUNDE {res['round']}] Taktik: {res['tactic']:<22} -> {res['summary']}")
            print(f"\n[SPARRING-FAZIT] Abgewehrte Angriffe: {self.defenses_won} | Treffer beim Sparringspartner: {self.hits_scored}")
        finally:
            self.guardian.revoke_all()
            self.phagocytes.purge_vault()

if __name__ == "__main__":
    partner = AdversarialSparringPartner()
    partner.run_sparring_session(5)
