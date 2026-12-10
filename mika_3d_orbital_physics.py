
def estimate_fragment_position(pos0: list, vel0: list, delta_t_min: float) -> dict:
    # Direkte O(1)-Schaetzrechnung der 3D-Position zu einem beliebigen Zeitpunkt t
    orbit = solve_analytical_orbit_once(pos0, vel0)
    if orbit["status"] != "STABLE_KEPLER_ELLIPSE":
        return {"status": orbit["status"], "est_pos_km": None, "est_alt_km": orbit["perigee_km"], "uncertainty_km": 0.0}

    r0 = math.sqrt(sum(c*c for c in pos0))
    v0_sq = sum(v*v for v in vel0)
    energy = (v0_sq * 0.5) - (MU_EARTH / r0)
    a = -MU_EARTH / (2.0 * energy)

    # Drehimpuls & Exzentrizitaetsvektor fuer die 3D-Orientierung der Ellipse
    hx, hy, hz = pos0[1]*vel0[2] - pos0[2]*vel0[1], pos0[2]*vel0[0] - pos0[0]*vel0[2], pos0[0]*vel0[1] - pos0[1]*vel0[0]
    h_sq = hx*hx + hy*hy + hz*hz
    ecc = math.sqrt(max(0.0, 1.0 + (2.0 * energy * h_sq) / (MU_EARTH ** 2)))

    # Mittlere Bewegung n (rad/s) & Zeitsprung
    n = math.sqrt(MU_EARTH / (a ** 3))
    dt_sec = delta_t_min * 60.0

    # Startwinkel aus aktuellem Radius & Radialgeschwindigkeit naehern
    vr0 = sum(pos0[i]*vel0[i] for i in range(3)) / r0
    cos_e0 = max(-1.0, min(1.0, (1.0 - r0 / a) / max(ecc, 1e-6)))
    e0 = math.acos(cos_e0) if vr0 >= 0 else -math.acos(cos_e0)
    m0 = e0 - ecc * math.sin(e0)

    # Kepler-Gleichung M = E - e * sin(E) fuer Zeitpunkt t loesen
    m_t = (m0 + n * dt_sec) % (2.0 * math.pi)
    e_t = m_t
    for _ in range(5):
        e_t = e_t - (e_t - ecc * math.sin(e_t) - m_t) / (1.0 - ecc * math.cos(e_t))

    # Neue Entfernung r(t) und geschätzte Bahnhoehe
    r_t = a * (1.0 - ecc * math.cos(e_t))
    est_alt = round(r_t - R_EARTH, 1)

    # 3D-Ortsvektor in der Bahnebene (P = Startrichtung, Q = Tangentialrichtung)
    p_hat = [c / r0 for c in pos0]
    v_tan = [vel0[i] - vr0 * p_hat[i] for i in range(3)]
    v_tan_norm = math.sqrt(sum(c*c for c in v_tan)) or 1.0
    q_hat = [c / v_tan_norm for c in v_tan]

    d_nu = e_t - e0
    est_pos = [round(r_t * (math.cos(d_nu) * p_hat[i] + math.sin(d_nu) * q_hat[i]), 1) for i in range(3)]

    # Unsicherheits-Korridor durch Atmosphaeren-Drag (waechst leicht mit der Zeit)
    drag_factor = max(0.2, (500.0 - min(500.0, orbit["perigee_km"])) / 100.0)
    uncertainty = round(0.15 * delta_t_min * drag_factor, 1)

    return {
        "status": "TRACKED_ESTIMATE",
        "t_plus_min": delta_t_min,
        "est_pos_km": est_pos,
        "est_alt_km": est_alt,
        "uncertainty_km": uncertainty
    }

if __name__ == "__main__":
    sat = create_satellite_3d(950.0, 400.0, 51.6, 0.0)
    frag_vel = [sat["vel"][0] + 0.14, sat["vel"][1] - 0.08, sat["vel"][2] + 0.05]
    print("\n=== MIKA DIREKTE ORBIT-SCHAETZRECHNUNG (OHNE ZEITSCHRITT-SIMULATION) ===")
    for t_query in [45.0, 92.0, 135.0]:
        est = estimate_fragment_position(sat["pos"], frag_vel, delta_t_min=t_query)
        print(f"  T+{t_query:>5.1f} Min -> Hoehe: {est['est_alt_km']:>5.1f} km | 3D-Ort (km): {est['est_pos_km']} | Toleranz: ±{est['uncertainty_km']} km")
