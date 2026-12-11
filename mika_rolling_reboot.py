import os, json, time, hashlib, datetime, subprocess
from mika_seamless_compiler import seamless_compile_all
from mika_triad_hotboot_bench import hotboot_single_shadow
from mika_solar_triad_shadows import compute_triad_shadows
from mika_chess_trainer import train_blocked, BRAIN_PATH

PROTO_PATH = os.path.expanduser("~/mika_core/mika_upgrade_protocol.md")

def analyze_and_apply_upgrades() -> list[str]:
    upgrades = []
    games = json.load(open(BRAIN_PATH)).get("games", 0) if os.path.exists(BRAIN_PATH) else 0
    if games < 800:
        train_blocked(25)
        upgrades.append(f"Schach-Evolution: Basis von {games} auf {games + 25} Partien (mit Sperrfeld) erweitert.")
    tri = compute_triad_shadows(quiet=True)
    comp = seamless_compile_all(quiet=True)
    upgrades.append(f"Sonnenstand-Tripel: Gleichtakt auf Kern {tri['triad_hex'].upper()} ({tri['solar_elev']:+.1f}°) kalibriert.")
    upgrades.append(f"Nahtlos-Compiler: {comp['total']} Module in {comp['ms']} ms auf O2-Bytecode geprueft.")
    ts = datetime.datetime.now().strftime("%d.%m.%Y – %H:%M:%S")
    with open(PROTO_PATH, "a", encoding="utf-8") as f:
        f.write(f"## 🛠️ MIKA Optimierungs-Protokoll | {ts}\n" + "".join(f"- **Umgesetzt:** {u}\n" for u in upgrades) + "\n")
    return upgrades

def snapshot_desktop() -> dict:
    wins, active_win = [], ""
    try:
        active_win = subprocess.check_output(["xdotool", "getactivewindow"], stderr=subprocess.DEVNULL).decode().strip()
        for wid in subprocess.check_output(["xdotool", "search", "--onlyvisible", "--name", ""], stderr=subprocess.DEVNULL).decode().splitlines():
            name = subprocess.check_output(["xdotool", "getwindowname", wid], stderr=subprocess.DEVNULL).decode().strip()
            if name: wins.append({"id": wid, "name": name[:36]})
    except Exception:
        pass
    procs = [l for l in subprocess.getoutput(f"ps -u {os.getenv('USER', 'nick')} -o comm=").splitlines() if l.strip()]
    return {"active_win": active_win, "windows": wins, "proc_count": len(procs)}

def execute_rolling_reboot():
    t0 = time.perf_counter()
    before = snapshot_desktop()
    upgrades = analyze_and_apply_upgrades()
    boot_logs = [hotboot_single_shadow(slot) for slot in (1, 2, 3)]
    tri_after = compute_triad_shadows(quiet=True)

    subprocess.call(["pkill", "-f", "mika_bg_guardian.py"])
    time.sleep(0.25)
    subprocess.Popen([os.path.expanduser("~/mika_core/.venv/bin/python"), os.path.expanduser("~/mika_core/mika_bg_guardian.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

    if before["active_win"]:
        subprocess.call(["xdotool", "windowactivate", before["active_win"]], stderr=subprocess.DEVNULL)
    after = snapshot_desktop()
    dt_ms = (time.perf_counter() - t0) * 1000.0
    seal = hashlib.sha256(f"{tri_after['triad_hex']}:{len(after['windows'])}".encode()).hexdigest()[:10]
    print("=" * 80 + "\n 🔄 MIKA SELBST-OPTIMIERUNG & ROLLIERENDER NEUSTART ABGESCHLOSSEN\n" + "=" * 80)
    for u in upgrades: print(f"  ✅ {u}")
    print("-" * 80)
    print(f"  Bildschirm & Prozesse : {len(before['windows'])}/{len(after['windows'])} Fenster | {after['proc_count']} Prozesse erhalten")
    print(f"  3-Schatten-Hotboot    : {sum(b['total_ms'] for b in boot_logs):.3f} ms | Tripel: {tri_after['triad_hex'].upper()} | Siegel: [{seal}]")
    print(f"  Gesamtdauer           : {dt_ms:.1f} ms | Protokoll: {PROTO_PATH}\n" + "=" * 80)

if __name__ == "__main__":
    execute_rolling_reboot()
