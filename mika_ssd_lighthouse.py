import os, sys, zlib, json, time, shutil, hashlib

BASE = os.path.expanduser("~/mika_core")
INDEX_FILE = os.path.join(BASE, "mika_lighthouse_index.json")

def get_ssd_stats(path: str = "/") -> dict:
    st = os.statvfs(path)
    tot = (st.f_blocks * st.f_frsize) / (1024**3)
    free = (st.f_bavail * st.f_frsize) / (1024**3)
    used = tot - free
    return {"tot_gb": round(tot, 2), "used_gb": round(used, 2), "free_gb": round(free, 2), "pct": round((used / max(0.1, tot)) * 100, 1)}

def dir_size_mb(path: str) -> float:
    total = 0
    for root, _, files in os.walk(path):
        for f in files:
            fp = os.path.join(root, f)
            if not os.path.islink(fp) and os.path.exists(fp):
                total += os.path.getsize(fp)
    return round(total / (1024**2), 2)

def run_lighthouse(apply_links: bool = True):
    t0 = time.perf_counter()
    ssd = get_ssd_stats("/")
    beacons = {}  # hash -> (master_path, inode, size)
    saved_bytes, dup_count, packed_logs = 0, 0, 0

    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in (".git", ".venv")]
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            if os.path.islink(fp) or not os.path.isfile(fp):
                continue
            st = os.stat(fp)
            if st.st_size < 128:
                continue
            h = hashlib.sha256(open(fp, "rb").read()).hexdigest()[:16]
            if h in beacons:
                master_fp, master_ino, m_size = beacons[h]
                if st.st_ino != master_ino:
                    dup_count += 1
                    saved_bytes += m_size
                    if apply_links:
                        os.remove(fp)
                        os.link(master_fp, fp)
            else:
                beacons[h] = (fp, st.st_ino, st.st_size)

    # Alte Log-Bloecke ueber 50 KB per Zlib-Welle verdichten
    for log_name in ("mika_bg.log", "mika_volatile_protocol.log"):
        lp = os.path.join(BASE, log_name)
        if os.path.exists(lp) and os.path.getsize(lp) > 51200:
            raw = open(lp, "rb").read()
            comp = zlib.compress(raw, level=9)
            open(lp + ".mika", "wb").write(comp)
            open(lp, "wb").write(raw[-8192:])
            saved_bytes += max(0, len(raw) - len(comp) - 8192)
            packed_logs += 1

    json.dump({"beacons": len(beacons), "saved_bytes": saved_bytes}, open(INDEX_FILE, "w"), indent=2)
    dt = (time.perf_counter() - t0) * 1000.0
    print("=" * 78)
    print(" 🗼 MIKA SSD-LEUCHTTURM & SPEICHER-ANALYSE")
    print("=" * 78)
    print(f"  SSD Gesamt / Belegt / Frei : {ssd['tot_gb']} GB | {ssd['used_gb']} GB ({ssd['pct']}%) | {ssd['free_gb']} GB frei")
    print(f"  MIKA Ordner-Aufteilung     : Gesamt {dir_size_mb(BASE)} MB | .venv {dir_size_mb(BASE+'/.venv')} MB | Voice {dir_size_mb(BASE+'/voice')} MB")
    print(f"  Aktive Leuchtturm-Anker    : {len(beacons)} einzigartige Datei-Signale")
    print(f"  Deduplizierte Zwillinge    : {dup_count} Dateien auf Leuchtturm umgeleitet | Logs gepackt: {packed_logs}")
    print(f"  Direkte SSD-Ersparnis      : {saved_bytes / 1024:.1f} KB | Scan-Dauer: {dt:.1f} ms")
    print("=" * 78)

if __name__ == "__main__":
    run_lighthouse(True)
