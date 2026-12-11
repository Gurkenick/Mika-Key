import os, sys, glob, json, time, hashlib, py_compile

BASE_DIR = os.path.expanduser("~/mika_core")
CACHE_FILE = os.path.join(BASE_DIR, ".mika_compile_cache.json")

def file_hash(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()[:16]

def seamless_compile_all(quiet: bool = False) -> dict:
    t0 = time.perf_counter()
    cache = {}
    if os.path.exists(CACHE_FILE):
        try:
            cache = json.load(open(CACHE_FILE, "r", encoding="utf-8"))
        except Exception:
            pass

    py_files = sorted(glob.glob(os.path.join(BASE_DIR, "*.py")) + glob.glob(os.path.join(BASE_DIR, "mika_core", "*.py")))
    compiled, skipped, errors = 0, 0, []

    for path in py_files:
        rel = os.path.relpath(path, BASE_DIR)
        h = file_hash(path)
        if cache.get(rel) == h:
            skipped += 1
            continue
        try:
            py_compile.compile(path, doraise=True, optimize=2)
            cache[rel] = h
            compiled += 1
        except Exception as e:
            errors.append((rel, str(e)))

    json.dump(cache, open(CACHE_FILE, "w", encoding="utf-8"), indent=2)
    dt_ms = (time.perf_counter() - t0) * 1000.0
    if not quiet:
        print("=" * 76)
        print(f" ⚙️  MIKA NAHTLOS-COMPILER (1-BIT-DELTA & O2-BYTECODE)")
        print("=" * 76)
        print(f"  Gepruefte Module   : {len(py_files)} Dateien")
        print(f"  Neu kompiliert     : {compiled} | 1-Bit-Delta uebersprungen: {skipped}")
        print(f"  Fehler / Warnungen : {len(errors)} | Dauer: {dt_ms:.2f} ms")
        for rel, err in errors:
            print(f"  ❌ {rel}: {err}")
        print("=" * 76)
    return {"total": len(py_files), "compiled": compiled, "skipped": skipped, "errors": len(errors), "ms": round(dt_ms, 2)}

if __name__ == "__main__":
    seamless_compile_all("--quiet" in sys.argv)
