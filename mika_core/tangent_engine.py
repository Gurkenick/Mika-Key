class TangentOptimizer:
    def __init__(self, baseline_val=150.0):
        self.baseline = baseline_val

    def compute_tangent(self, alpha_samples: list, omega_samples: list, min_stability=95.0) -> dict:
        # alpha_samples: [(name, value, stability), ...]
        # omega_samples: [(name, value, stability), ...]
        abs_min = min(x[1] for x in alpha_samples)
        abs_max = max(x[1] for x in omega_samples)
        safe_floor = min(x[1] for x in alpha_samples if x[2] >= min_stability)
        avg_chaos_spike = sum(x[1] - self.baseline for x in omega_samples) / len(omega_samples)

        safety_buffer = avg_chaos_spike * 0.12
        tangent_point = round(safe_floor + safety_buffer, 1)

        return {
            "abs_min": abs_min,
            "abs_max": abs_max,
            "span": round(abs_max - abs_min, 1),
            "safe_floor": safe_floor,
            "tangent_point": tangent_point,
            "net_savings": round(self.baseline - tangent_point, 1)
        }
