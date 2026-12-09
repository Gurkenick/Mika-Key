import time
from mika_core.ursprache import UrspracheMessage
from mika_core.swarm_honeypot import SwarmGuardian
from mika_core.tangent_engine import TangentOptimizer
from mika_core.split_watchdog import TaktKennlinie, SplitTaskGuardian

def run_critical_grid_demo():
    guardian = SwarmGuardian(max_msgs_per_tick=2)
    tangent = TangentOptimizer(baseline_val=150.0)
    kennlinie = TaktKennlinie(upper_tangent_ms=60.0)
    watchdog = SplitTaskGuardian()

    # Notstrom-Korridor berechnen (Min-Sparbetrieb vs. Max-Lastspitze)
    alpha = [("IDLE_GRID", 150.0, 100.0), ("ECO_ROUTING", 112.0, 98.0), ("BATTERY_FLOOR", 94.0, 96.0), ("BROWNOUT_RISK", 60.0, 50.0)]
    omega = [("NORMAL_LOAD", 150.0, 100.0), ("HOSPITAL_SURGE", 230.0, 88.0), ("GRID_ATTACK_SPIKE", 340.0, 30.0)]
    t_opt = tangent.compute_tangent(alpha, omega)

    print("=================================================================")
    print("   MIKA CORE: KRITISCHE INFRASTRUKTUR & NOTSTROM-RESILIENZ       ")
    print(f"   Tangentialer Notstrom-Punkt: {t_opt['tangent_point']} kW (Ersparnis: -{t_opt['net_savings']} kW)")
    print("=================================================================\n")

    nodes = ["Substation_North", "Hospital_Relay", "Comms_Tower_East", "Substation_Border"]
    safe_state = f"GRID_TANGENT:{t_opt['tangent_point']}kW"

    try:
        for tick in range(1, 7):
            t0 = time.perf_counter()
            guardian.reset_tick_gatekeeper()
            messages = []

            for node in nodes:
                # Takt 3-4: Grenz-Knoten wird angegriffen und manipuliert Steuerbefehle
                if node == "Substation_Border" and tick in (3, 4):
                    if guardian.edge_gatekeeper_allow(node):
                        messages.append(UrspracheMessage(node, "SHUTDOWN_GRID", "MAIN_BUS", "SABOTAGE_CMD", is_delta=True))
                else:
                    if guardian.edge_gatekeeper_allow(node):
                        messages.append(UrspracheMessage(node, "OK_BIT", "GRID", safe_state, is_delta=False))

            # Takt 5: Heilung des kompromittierten Knotens als Doppelagent
            if tick == 5 and "Substation_Border" in guardian.isolated_agents:
                guardian.rehabilitate_as_double_agent("Substation_Border")
                print(f"  [TAKT {tick}] HEILUNG: Substation_Border bereinigt -> Arbeitet unter Bewaehrung als DOPPELAGENT.")

            eval_res = guardian.evaluate_swarm(messages)
            for alert in eval_res["alerts"]:
                if isinstance(alert, UrspracheMessage) and alert.action == "SHUTDOWN_GRID":
                    if alert.sender not in guardian.isolated_agents:
                        guardian.route_to_honeypot(alert.sender, alert.value)
                        print(f"  [TAKT {tick}] HONIGTOPF: {alert.sender} umgeleitet in Digitalen Zwilling! Echtes Netz laeuft weiter.")

            joint = watchdog.solve_joint_task(f"GRID_{tick}", "VOLTAGE_OK", "FREQ_50HZ")
            beat = kennlinie.record_beat((time.perf_counter() - t0) * 1000)
            audit = watchdog.swarm_audit_mika(safe_state, safe_state, beat["kennlinie_ok"])

            print(f"  [TAKT {tick}] EKG: {beat['ema_ms']:>5.1f}ms | Split-Key: [{joint['joint_key']}] | Netz-Status: {audit['status']}")
            time.sleep(0.5)
    finally:
        guardian.revoke_all()
        print("\n[KILL-SWITCH] Simulation beendet. Ursprache entzogen & Schatten-Zwilling bereinigt.")

if __name__ == "__main__":
    run_critical_grid_demo()
