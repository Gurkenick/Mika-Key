import os
import re
import hashlib
import subprocess
import time
from datetime import datetime
from mika_core.ursprache import UrspracheMessage
from mika_core.split_watchdog import TaktKennlinie

class MikaGitHubSync:
    def __init__(self, repo_dir="~/mika_core", interval_sec=300):
        self.repo_dir = os.path.expanduser(repo_dir)
        self.interval = interval_sec
        self.kennlinie = TaktKennlinie(upper_tangent_ms=2500.0)
        self.active = True

    def _run_git(self, args: list) -> tuple:
        res = subprocess.run(
            ["git"] + args,
            cwd=self.repo_dir,
            capture_output=True,
            text=True
        )
        return res.returncode == 0, res.stdout.strip(), res.stderr.strip()

    def scan_work_leads(self) -> list:
        # Durchsucht das Repository nach offenen Arbeitsansaetzen fuer parallele Entwickler
        leads = []
        pattern = re.compile(r'#\s*(TODO|IDEA|NEXT|OPEN)\s*:?\s*(.+)', re.IGNORECASE)

        for root, dirs, files in os.walk(self.repo_dir):
            dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", ".venv"}]
            for fname in sorted(files):
                if not fname.endswith((".py", ".md")) or fname in {"WORK_BOARD.md", "github_sync_agent.py"}:
                    continue
                fpath = os.path.join(root, fname)
                rel_path = os.path.relpath(fpath, self.repo_dir)
                try:
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                        for line_no, line in enumerate(f, 1):
                            match = pattern.search(line)
                            if match:
                                tag = match.group(1).upper()
                                desc = match.group(2).strip()
                                task_id = hashlib.sha256(f"{rel_path}:{line_no}:{desc}".encode()).hexdigest()[:6]
                                leads.append({
                                    "id": task_id,
                                    "tag": tag,
                                    "file": rel_path,
                                    "line": line_no,
                                    "desc": desc
                                })
                except Exception:
                    pass
        return leads

    def update_work_board(self, leads: list):
        board_path = os.path.join(self.repo_dir, "WORK_BOARD.md")
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lines = [
            "# MIKA Core – Aktive Arbeitsansätze (Parallel-Board)",
            "",
            f"*Automatisch generiert von MIKA Sync-Agent | Letzter Scan: {ts}*",
            "",
            "Dieses Board listet offene Architektur- und Entwicklungsansätze auf, damit mehrere Entwickler oder Agenten parallel an unabhängigen Modulen arbeiten können.",
            "",
            "| Task-ID | Typ | Modul / Datei | Zeile | Arbeitsansatz |",
            "| :--- | :--- | :--- | :--- | :--- |"
        ]

        if not leads:
            lines.append("| `000000` | `INFO` | *Alle Module* | - | Keine offenen Markierungen gefunden – bereit für neue Ideen (`# IDEA:` oder `# TODO:`). |")
        else:
            for item in leads:
                lines.append(f"| `{item['id']}` | **{item['tag']}** | `{item['file']}` | {item['line']} | {item['desc']} |")

        lines.extend([
            "",
            "## Empfohlene parallele Arbeitspakete (Architektur-Roadmap)",
            "- **[Track A – Hotel & Enterprise Adapter]:** Übersetzer für RFID/NFC-Schließsysteme und duale Kreditkarten-Validierung (`SplitTaskGuardian`).",
            "- **[Track B – Hardware-Tangenten]:** Direkte Anbindung echter GPU/CPU-Watt-Sensoren unter Linux (`nvidia-smi` / `hwmon`) für `tangent_engine.py`.",
            "- **[Track C – Multi-Library Steam]:** Einlesen der `libraryfolders.vdf` für mehrere Festplatten in `proton_adapter.py`.",
            "- **[Track D – Persistenter Immunitäts-Tresor]:** Verschlüsselte Speicherung gelernten Honigtopf-Wissens über Neustarts hinweg."
        ])

        new_content = "\n".join(lines) + "\n"
        if os.path.exists(board_path):
            with open(board_path, "r", encoding="utf-8") as f:
                old_content = f.read()
            # Ignoriere reine Zeitstempel-Unterschiede, wenn sich die Tasks nicht geaendert haben
            old_body = "\n".join(old_content.splitlines()[4:])
            new_body = "\n".join(new_content.splitlines()[4:])
            if old_body == new_body:
                return False

        with open(board_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        return True

    def sync_once(self) -> dict:
        t0 = time.perf_counter()
        if not self.active or os.path.exists(os.path.join(self.repo_dir, "KILL_SWITCH")):
            return {"status": "STOPPED", "msg": "Kill-Switch aktiv. Upload verweigert."}

        # 1. Arbeitsansaetze scannen & Parallel-Board aktualisieren
        leads = self.scan_work_leads()
        self.update_work_board(leads)

        # 2. Delta-Check durchfuehren
        ok, changes, err = self._run_git(["status", "--porcelain"])
        if not ok:
            return {"status": "ERROR", "msg": f"Git-Fehler: {err}"}

        if not changes:
            beat = self.kennlinie.record_beat((time.perf_counter() - t0) * 1000)
            msg = UrspracheMessage("Sync_Agent", "OK_BIT", "GITHUB", "NO_DELTA", is_delta=False)
            return {"status": "EINKLANG", "msg": f"Kein Delta ({len(leads)} Arbeitsansaetze aktiv | {beat['ema_ms']}ms) | Sig:{msg.signature}"}

        # 3. Delta erkannt -> Commit & Push
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._run_git(["add", "."])
        c_ok, _, c_err = self._run_git(["commit", "-m", f"Mika Auto-Sync ({len(leads)} Arbeitsansaetze): {ts}"])
        if not c_ok:
            return {"status": "WARN", "msg": f"Commit uebersprungen: {c_err}"}

        p_ok, _, p_err = self._run_git(["push", "origin", "main"])
        beat = self.kennlinie.record_beat((time.perf_counter() - t0) * 1000)

        if p_ok:
            msg = UrspracheMessage("Sync_Agent", "PUSH_OK", "GITHUB", ts, is_delta=True)
            return {"status": "UPLOADED", "msg": f"Upload + {len(leads)} Arbeitsansaetze gesichert ({beat['ema_ms']}ms) | Sig:{msg.signature}"}
        else:
            return {"status": "RETRY", "msg": f"Lokal committet ({len(leads)} Ansaetze), Push wartet auf GitHub-Remote."}

    def run_daemon(self):
        print(f"=== MIKA AUTO-SYNC & PARALLEL-BOARD AKTIV (Intervall: {self.interval}s) ===")
        try:
            while self.active:
                now = datetime.now().strftime("%H:%M:%S")
                res = self.sync_once()
                print(f"  [{now}] [{res['status']:<8}] {res['msg']}")
                time.sleep(self.interval)
        except KeyboardInterrupt:
            print("\n[KILL-SWITCH] Auto-Sync-Agent sauber beendet.")

if __name__ == "__main__":
    agent = MikaGitHubSync(interval_sec=300)
    # Einmaliger Sofort-Test beim Start
    agent.run_daemon()
