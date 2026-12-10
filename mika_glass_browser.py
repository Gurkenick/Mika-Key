import re
import time
import html
import urllib.request
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

PORT = 8910
DNA = CellCheckpointGuard().register_dna("MIKA_GLASS_BROWSER", "TRANSPARENT_VISION_V1")
PAGE_ECHO_CACHE = {}

def inspect_and_purify_url(target_url: str) -> dict:
    t0 = time.perf_counter()
    if not target_url.startswith(("http://", "https://")):
        target_url = "https://" + target_url

    if target_url in PAGE_ECHO_CACHE:
        cached = PAGE_ECHO_CACHE[target_url].copy()
        cached["mode"] = "1BIT_DELTA (Aus Echo-Gedaechtnis)"
        cached["ms"] = round((time.perf_counter() - t0) * 1000.0, 2)
        return cached

    req = urllib.request.Request(target_url, headers={"User-Agent": "MIKA-Glass-Browser/1.0"})
    with urllib.request.urlopen(req, timeout=6) as resp:
        raw_html = resp.read().decode("utf-8", errors="ignore")

    raw_kb = round(len(raw_html) / 1024.0, 1)

    # 1. Roentgen-Analyse: Zaehle Skripte, Tracker & versteckte Elemente
    scripts_found = len(re.findall(r"<script\b", raw_html, flags=re.IGNORECASE))
    trackers_found = len(re.findall(r"(analytics|doubleclick|gtag|pixel|tracking|adservice)", raw_html, flags=re.IGNORECASE))

    # 2. Ballast entfernen -> Nur reiner Inhalt & echte Links bleiben uebrig
    clean_html = re.sub(r"<script.*?>.*?</script>", "", raw_html, flags=re.DOTALL | re.IGNORECASE)
    clean_html = re.sub(r"<style.*?>.*?</style>", "", clean_html, flags=re.DOTALL | re.IGNORECASE)

    title_match = re.search(r"<title>(.*?)</title>", clean_html, flags=re.DOTALL | re.IGNORECASE)
    title = html.unescape(title_match.group(1).strip()) if title_match else target_url

    # Extrahiere saubere Absaetze & Ueberschriften
    blocks = re.findall(r"<(?:h1|h2|h3|p|li)[^>]*>(.*?)</(?:h1|h2|h3|p|li)>", clean_html, flags=re.DOTALL | re.IGNORECASE)
    pure_lines = []
    for b in blocks:
        txt = re.sub(r"<[^>]+>", " ", b)
        txt = html.unescape(" ".join(txt.split())).strip()
        if len(txt) > 25:
            pure_lines.append(txt)
        if len(pure_lines) >= 28:
            break

    pure_kb = round(sum(len(x) for x in pure_lines) / 1024.0, 1)
    saved_pct = round(max(0.0, (1.0 - (pure_kb / max(0.1, raw_kb))) * 100.0), 1)
    dt_ms = round((time.perf_counter() - t0) * 1000.0, 1)
    sig = UrspracheMessage("GLASS_BROWSER", "XRAY_PURIFIED", target_url[:24], f"SAVED:{saved_pct}%", is_delta=True).signature

    result = {
        "url": target_url,
        "title": title,
        "raw_kb": raw_kb,
        "pure_kb": pure_kb,
        "saved_pct": saved_pct,
        "scripts": scripts_found,
        "trackers": trackers_found,
        "lines": pure_lines if pure_lines else ["Keine reinen Textbloecke gefunden – Seite nutzt nur Skripte."],
        "ms": dt_ms,
        "mode": "LIVE X-RAY SCAN",
        "sig": sig
    }
    PAGE_ECHO_CACHE[target_url] = result
    return result

