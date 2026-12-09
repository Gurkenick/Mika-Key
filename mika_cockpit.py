import curses
import os
import time
import shutil
from collections import deque

from mika_core.ursprache import UrspracheMessage
from mika_core.swarm_honeypot import SwarmGuardian
from mika_core.tangent_engine import TangentOptimizer
from mika_core.proton_adapter import ProtonBridge
from mika_core.split_watchdog import TaktKennlinie, SplitTaskGuardian

def read_linux_sensors():
    load1, _, _ = os.getloadavg()
    mem_total, mem_avail = 1, 1
    try:
        with open("/proc/meminfo", "r") as f:
            for line in f:
                if line.startswith("MemTotal:"):
                    mem_total = int(line.split()[1])
                elif line.startswith("MemAvailable:"):
                    mem_avail = int(line.split()[1])
    except Exception:
        pass
    ram_used_pct = 100.0 * (1.0 - (mem_avail / max(mem_total, 1)))

    temp_c = "N/A"
    try:
        for zone in sorted(os.listdir("/sys/class/thermal")):
            if zone.startswith("thermal_zone"):
                t_path = f"/sys/class/thermal/{zone}/temp"
                if os.path.exists(t_path):
                    val = int(open(t_path).read().strip()) / 1000.0
                    if 15.0 < val < 115.0:
                        temp_c = f"{val:.1f}C"
                        break
    except Exception:
        pass
    return {"load": round(load1, 2), "ram_pct": round(ram_used_pct, 1), "temp": temp_c}

