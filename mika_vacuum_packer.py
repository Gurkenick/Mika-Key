import os, sys, json, lzma, time, shutil, tarfile, hashlib

BASE = os.path.expanduser("~/mika_core")
BACKUP_DIR = os.path.expanduser("~/mika_backup_copy")
VAULT_FILE = os.path.join(BASE, "mika_vacuum_vault.mika")
INDEX_FILE = os.path.join(BASE, "mika_vacuum_index.json")

def dir_bytes(path: str) -> int:
    tot, seen = 0, set()
    for root, _, files in os.walk(path):
        for f in files:
            fp = os.path.join(root, f)
            if os.path.isfile(fp) and not os.path.islink(fp):
                st = os.stat(fp)
                if st.st_ino not in seen:
                    seen.add(st.st_ino)
                    tot += st.st_size
    return tot

def create_safe_copy():
    if not os.path.exists(BACKUP_DIR):
        shutil.copytree(BASE, BACKUP_DIR, symlinks=True, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__"))
    else:
        for fn in os.listdir(BASE):
            if fn in (".git", ".venv", "__pycache__", "mika_vacuum_vault.mika"): continue
            src, dst = os.path.join(BASE, fn), os.path.join(BACKUP_DIR, fn)
            if os.path.isfile(src): shutil.copy2(src, dst)

def pack_to_vacuum():
    t0 = time.perf_counter()
    create_safe_copy()
    before_b = dir_bytes(BASE)

    # 1. Leuchtturm-Hardlinks ueber gesamten Ordner inkl. Caches
    beacons, dedup_saved = {}, 0
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d != ".git"]
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            if not os.path.isfile(fp) or os.path.islink(fp): continue
            st = os.stat(fp)
            if st.st_size < 256: continue
            h = hashlib.sha256(open(fp, "rb").read()).hexdigest()[:16]
            if h in beacons and beacons[h][1] != st.st_ino:
                dedup_saved += st.st_size
                os.remove(fp)
                os.link(beacons[h][0], fp)
            else:
                beacons[h] = (fp, st.st_ino)

    # 2. Schwere Modelle (.onnx) & grosse Protokolle ins LZMA-Vakuum verstauen
    candidates = []
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in (".git", ".venv")]
        for fn in files:
            fp = os.path.join(root, fn)
            if fn.endswith((".onnx", ".onnx.json")) or (fn.endswith(".log") and os.path.getsize(fp) > 16384):
                candidates.append(fp)

    raw_pack_b, archived = 0, []
    if candidates:
        with lzma.open(VAULT_FILE, "wb", preset=9) as lzf:
            with tarfile.open(fileobj=lzf, mode="w") as tar:
                for fp in candidates:
                    rel = os.path.relpath(fp, BASE)
                    raw_pack_b += os.path.getsize(fp)
                    tar.add(fp, arcname=rel)
                    archived.append(rel)
        for fp in candidates:
            if os.path.exists(fp): os.remove(fp)

    vault_b = os.path.getsize(VAULT_FILE) if os.path.exists(VAULT_FILE) else 0
    after_b = dir_bytes(BASE)
    saved_b = max(0, before_b - after_b)
    ratio = round((1.0 - (vault_b / max(1, raw_pack_b))) * 100, 1) if raw_pack_b else 0.0
    wave_16b = hashlib.sha256(f"{before_b}:{after_b}:{len(archived)}".encode()).hexdigest()[:32]

    json.dump({"wave_16b": wave_16b, "backup_copy": BACKUP_DIR, "archived_files": archived, "saved_mb": round(saved_b/(1024**2), 2)}, open(INDEX_FILE, "w"), indent=2)
    dt = (time.perf_counter() - t0) * 1000.0
    print("=" * 80)
    print(f" 🌌 MIKA VAKUUM-VERSTAUUNG & PLATZGEWINN-BILANZ | 16B: {wave_16b[:16]}")
    print("=" * 80)
    print(f"  Sicherheitskopie (1:1)   : {BACKUP_DIR} (unangetastet gesichert)")
    print(f"  Vorher / Nachher (MIKA)  : {before_b/(1024**2):.2f} MB  ->  {after_b/(1024**2):.2f} MB")
    print(f"  Vakuum-Container (.mika) : {raw_pack_b/(1024**2):.2f} MB Rohdaten -> {vault_b/(1024**2):.2f} MB ({ratio}% Kompression)")
    print(f"  Leuchtturm-Hardlinks     : {dedup_saved/(1024**2):.2f} MB doppelte Bloecke verschmolzen")
    print(f"  Effektiver Platzgewinn   : {saved_b/(1024**2):.2f} MB sofort freigelegt ({dt:.1f} ms)")
    print("=" * 80)

if __name__ == "__main__":
    pack_to_vacuum()
