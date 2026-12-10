import math
import random
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

MU_EARTH = 398600.4418   # km^3 / s^2
R_EARTH = 6371.0         # km
ATM_LIMIT_KM = 120.0     # Verglueh-Grenze (Membran p)

def create_satellite_3d(mass_kg: float, alt_km: float, inc_deg: float, phase_rad: float) -> dict:
    r = R_EARTH + alt_km
    v_circ = math.sqrt(MU_EARTH / r)
    inc = math.radians(inc_deg)
    x = r * math.cos(phase_rad)
    y = r * math.sin(phase_rad) * math.cos(inc)
    z = r * math.sin(phase_rad) * math.sin(inc)
    vx = -v_circ * math.sin(phase_rad)
    vy = v_circ * math.cos(phase_rad) * math.cos(inc)
    vz = v_circ * math.cos(phase_rad) * math.sin(inc)
    return {"mass": mass_kg, "pos": [x, y, z], "vel": [vx, vy, vz], "alt_km": alt_km, "speed_kms": round(v_circ, 3)}

def solve_analytical_orbit_once(pos: list, vel: list) -> dict:
    r = math.sqrt(sum(c * c for c in pos))
    v_sq = sum(v * v for v in vel)
    energy = (v_sq * 0.5) - (MU_EARTH / r)
    if energy >= 0:
        return {"status": "ESCAPE_HYPERBOLA", "perigee_km": round(r - R_EARTH, 1), "apogee_km": float("inf"), "period_min": 0.0}
    a = -MU_EARTH / (2.0 * energy)
    hx = pos[1] * vel[2] - pos[2] * vel[1]
    hy = pos[2] * vel[0] - pos[0] * vel[2]
    hz = pos[0] * vel[1] - pos[1] * vel[0]
    h_sq = hx * hx + hy * hy + hz * hz
    ecc = math.sqrt(max(0.0, 1.0 + (2.0 * energy * h_sq) / (MU_EARTH ** 2)))
    perigee_km = round((a * (1.0 - ecc)) - R_EARTH, 1)
    apogee_km = round((a * (1.0 + ecc)) - R_EARTH, 1)
    period_min = round((2.0 * math.pi * math.sqrt((a ** 3) / MU_EARTH)) / 60.0, 1)
    status = "BURNS_ON_FIRST_ORBIT" if perigee_km <= ATM_LIMIT_KM else "STABLE_KEPLER_ELLIPSE"
    return {"status": status, "perigee_km": perigee_km, "apogee_km": apogee_km, "period_min": period_min}

def estimate_fragment_position(pos0: list, vel0: list, delta_t_min: float) -> dict:
    orbit = solve_analytical_orbit_once(pos0, vel0)
    if orbit["status"] != "STABLE_KEPLER_ELLIPSE":
        return {"status": orbit["status"], "est_pos_km": None, "est_alt_km": orbit["perigee_km"], "uncertainty_km": 0.0}

    r0 = math.sqrt(sum(c * c for c in pos0))
    v0_sq = sum(v * v for v in vel0)
    energy = (v0_sq * 0.5) - (MU_EARTH / r0)
    a = -MU_EARTH / (2.0 * energy)
    hx, hy, hz = pos0[1]*vel0[2] - pos0[2]*vel0[1], pos0[2]*vel0[0] - pos0[0]*vel0[2], pos0[0]*vel0[1] - pos0[1]*vel0[0]
    ecc = math.sqrt(max(0.0, 1.0 + (2.0 * energy * (hx*hx + hy*hy + hz*hz)) / (MU_EARTH ** 2)))

    n = math.sqrt(MU_EARTH / (a ** 3))
    vr0 = sum(pos0[i] * vel0[i] for i in range(3)) / r0
    cos_e0 = max(-1.0, min(1.0, (1.0 - r0 / a) / max(ecc, 1e-6)))
    e0 = math.acos(cos_e0) if vr0 >= 0 else -math.acos(cos_e0)
    m0 = e0 - ecc * math.sin(e0)

    m_t = (m0 + n * (delta_t_min * 60.0)) % (2.0 * math.pi)
    e_t = m_t
    for _ in range(5):
        e_t = e_t - (e_t - ecc * math.sin(e_t) - m_t) / (1.0 - ecc * math.cos(e_t))

    r_t = a * (1.0 - ecc * math.cos(e_t))
    est_alt = round(r_t - R_EARTH, 1)
    p_hat = [c / r0 for c in pos0]
    v_tan = [vel0[i] - vr0 * p_hat[i] for i in range(3)]
    v_tan_norm = math.sqrt(sum(c * c for c in v_tan)) or 1.0
    q_hat = [c / v_tan_norm for c in v_tan]

    d_nu = e_t - e0
    est_pos = [round(r_t * (math.cos(d_nu) * p_hat[i] + math.sin(d_nu) * q_hat[i]), 1) for i in range(3)]
    drag_factor = max(0.2, (500.0 - min(500.0, orbit["perigee_km"])) / 100.0)
    uncertainty = round(0.15 * delta_t_min * drag_factor, 1)
    return {"status": "TRACKED_ESTIMATE", "t_plus_min": delta_t_min, "est_pos_km": est_pos, "est_alt_km": est_alt, "uncertainty_km": uncertainty}

if __name__ == "__main__":
    dna = CellCheckpointGuard().register_dna("3D_ORBITAL_ESTIMATOR", "KEPLER_O1_PROPAGATOR_V2")
    sat = create_satellite_3d(950.0, 400.0, 51.6, 0.0)
    frag_vel = [sat["vel"][0] + 0.14, sat["vel"][1] - 0.08, sat["vel"][2] + 0.05]
    sig = UrspracheMessage("3D_ORBITAL", "O1_PROPAGATOR", "400KM_LEO", "READY", is_delta=True).signature
    print(f"=== MIKA DIREKTE 3D-ORBIT-SCHAETZRECHNUNG | DNA:[{dna[:8]}] | SIG:[{sig}] ===")
    for t_q in [45.0, 92.0, 135.0]:
        est = estimate_fragment_position(sat["pos"], frag_vel, delta_t_min=t_q)
        print(f"  T+{t_q:>5.1f} Min -> Hoehe: {est['est_alt_km']:>5.1f} km | 3D-Ort (km): {est['est_pos_km']} | Toleranz: ±{est['uncertainty_km']} km")