def run_cockpit(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_GREEN, -1)
    curses.init_pair(2, curses.COLOR_YELLOW, -1)
    curses.init_pair(3, curses.COLOR_RED, -1)
    curses.init_pair(4, curses.COLOR_CYAN, -1)

    guardian = SwarmGuardian(max_msgs_per_tick=2)
    tangent_engine = TangentOptimizer(baseline_val=150.0)
    proton = ProtonBridge()
    kennlinie = TaktKennlinie(upper_tangent_ms=60.0)
    watchdog = SplitTaskGuardian()

    alpha = [("IDLE", 150.0, 100.0), ("FPS60", 128.0, 98.0), ("UV_SAFE", 110.0, 97.0), ("SLEEP_PFX", 96.0, 95.0), ("EXTREME", 54.0, 42.0)]
    omega = [("LOAD", 150.0, 100.0), ("UNLIM", 185.0, 94.0), ("IO_FLOOD", 210.0, 88.0), ("SHADER", 255.0, 76.0), ("SPIKE", 340.0, 25.0)]
    t_opt = tangent_engine.compute_tangent(alpha, omega)

    logs = deque(maxlen=8)
    logs.append("[INIT] MIKA Live-Cockpit gestartet. Ursprache aktiv.")

    tick = 0
    spam_burst = 0
    saboteur_tick = 0
    total_spam_blocked = 0

    try:
        while True:
            t_start = time.perf_counter()
            tick += 1
            guardian.reset_tick_gatekeeper()

            key = stdscr.getch()
            if key in (ord('q'), ord('Q'), 27):
                break
            elif key in (ord('s'), ord('S')):
                spam_burst = 3
                logs.append(f"[TAKT {tick:03d}] TEST: 50.000 Spam-Pakete gestartet!")
            elif key in (ord('a'), ord('A')):
                saboteur_tick = 4
                logs.append(f"[TAKT {tick:03d}] TEST: Saboteur greift kernel.sys an!")

            sensors = read_linux_sensors()
            patient = proton.tangent_scan_prefix("1203620")
            compat_dir = os.path.join(proton.steam_apps, "compatdata") if proton.steam_apps else ""
            pfx_count = len(os.listdir(compat_dir)) if compat_dir and os.path.exists(compat_dir) else 0
            free_gb = (shutil.disk_usage(proton.steam_apps)[2] // (2**30)) if proton.steam_apps else 0

            base_state = f"PFX:{pfx_count}|HASH:{patient.get('tangent_hash', 'NONE')}"
            messages = []

            for i in range(998):
                sender = f"Ag_{i}"
                if guardian.edge_gatekeeper_allow(sender):
                    messages.append(UrspracheMessage(sender, "OK_BIT", "PROTON", base_state, is_delta=False))

            if spam_burst > 0:
                for s in range(50000):
                    if guardian.edge_gatekeeper_allow("Ag_Spammer"):
                        messages.append(UrspracheMessage("Ag_Spammer", "FLOOD", "BUS", f"NOISE_{s}", is_delta=True))
                    else:
                        total_spam_blocked += 1
                spam_burst -= 1

            if saboteur_tick > 1:
                if guardian.edge_gatekeeper_allow("Ag_Saboteur"):
                    messages.append(UrspracheMessage("Ag_Saboteur", "OVERWRITE", "kernel.sys", "BAD_PAYLOAD", is_delta=True))
                saboteur_tick -= 1
            elif saboteur_tick == 1:
                guardian.rehabilitate_as_double_agent("Ag_Saboteur")
                logs.append(f"[TAKT {tick:03d}] HEILUNG: Ag_Saboteur rehabilitiert -> DOPPELAGENT.")
                saboteur_tick = 0

            eval_res = guardian.evaluate_swarm(messages)
            for alert in eval_res["alerts"]:
                if isinstance(alert, UrspracheMessage) and alert.action == "OVERWRITE":
                    if alert.sender not in guardian.isolated_agents:
                        guardian.route_to_honeypot(alert.sender, alert.value)
                        logs.append(f"[TAKT {tick:03d}] HONIGTOPF: {alert.sender} still isoliert!")

            joint = watchdog.solve_joint_task(f"T_{tick}", "PFAD_OK", patient.get("tangent_hash", "OK"))
            elapsed_ms = (time.perf_counter() - t_start) * 1000
            beat = kennlinie.record_beat(elapsed_ms)
            audit = watchdog.swarm_audit_mika(base_state, base_state, beat["kennlinie_ok"])

            stdscr.erase()
            max_y, max_x = stdscr.getmaxyx()

            header = f" MIKA CORE LIVE-COCKPIT | TAKT: {tick:04d} | STATUS: {'EINKLANG' if audit['approved'] else 'VETO'} "
            stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
            stdscr.addstr(0, 0, header[:max_x-1])
            stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)

            ekg_len = min(30, max(1, int(beat["ema_ms"])))
            ekg_str = "#" * ekg_len
            ekg_color = curses.color_pair(1) if beat["kennlinie_ok"] else curses.color_pair(3)
            stdscr.addstr(2, 2, f"TAKT-KENNLINIE (EMA): {beat['ema_ms']:>5.1f} ms (Roh: {beat['raw_ms']:>5.1f} ms) ")
            stdscr.attron(ekg_color)
            stdscr.addstr(2, 48, ekg_str[:max(1, max_x - 50)])
            stdscr.attroff(ekg_color)

            stdscr.addstr(4, 2, "=== LINUX HARDWARE & TANGENTE ===", curses.A_BOLD)
            stdscr.addstr(5, 4, f"CPU Load (1m)   : {sensors['load']} | Temp: {sensors['temp']}")
            stdscr.addstr(6, 4, f"RAM Auslastung  : {sensors['ram_pct']}%")
            stdscr.addstr(7, 4, f"Tangenten-Punkt : {t_opt['tangent_point']} W (Ersparnis: -{t_opt['net_savings']} W)")
            stdscr.addstr(8, 4, f"Split-Key       : [{joint['joint_key']}]")

            col2 = max(45, max_x // 2)
            if max_x > 75:
                stdscr.addstr(4, col2, "=== STEAM & PROTON ('DIE BRILLE') ===", curses.A_BOLD)
                stdscr.addstr(5, col2 + 2, f"Proton-Prefixes : {pfx_count} aktive Umgebungen")
                stdscr.addstr(6, col2 + 2, f"Freier Speicher : {free_gb} GB")
                stdscr.addstr(7, col2 + 2, f"Patient 1203620 : {patient.get('proton_version')} ({patient.get('scan_ms')} ms)")
                stdscr.addstr(8, col2 + 2, f"Edge-Gatekeeper : {total_spam_blocked:,} Spam-Pakete geblockt")

            if guardian.isolated_agents:
                hp_status = f"ISOLIERT IM HONIGTOPF: {list(guardian.isolated_agents)}"
            elif guardian.probation_agents:
                hp_status = f"DOPPELAGENT (BEWAEHRUNG): {list(guardian.probation_agents)}"
            else:
                hp_status = "ALLE 1.000 AGENTEN IM EINKLANG"

            stdscr.addstr(10, 2, "=== SCHWARM- & HONIGTOPF-STATUS ===", curses.A_BOLD)
            stdscr.attron(curses.color_pair(2) if guardian.isolated_agents else curses.color_pair(1))
            stdscr.addstr(11, 4, hp_status[:max_x-6])
            stdscr.attroff(curses.color_pair(2) if guardian.isolated_agents else curses.color_pair(1))

            stdscr.addstr(13, 2, "=== URSPRACHE LIVE-LOGBUCH ===", curses.A_BOLD)
            for idx, entry in enumerate(logs):
                if 14 + idx < max_y - 2:
                    stdscr.addstr(14 + idx, 4, entry[:max_x-6])

            footer = " STEUERUNG: [S] 50k Spam-Test | [A] Saboteur -> Honigtopf | [Q / ESC] ZENTRALER KILL-SWITCH "
            if max_y > 16:
                stdscr.attron(curses.A_REVERSE)
                stdscr.addstr(max_y - 1, 0, footer[:max_x-1])
                stdscr.attroff(curses.A_REVERSE)

            stdscr.refresh()
            time.sleep(0.5)
    finally:
        guardian.revoke_all()

if __name__ == "__main__":
    curses.wrapper(run_cockpit)
            for idx, entry in enumerate(logs):
                if 14 + idx < max_y - 2:
                    stdscr.addstr(14 + idx, 4, entry[:max_x-6])

            footer = " [C] Zellschutz | [S] 50k Spam | [A] Honigtopf | [P] Phagozyten | [Q] KILL-SWITCH "
            if max_y > 16:
                stdscr.attron(curses.A_REVERSE)
                stdscr.addstr(max_y - 1, 0, footer[:max_x-1])
                stdscr.attroff(curses.A_REVERSE)

            stdscr.refresh()
            time.sleep(0.5)
    finally:
        guardian.revoke_all()
        phagocytes.purge_vault()

if __name__ == "__main__":
    curses.wrapper(run_cockpit)
    print("[KILL-SWITCH AKTIVIERT] Vereintes MIKA Cockpit beendet.")
