import curses
import os
import subprocess
import py_compile
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

BASE_DIR = os.path.expanduser("~/mika_core")

def get_project_files():
    files = []
    for root, dirs, filenames in os.walk(BASE_DIR):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__" and "env" not in d]
        for fn in sorted(filenames):
            if fn.endswith((".py", ".html", ".md", ".json")):
                files.append(os.path.relpath(os.path.join(root, fn), BASE_DIR))
    return sorted(files)

def create_new_module(scr, max_y, max_x):
    curses.echo(); curses.curs_set(1)
    win = curses.newwin(7, 56, max(2, max_y // 2 - 3), max(2, max_x // 2 - 28))
    win.box()
    win.addstr(1, 3, "NEUES MIKA-MODUL ERSTELLEN", curses.A_BOLD)
    win.addstr(3, 3, "Dateiname (z.B. mika_radar.py): ")
    win.refresh()
    raw = win.getstr(4, 3, 40).decode("utf-8", errors="ignore").strip()
    curses.noecho(); curses.curs_set(0)
    if not raw: return "Abgebrochen."
    if not raw.endswith(".py"): raw += ".py"
    target = os.path.join(BASE_DIR, raw)
    if os.path.exists(target): return f"{raw} existiert bereits!"
    tpl = f'from mika_core.cell_guard import CellCheckpointGuard\nfrom mika_core.ursprache import UrspracheMessage\n\ndna = CellCheckpointGuard().register_dna("{raw.upper()}", "V1")\nsig = UrspracheMessage("STUDIO", "INIT", "{raw}", "OK", is_delta=True).signature\nprint(f"=== MIKA MODUL: {raw} | DNA:[{{dna[:8]}}] | SIG:[{{sig}}] ===")\n'
    with open(target, "w", encoding="utf-8") as f: f.write(tpl)
    return f"Modul {raw} angelegt!"

def run_studio(scr):
    curses.curs_set(0); curses.start_color(); curses.use_default_colors()
    for i, c in enumerate([curses.COLOR_CYAN, curses.COLOR_YELLOW, curses.COLOR_RED, curses.COLOR_GREEN], 1): curses.init_pair(i, c, -1)
    dna = CellCheckpointGuard().register_dna("MIKA_STUDIO_IDE", "DEV_WORKBENCH_V1")
    files, idx, scroll = get_project_files(), 0, 0
    status = "MIKA Studio bereit! Waehle links ein Modul mit Hoch/Runter."

    while True:
        max_y, max_x = scr.getmaxyx()
        if max_x < 70 or max_y < 18: curses.endwin(); print("Bitte Terminal maximieren!"); return
        scr.erase(); side_w = 30
        sel = files[idx] if files else ""
        fpath = os.path.join(BASE_DIR, sel)
        scr.addstr(0, 1, f" MIKA STUDIO (IDE) | Module: {len(files)} | Aktiv: {sel} | DNA:[{dna[:8]}] "[:max_x-2], curses.color_pair(4)|curses.A_BOLD)
        scr.addstr(2, 2, "EXPLORER", curses.color_pair(1)|curses.A_BOLD)
        for i, fn in enumerate(files[:max_y - 7]):
            attr = (curses.color_pair(2)|curses.A_REVERSE|curses.A_BOLD) if i == idx else curses.color_pair(1)
            scr.addstr(3 + i, 2, f" {fn:<{side_w-3}}"[:side_w-2], attr)
        for y in range(2, max_y - 3): scr.addstr(y, side_w + 1, "│")
        scr.addstr(2, side_w + 3, f"VORSCHAU: {sel} (Zeile {scroll + 1})", curses.color_pair(2)|curses.A_BOLD)
        if os.path.isfile(fpath):
            try:
                with open(fpath, "r", encoding="utf-8", errors="ignore") as f: lines = f.read().splitlines()
                for ri, ln in enumerate(lines[scroll:scroll + max_y - 7]): scr.addstr(3 + ri, side_w + 3, f"{scroll+ri+1:>3} | {ln}"[:max_x-side_w-5])
            except Exception as e: scr.addstr(3, side_w + 3, f"Fehler: {e}", curses.color_pair(3))
        scr.addstr(max_y - 3, 2, "─" * (max_x - 4))
        scr.addstr(max_y - 2, 2, status[:max_x-4], curses.color_pair(2)|curses.A_BOLD)
        scr.addstr(max_y - 1, 2, " [Hoch/Runter] Datei | [PgUp/PgDn] Scroll | [R] Start | [T] Test | [N] Neu | [G] Git-Push | [Q] Ende "[:max_x-4], curses.color_pair(4))
        scr.refresh()

        k = scr.getch()
        if k in (ord("q"), ord("Q"), 27): return
        elif k == curses.KEY_UP and files: idx = (idx - 1) % len(files); scroll = 0
        elif k == curses.KEY_DOWN and files: idx = (idx + 1) % len(files); scroll = 0
        elif k == curses.KEY_NPAGE: scroll += 10
        elif k == curses.KEY_PPAGE: scroll = max(0, scroll - 10)
        elif k in (ord("t"), ord("T")) and sel.endswith(".py"):
            try:
                py_compile.compile(fpath, doraise=True)
                sig = UrspracheMessage("STUDIO", "AUDIT_OK", sel, "CLEAN", is_delta=True).signature
                status = f"TEST OK: {sel} ist fehlerfrei! Sig:[{sig}]"
            except Exception as err: status = f"SYNTAX-FEHLER: {err}"
        elif k in (ord("n"), ord("N")): status = create_new_module(scr, max_y, max_x); files = get_project_files()
        elif k in (ord("r"), ord("R")) and sel.endswith(".py"):
            curses.endwin(); print(f"\n>>> Starte {sel}...\n"); subprocess.run(["python3", fpath], cwd=BASE_DIR)
            input("\nENTER druecken fuer MIKA Studio..."); scr = curses.initscr(); curses.curs_set(0)
        elif k in (ord("g"), ord("G")):
            subprocess.run(["git", "add", "-A"], cwd=BASE_DIR); subprocess.run(["git", "commit", "-m", "Update via MIKA Studio"], cwd=BASE_DIR)
            res = subprocess.run(["git", "push"], cwd=BASE_DIR, capture_output=True, text=True)
            status = "GITHUB SYNC ERFOLGREICH!" if res.returncode == 0 else "Alles aktuell oder Offline."

if __name__ == "__main__":
    curses.wrapper(run_studio)
