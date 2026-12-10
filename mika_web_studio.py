import http.server
import socketserver
import subprocess
import urllib.parse
from mika_core.cell_guard import CellCheckpointGuard

PORT = 8888
DNA = CellCheckpointGuard().register_dna("MIKA_WEB_STUDIO", "LOCAL_BROWSER_UI_V1")

MODULES = {
    "doctor": ("MIKA System-Doktor", "mika_sys_doctor.py"),
    "radar":  ("MIKA Net-Radar", "mika_net_radar.py"),
    "bench":  ("MIKA Benchmark", "mika_benchmark.py"),
    "benchplus": ("MIKA Benchmark+", "mika_benchmark_plus.py"),
    "orbit":  ("3D-Kepler-Schaetzung", "mika_3d_orbital_physics.py"),
    "dialectic": ("Dialektik-Solver", "mika_dialectic_solver.py"),
    "triode":    ("Trioden-Labor", "mika_tube_triode.py"),
    "suite":     ("System-Optimierer", "mika_system_suite.py"),
    "care":      ("Fuersorge-Waechter", "mika_observer_sandbox.py")
}

class MikaStudioHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        run_key = params.get("run", [None])[0]
        output = "Waehle oben ein Modul per Klick aus, um die Live-Telemetrie auszufuehren."

        if run_key == "daemon_start":
            subprocess.Popen(["python3", "mika_daemon.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            output = "[OK] MIKA Hintergrund-Waechter (mika_daemon.py) im 1-Bit-Delta-Modus gestartet!"
        elif run_key == "daemon_stop":
            subprocess.run(["pkill", "-f", "mika_daemon.py"])
            output = "[KILL-SWITCH] MIKA Hintergrund-Waechter sauber & rueckstandsfrei beendet."
        elif run_key in MODULES:
            title, script = MODULES[run_key]
            res = subprocess.run(["python3", script], capture_output=True, text=True)
            output = res.stdout or res.stderr

        try:
            with open("mika_care_log.txt", "r", encoding="utf-8") as lf:
                tail = "".join(lf.readlines()[-8:])
            if tail:
                output += "\n\n--- LIVE-TAGEBUCH (mika_care_log.txt) ---\n" + tail
        except Exception:
            pass

        html = f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="UTF-8"><title>MIKA Web-Studio</title>
<style>
  body {{ background:#070b14; color:#e2e8f0; font-family:sans-serif; max-width:900px; margin:30px auto; padding:20px; }}
  h1 {{ color:#38bdf8; margin-bottom:4px; }}
  .btn {{ display:inline-block; background:#1e293b; color:#38bdf8; border:1px solid #38bdf8; padding:10px 16px; margin:6px 4px; border-radius:6px; text-decoration:none; font-weight:bold; }}
  .btn:hover {{ background:#38bdf8; color:#04101f; }}
  pre {{ background:#020617; color:#4ade80; padding:16px; border-radius:8px; border:1px solid #1e293b; overflow-x:auto; font-size:14px; }}
</style></head><body>
  <h1>MIKA WEB-STUDIO (DNA: {DNA[:8]})</h1>
  <p>Lokale Schaltzentrale &bull; Beenden im Terminal jederzeit mit <b>Strg + C</b> (Kill-Switch).</p>
  <div>
    <a class="btn" href="/?run=doctor">🩺 System-Doktor</a>
    <a class="btn" href="/?run=radar">📡 Net-Radar</a>
    <a class="btn" href="/?run=bench">⚡ Benchmark</a>
    <a class="btn" href="/?run=benchplus">🚀 Benchmark+</a>
    <a class="btn" href="/?run=orbit">🛰️ 3D-Kepler-Orbit</a>
    <a class="btn" href="/?run=dialectic">⚖️ Dialektik-Solver</a>
    <a class="btn" href="/?run=triode">💡 Trioden-Labor</a>
    <a class="btn" href="/?run=suite">🛡️ System-Optimierer</a>
    <a class="btn" href="/?run=care">👁️ Fuersorge-Waechter</a>
  </div>
  <h3>Live-Ausgabe:</h3>
  <pre>{output}</pre>
</body></html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

if __name__ == "__main__":
    print(f"=== MIKA WEB-STUDIO AKTIV AUF http://127.0.0.1:{PORT} (Beenden mit Strg+C) ===")
    with socketserver.TCPServer(("127.0.0.1", PORT), MikaStudioHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[KILL-SWITCH] MIKA Web-Studio sauber beendet.")
