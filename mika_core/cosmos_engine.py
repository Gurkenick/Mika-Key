import math
from mika_core.ursprache import UrspracheMessage

class CosmicSpacetimeEngine:
    def __init__(self, mass_center_x: float, mass_center_y: float, gravity_constant: float = 1.8):
        self.cx = mass_center_x
        self.cy = mass_center_y
        self.g = gravity_constant
        self.dimension = 1

    def toggle_dimension(self) -> int:
        self.dimension = 2 if self.dimension == 1 else 1
        return self.dimension

    def compute_gravity_assist(self, x: float, y: float, dx: float, dy: float) -> tuple:
        rx = self.cx - x
        ry = self.cy - y
        dist_sq = rx * rx + ry * ry
        dist = math.sqrt(dist_sq)

        if dist < 2.2:
            tangent_x = -ry / max(dist, 0.1)
            tangent_y = rx / max(dist, 0.1)
            return dx * 0.7 + tangent_x * 0.45, dy * 0.7 + tangent_y * 0.45, True

        if dist < 16.0:
            force = self.g / max(dist_sq, 4.0)
            polarity = 1.0 if self.dimension == 1 else -1.0
            ax = polarity * force * (rx / dist)
            ay = polarity * force * (ry / dist)
            return dx + ax, dy + ay, False

        return dx, dy, False

    def evaluate_supercavitation(self, speed: float) -> dict:
        # Superkavitation: Ab Geschwindigkeit >= p bildet sich eine reibungsfreie Gas-Membran!
        cavitation_threshold = self.p_barrier * 0.14  # Normierte Schwelle fuer Takt-Vektoren
        if speed >= cavitation_threshold:
            return {
                "bubble_active": True,
                "drag_factor": 0.998,  # Nahezu 0% Reibung im dichten Medium!
                "state": "SUPERKAVITATION (Reibungsfreie Gas-Membran aktiv)"
            }
        return {
            "bubble_active": False,
            "drag_factor": 0.96,       # Normale Medium-Reibung
            "state": "LAMINAR (Unterhalb der Kavitations-Schwelle p)"
        }
