import os, time, hashlib

BASE = os.path.expanduser("~/mika_core")

def scan_sonar_layers():
    t0 = time.perf_counter()
    now = time.time()
    layers = {"L1_Oberflaeche":, "L2_Leuchtturm":, "L3_Tiefsee":}
    seen_inodes = set()

    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d != ".git"]
        for fn in files:
            fp = os.path.join(root, fn)
            if not os.path.isfile(fp): continue
            st = os.stat(fp)
            size = 0 if st.st_ino in seen_inodes else st.st_size
            seen_inodes.add(st.st_ino)
            if fn.endswith((".mika", ".gz", ".onnx")) or (now - st.st_mtime) > 86400:
                key = "L3_Tiefsee"
            elif st.st_nlink > 1 or ".venv" in root or fn.endswith(".pyc"):
                key = "L2_Leuchtturm"
            else:
                key = "L1_Oberflaeche"
            layers[key][0] += 1
            layers[key][1] += size
    return layers, (time.perf_counter() - t0) * 1000.0

if __name__ == "__main__":
    layers, dt = scan_sonar_layers()
    seal = hashlib.sha256(str(layers).encode()).hexdigest()[:10]
    print("=" * 76)
    print(f" 🌊 MIKA U-BOOT-ECHOLOT: 3 SPEICHER-TIEFENEBENEN | [{seal}]")
    print("=" * 76)
    for name, (cnt, b) in layers.items():
        mb = b / (1024 * 1024)
        bar = "█" * min(28, max(1, int(mb / 15)))
        print(f"  {name:<16} : {cnt:>5} Dateien | {mb:>7.2f} MB | {bar}")
    print("-" * 76)
    print(f"  Echolot-Laufzeit : {dt:.2f} ms | Schichten aktiv & synchron")
    print("=" * 76)
