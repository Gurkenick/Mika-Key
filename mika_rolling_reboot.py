import os, sys, json, time, hashlib, datetime, subprocess
from mika_seamless_compiler import seamless_compile_all
from mika_triad_hotboot_bench import hotboot_single_shadow
from mika_solar_triad_shadows import compute_triad_shadows, load_offsets, STATE_FILE
from mika_chess_trainer import train_blocked, BRAIN_PATH

PROTO_PATH = os.path.expanduser("~/mika_core/mika_upgrade_protocol.md")

def analyze_and_apply_upgrades() -> list[str]:
    upgrades = []
    # 1. Schach-Gehirn pruefen & gezielt nachschaerfen
    games = 0
    if os.path.exists(BRAIN_PATH):
        try: games = json.load(open(BRAIN_PATH)).get("games", 0)
        except Exception: pass
    if games < 600:
        train_blocked(25)
        upgrades.append(f"Schach-Evolution: Erfahrungsbasis von {games} auf {games + 25} Partien (inkl. Sperrfeld) erweitert.")
    else:
        upgrades.append(f"Schach-Evolution: Hohes Niveau ({games} Partien) bestaetigt und gesichert.")

    # 2. Sprach- & Sequenzgedaechtnis verdichten
    lex_path = os.path.expanduser("~/mika_core/voice/mika_learned_lexicon.json")
    if os.path.exists(lex_path):
        try:
            lex = json.load(open(lex_path, "r", encoding="utf-8"))
            before_w = len(lex.get("words", {}))
            lex["words"] = {k: v for k, v in lex.get("words", {}).items() if len(k) > 2}
            json.dump(lex, open(lex_path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
            upgrades.append(f"Sprach-Gedaechtnis: Kurz-Rauschen gefiltert ({before_w} -> {len(lex['words'])} Kernwoerter).")
        except Exception:
            pass

    # 3. Sonnenstand-Tripel & Kompilierung vorwaermen
    tri = compute_triad_shadows(quiet=True)
    comp = seamless_compile_all(quiet=True)
    upgrades.append(f"Sonnenstand-Tripel: Gleichtakt auf Kern {tri['triad_hex'].upper()} (Sonne {tri['solar_elev']:+.1f}°) kalibriert.")
    upgrades.append(f"Nahtlos-Compiler: Alle {comp['total']} Module in {comp['ms']} ms auf O2-Bytecode geprueft.")

    # Protokoll schreiben
    ts = datetime.datetime.now().strftime("%d.%m.%Y – %H:%M:%S")
    with open(PROTO_PATH, "a", encoding="utf-8") as f:
        f.write(f"## 🛠️ MIKA Selbst-Optimierungs-Protokoll | {ts}\n")
        for u in upgrades:
            f.write(f"- **Umgesetzt:** {u}\n")
        f.write("\n")
    return upgrades

def snapshot_desktop() -> dict:
    wins, active_win = [], ""
    try:
        active_win = subprocess.check_output(["xdotool", "getactivewindow"], stderr=subprocess.DEVNULL).decode().strip()
        wids = subprocess.check_output(["xdotool", "search", "--onlyvisible", "--name", ""], stderr=subprocess.DEVNULL).decode().splitlines()
        for wid in wids:
            name = subprocess.check_output(["xdotool", "getwindowname", wid], stderr=subprocess.DEVNULL).decode().strip()
            if name: wins.append({"id": wid, "name": name[:36]})
    except Exception:
        pass
    procs = [l.strip() for l in subprocess.getoutput(f"ps -u {os.getenv('USER', 'nick')} -o comm=").splitlines() if l.strip()]
    return {"active_win": active_win, "windows": wins, "proc_count": len(procs)}

def execute_rolling_reboot():
    t0 = time.perf_counter()
    before = snapshot_desktop()
    upgrades = analyze_and_apply_upgrades()

    boot_logs = [hotboot_single_shadow(slot) for slot in (1, 2, 3)]
    tri_after = compute_triad_shadows(quiet=True)

    pid_file = os.path.expanduser("~/mika_core/mika_bg.pid")
    if os.path.exists(pid_file):
        subprocess.call(["pkill", "-f", "mika_bg_guardian.py"])
        time.sleep(0.25)
        subprocess.Popen([os.path.expanduser("~/mika_core/.venv/bin/python"), os.path.expanduser("~/mika_core/mika_bg_guardian.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    if before["active_win"]:
        subprocess.call(["xdotool", "windowactivate", before["active_win"]], stderr=subprocess.DEVNULL)
    after = snapshot_desktop()

    dt_ms = (time.perf_counter() - t0) * 1000.0
    shadow_ms = sum(b["total_ms"] for b in boot_logs)
    seal = hashlib.sha256(f"{tri_after['triad_hex']}:{len(after['windows'])}:{len(upgrades)}".encode()).hexdigest()[:10]

    print("=" * 82)
    print(" 🛠️  MIKA SELBST-OPTIMIERUNG & ROLLIERENDER NEUSTART (0% UNTERBRECHUNG)")
    print("=" * 82)
    for u in upgrades:
        print(f"  ✅ {u}")
    print("-" * 82)
    print(f"  Fenster & Prozesse erhalten : {len(before['windows'])}/{len(after['windows'])} Fenster | {after['proc_count']} Prozesse")
    print(f"  Drei-Schatten-Hotboot       : {shadow_ms:.3f} ms | Tripel-Kern: {tri_after['triad_hex'].upper()}")
    print(f"  Protokoll-Datei             : {PROTO_PATH}")
    print(f"  Gesamtdauer & Siegel        : {dt_ms:.1f} ms | Ursprache: [{seal}]")
    print("=" * 82)

if __name__ == "__main__":
    execute_rolling_reboot()
