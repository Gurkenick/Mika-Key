import sys
import math
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

CONTROVERSIES = [
    ("Welle vs. Teilchen (Bohr / Einstein)", 1.0, 137.0, "Quanten-Grenzschicht p"),
    ("Determinismus vs. Chaos (Laplace / Poincare)", 1.0, 270.0, "Kepler-Toleranzkorridor"),
    ("Kontinuierlich vs. Diskret (Zenon / Leibniz)", 0.001, 1000.0, "Analytischer Grenzwert O(1)"),
    ("Vertrauen vs. Kontrolle (Zero Trust / Nash)", 2.0, 50.0, "Split-Key-Gleichgewicht")
]

def resolve_controversy(name: str, alpha_min: float, omega_max: float, domain_label: str) -> dict:
    # Geometrischer Tangenten-Punkt (Sattelpunkt zwischen These Alpha & Antithese Omega)
    a = max(1e-6, float(alpha_min))
    w = max(a, float(omega_max))
    tangent_point = round(math.sqrt(a * w), 4)
    # Elastischer Membran-Puffer p (logarithmische Spannung zwischen den Extremen)
    membrane_p = round(math.log10(w / a) * 1.85, 3)
    efficiency_gain = round((1.0 - (tangent_point / ((a + w) * 0.5))) * 100.0, 1)

    sig = UrspracheMessage("DIALECTIC", "SYNTHESIS", domain_label[:16], f"T:{tangent_point}|P:{membrane_p}", is_delta=True).signature
    return {
        "controversy": name,
        "alpha_thesis": a,
        "omega_antithesis": w,
        "tangent_synthesis": tangent_point,
        "membrane_p": membrane_p,
        "gain_pct": efficiency_gain,
        "sig": sig
    }

def run_solver():
    dna = CellCheckpointGuard().register_dna("DIALECTIC_SOLVER", "TANGENT_SYNTHESIS_V1")
    print("=========================================================================")
    print(f" MIKA DIALEKTIK-SOLVER – MATHEMATISCHE KONTROVERSEN-AUFLOESUNG | [{dna[:8]}]")
    print("=========================================================================")

    if len(sys.argv) >= 3:
        a_val, w_val = float(sys.argv[1]), float(sys.argv[2])
        label = sys.argv[3] if len(sys.argv) > 3 else "Eigene Kontroverse"
        items = [(label, a_val, w_val, "CUSTOM_SYNTHESIS")]
    else:
        items = CONTROVERSIES

    for name, a_v, w_v, dom in items:
        res = resolve_controversy(name, a_v, w_v, dom)
        print(f"  Kontroverse : {res['controversy']}")
        print(f"    These (Raum Alpha)      : {res['alpha_thesis']}")
        print(f"    Antithese (Raum Omega)  : {res['omega_antithesis']}")
        print(f"    -> Tangenten-Synthese   : {res['tangent_synthesis']} (Membran p = {res['membrane_p']}, Ersparnis: +{res['gain_pct']}%)")
        print(f"    -> Ursprache-Signatur   : [{res['sig']}]")
        print("-------------------------------------------------------------------------")

if __name__ == "__main__":
    run_solver()