BROWSER_TEMPLATE = """<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8" />
  <title>MIKA Glas-Browser (Transparenter Web-Durchblick)</title>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; margin: 0; padding: 20px; background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 55%, #fefce8 100%); color: #0f172a; }
    .glass-bar { background: rgba(255, 255, 255, 0.88); backdrop-filter: blur(12px); border: 1px solid #bae6fd; border-radius: 16px; padding: 16px 20px; box-shadow: 0 8px 28px rgba(2,132,199,0.12); max-width: 960px; margin: 0 auto 18px auto; }
    .nav-row { display: flex; gap: 10px; margin-top: 10px; }
    input[type=text] { flex: 1; padding: 12px 14px; border-radius: 10px; border: 1px solid #7dd3fc; font-size: 1rem; background: #fff; }
    button { padding: 12px 20px; border-radius: 10px; border: none; background: #0284c7; color: #fff; font-weight: bold; font-size: 1rem; cursor: pointer; }
    .xray-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-top: 14px; }
    .xray-box { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; padding: 10px; text-align: center; }
    .xray-val { font-size: 1.15rem; font-weight: bold; color: #0369a1; }
    .content-glass { background: rgba(255, 255, 255, 0.94); border: 1px solid #bae6fd; border-radius: 16px; padding: 24px; max-width: 960px; margin: 0 auto; box-shadow: 0 8px 28px rgba(2,132,199,0.08); }
    p.clean-line { line-height: 1.6; padding: 8px 12px; border-left: 3px solid #38bdf8; background: #f8fafc; border-radius: 0 8px 8px 0; margin: 10px 0; }
    .presets a { display: inline-block; margin-right: 10px; margin-top: 8px; color: #0284c7; text-decoration: none; font-size: 0.9rem; font-weight: 600; }
  </style>
</head>
<body>
  <div class="glass-bar">
    <div style="display:flex; justify-content:space-between; align-items:center;">
      <strong style="font-size:1.2rem; color:#0369a1;">🔮 MIKA Glas-Browser (Eigener 165-Hz-Browser)</strong>
      <span style="font-size:0.85rem; color:#0284c7;">DNA: __DNA__ | Status: Durchsichtig & Tracker-frei</span>
    </div>
    <form class="nav-row" method="GET" action="/">
      <input type="text" name="url" value="__URL__" placeholder="Webseite eingeben (z. B. https://wikipedia.org)..." />
      <button type="submit">🔍 Durchleuchten</button>
    </form>
    <div class="presets">
      Schnell-Durchblick:
      <a href="/?url=https://github.com">🏠 Dein Mika-Key Repo</a>
      <a href="/?url=https://wikipedia.org">💨 Wikipedia: Windkessel</a>
      <a href="/?url=https://wikipedia.org">🦠 Wikipedia: Bakteriophagen</a>
    </div>
    <div class="xray-grid">
      <div class="xray-box"><div>Skripte / Tracker</div><div class="xray-val">__SCRIPTS__ / __TRACKERS__</div></div>
      <div class="xray-box"><div>Ballast entfernt</div><div class="xray-val">__SAVED__ %</div></div>
      <div class="xray-box"><div>Reiner Inhalt</div><div class="xray-val">__PURE_KB__ KB</div></div>
      <div class="xray-box"><div>Tempo / Modus</div><div class="xray-val">__MS__ ms</div></div>
    </div>
  </div>
  <div class="content-glass">
    <h2 style="margin-top:0; color:#0f172a;">__TITLE__</h2>
    <div style="font-size:0.82rem; color:#64748b; margin-bottom:14px;">Modus: __MODE__ | Ursprache-Signatur: [__SIG__]</div>
    __BODY__
  </div>
</body>
</html>"""

class GlassBrowserHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        target = params.get("url", ["https://github.com"])[0]

        try:
            data = inspect_and_purify_url(target)
            body_html = "".join(f'<p class="clean-line">{html.escape(line)}</p>' for line in data["lines"])
        except Exception as exc:
            data = {"url": target, "title": "Hinweis beim Durchleuchten", "scripts": 0, "trackers": 0, "saved_pct": 0, "pure_kb": 0, "ms": 0, "mode": "FEHLER", "sig": "ERR"}
            body_html = f'<p class="clean-line">Konnte Adresse nicht abrufen: {html.escape(str(exc))}</p>'

        page = (
            BROWSER_TEMPLATE
            .replace("__DNA__", DNA[:8])
            .replace("__URL__", html.escape(data["url"]))
            .replace("__SCRIPTS__", str(data["scripts"]))
            .replace("__TRACKERS__", str(data["trackers"]))
            .replace("__SAVED__", str(data["saved_pct"]))
            .replace("__PURE_KB__", str(data["pure_kb"]))
            .replace("__MS__", str(data["ms"]))
            .replace("__TITLE__", html.escape(data["title"]))
            .replace("__MODE__", html.escape(data["mode"]))
            .replace("__SIG__", html.escape(data["sig"]))
            .replace("__BODY__", body_html)
        ).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page)

def launch_mika_glass_browser():
    url = f"http://127.0.0.1:{PORT}/?url=https://github.com"
    print("=========================================================================")
    print(f" 🔮 MIKA GLAS-BROWSER GESTARTET (TRANSPARENTER WEB-DURCHBLICK) | [{DNA[:8]}]")
    print("=========================================================================")
    print(f"  Monitor-Adresse : {url}")
    print("  Funktion        : Durchleuchtet Webseiten, entfernt Tracker & baut eigene Ansicht")
    print("  Kill-Switch     : Strg + C im Terminal beendet den Browser sofort")
    print("=========================================================================", flush=True)
    webbrowser.open(url)
    try:
        HTTPServer(("127.0.0.1", PORT), GlassBrowserHandler).serve_forever()
    except KeyboardInterrupt:
        print("\n  [KILL-SWITCH] MIKA Glas-Browser sauber geschlossen.")

if __name__ == "__main__":
    launch_mika_glass_browser()
