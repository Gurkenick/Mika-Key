import math
from mika_core.ursprache import UrspracheMessage

class CosmicSpacetimeEngine:
    def __init__(self, mass_center_x: float, mass_center_y: float, gravity_constant: float = 1.8, sound_barrier_p: float = 5.5):
        self.cx = mass_center_x
        self.cy = mass_center_y
        self.g = gravity_constant
        self.p_barrier = sound_barrier_p
        self.dimension = 1

    def toggle_dimension(self) -> int:
        self.dimension = 2 if self.dimension == 1 else 1
        return self.dimension

    def vortex_membrane_push_pull(self, x: float, y: float, dx: float, dy: float) -> tuple:
        rx = self.cx - x
        ry = self.cy - y
        dist = math.sqrt(rx * rx + ry * ry)
        if dist < 0.1:
            return dx, dy, "SINGULARITAET"

        membrane_delta = dist - self.p_barrier
        nx, ny = rx / dist, ry / dist
        tx, ty = -ny, nx

        if membrane_delta < 0:
            push_strength = abs(membrane_delta) * 0.08
            return dx - (nx * push_strength) + (tx * 0.12), dy - (ny * push_strength) + (ty * 0.12), "MEMBRAN_DRUECKT"
        elif membrane_delta <= 4.0:
            pull_strength = (4.0 - membrane_delta) * 0.035
            return dx + (nx * pull_strength) + (tx * 0.06), dy + (ny * pull_strength) + (ty * 0.06), "MEMBRAN_ZIEHT"
        return dx, dy, "FREIER_RAUM"

    def compute_gravity_assist(self, x: float, y: float, dx: float, dy: float) -> tuple:
        rx = self.cx - x
        ry = self.cy - y
        dist_sq = rx * rx + ry * ry
        dist = math.sqrt(dist_sq)

        dx, dy, mode = self.vortex_membrane_push_pull(x, y, dx, dy)
        if mode != "FREIER_RAUM":
            return dx, dy, (mode == "MEMBRAN_DRUECKT")

        if dist < 16.0:
            force = self.g / max(dist_sq, 4.0)
            polarity = 1.0 if self.dimension == 1 else -1.0
            return dx + polarity * force * (rx / dist), dy + polarity * force * (ry / dist), False
        return dx, dy, False

    def evaluate_supercavitation(self, speed: float) -> dict:
        cavitation_threshold = self.p_barrier * 0.14
        if speed >= cavitation_threshold:
            return {
                "bubble_active": True,
                "drag_factor": 0.998,
                "state": "SUPERKAVITATION (Reibungsfreie Gas-Membran aktiv)"
            }
        return {
            "bubble_active": False,
            "drag_factor": 0.96,
            "state": "LAMINAR (Unterhalb der Kavitations-Schwelle p)"
        }

if __name__ == "__main__":
    eng = CosmicSpacetimeEngine(40.0, 12.0, sound_barrier_p=5.5)
    print("=== MIKA KOSMOS- & SUPERKAVITATIONS-ENGINE ===")
    print("  Langsamer Impuls :", eng.evaluate_supercavitation(0.45))
    print("  Schneller Impuls :", eng.evaluate_supercavitation(0.85))

    def reconcile_legacy_physics(self, speed: float, distance_to_core: float) -> dict:
        # Vergleicht das veraltete starre Physik-Modell mit deiner neuen Membran- & Kosmos-Theorie
        legacy_drag = 0.85  # Veraltetes Modell: Hohe lineare Reibung, keine Wirbel-Membran
        legacy_eff = round(speed * legacy_drag, 3)

        cav = self.evaluate_supercavitation(speed)
        new_eff = round(speed * cav["drag_factor"], 3)
        gain_pct = round(((new_eff - legacy_eff) / max(legacy_eff, 0.01)) * 100.0, 1)

        msg = UrspracheMessage(
            "COSMOS_AUDIT",
            "THEORY_SYNTHESIS",
            "LEGACY_VS_NEW",
            f"GAIN:+{gain_pct}%|P={self.p_barrier}",
            is_delta=True
        )
        return {
            "legacy_model_output": legacy_eff,
            "new_theory_output": new_eff,
            "efficiency_gain_pct": gain_pct,
            "membrane_state": cav["state"],
            "conclusion": f"Altes Modell durch Wirbel-Membran (p={self.p_barrier}) abgeloest (+{gain_pct}% Flow-Effizienz).",
            "ursprache_sig": msg.signature
        }
