import math
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

def simulate_triode_vs_transistor(grid_voltages: list, anode_voltage: float = 250.0):
    dna = CellCheckpointGuard().register_dna("VACUUM_TRIODE_LAB", "SPACE_CHARGE_TANGENT_V1")
    mu_factor = 20.0  # Verstaerkungsfaktor der Triode

    print("=========================================================================")
    print(f" MIKA ELEKTRONENROEHRE (TRIODE) VS. TRANSISTOR | DNA:[{dna[:8]}]")
    print("=========================================================================")
    print("  Gitter-Spg (Ug) | Trioden-Strom (Ia) | Transistor (0.7V) | Charakteristik")
    print("-------------------------------------------------------------------------")

    for ug in grid_voltages:
        # Child-Langmuir-Gesetz (3/2-Potenz der Raumladungswolke): Weicher, elastischer Uebergang!
        eff_v = anode_voltage + (mu_factor * ug)
        ia_ma = round(0.015 * (max(0.0, eff_v) ** 1.5), 2)

        # Silizium-Transistor: Harte Schwelle bei +0.7 V
        ic_ma = 0.0 if ug < 0.7 else round(min(120.0, (ug - 0.7) * 45.0), 2)

        if eff_v <= 0:
            mode = "SPERR-WOLKE (Raumladung haelt Elektronen)"
        elif 4.0 <= ia_ma <= 22.0:
            mode = "TANGENTEN-ARBEITSPUNKT (Weicher Roehren-Flow)"
        else:
            mode = "SAETTIGUNG (Elastische Kompression)"

        print(f"  {ug:>11.1f} V   | {ia_ma:>14.2f} mA  | {ic_ma:>13.2f} mA  | {mode}")

    sig = UrspracheMessage("HARDWARE_LAB", "TRIODE_CURVE", "CHILD_LANGMUIR", "SOFT_TANGENT", is_delta=True).signature
    print("-------------------------------------------------------------------------")
    print(f"  Ursprache-Signatur : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    simulate_triode_vs_transistor([-15.0, -10.0, -6.0, -3.0, 0.0, 1.5])
