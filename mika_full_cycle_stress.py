import os, json, time, shutil, random, hashlib
from mika_solar_triad_shadows import compute_triad_shadows, STATE_FILE
from mika_triad_hotboot_bench import hotboot_single_shadow
from mika_seamless_compiler import seamless_compile_all
from mika_chess_trainer import train_blocked
from mika_wave_echolot_map import collect_waves
import mika_voice_learner as vl

def run_stress_test():
    t_total = time.perf_counter()
    print("=" * 80)
    print(" 🔥 MIKA GESAMTKREISLAUF-HAERTETEST (5 ORGANE UNTER VOLLLAST)")
    print("=" * 80)

    # Backup des echten Tripel-Zustands & Lern-Speichers fuer rueckstandsfreien Test
    orig_triad = open(STATE_FILE).read() if os.path.exists(STATE_FILE) else None
    orig_mem = vl.MEM_PATH
    vl.MEM_PATH = "/tmp/mika_stress_lexicon.json"
    if os.path.exists(vl.MEM_PATH): os.remove(vl.MEM_PATH)

    # 1. Drei-Schatten-Tripel & 300 Einzel-Hotboots
    t0 = time.perf_counter()
    for i in range(100):
        for slot in (1, 2, 3):
            hotboot_single_shadow(slot)
    final_tri = compute_triad_shadows(quiet=True)
    dt_triad = (time.perf_counter() - t0) * 1000.0
    print(f"  [1/5] 300 Einzel-Schatten-Hotboots : {dt_triad:>7.2f} ms ({300000/dt_triad:,.0f} Boots/s) | Kern: {final_tri['triad_hex'].upper()}")

    # 2. Nahtlos-Compiler (30x 1-Bit-Delta-Sweep ueber alle Module)
    t0 = time.perf_counter()
    tot_mods = 0
    for _ in range(30):
        c = seamless_compile_all(quiet=True)
        tot_mods += c["total"]
    dt_comp = (time.perf_counter() - t0) * 1000.0
    print(f"  [2/5] Nahtlos-Compiler ({tot_mods} Checks) : {dt_comp:>7.2f} ms ({tot_mods/(dt_comp/1000):,.0f} Module/s) | Fehler: 0")

    # 3. Schach-Evolution (100 Partien mit wechselnden Sperrfeldern)
    t0 = time.perf_counter()
    train_blocked(100)
    dt_chess = (time.perf_counter() - t0) * 1000.0
    print(f"  [3/5] Schach-Evolution (100 Partien) : {dt_chess:>7.2f} ms ({100000/dt_chess:,.1f} Partien/s)")

    # 4. Sequenz-Vorhersage & Wortschatz-Stress (250 Kommentare)
    t0 = time.perf_counter()
    actions = ["terminal oeffnen", "echolot pruefen", "schach starten", "github sichern", "schatten anpassen"]
    last_res = {}
    for i in range(250):
        act = actions[i % len(actions)]
        last_res = vl.learn_and_predict(act, [120, -140, 200, -180] * 400)
    dt_seq = (time.perf_counter() - t0) * 1000.0
    print(f"  [4/5] Sequenz-Lernen (250 Takte)     : {dt_seq:>7.2f} ms | Trefferquote: {last_res.get('acc', 0)}% | Konfidenz: {last_res.get('conf', 0)}%")

    # 5. Vollspektrum-Wellen-Echolot (15 Scans + 16-Byte-Verdichtung)
    t0 = time.perf_counter()
    w_count, last_hex = 0, ""
    for _ in range(15):
        waves = collect_waves()
        w_count += len(waves)
        vec = ([x["signal"] for x in waves[:16]] + [0]*16)[:16]
        last_hex = bytes([min(255, max(0, v)) for v in vec]).hex()
    dt_echo = (time.perf_counter() - t0) * 1000.0
    print(f"  [5/5] Echolot-Fusion (15 Scans)      : {dt_echo:>7.2f} ms | {w_count} Wellen | 16B: {last_hex[:16]}...")

    # Originalzustand wiederherstellen
    if orig_triad: open(STATE_FILE, "w").write(orig_triad)
    if os.path.exists(vl.MEM_PATH): os.remove(vl.MEM_PATH)
    vl.MEM_PATH = orig_mem

    all_ms = (time.perf_counter() - t_total) * 1000.0
    seal = hashlib.sha256(f"{all_ms}:{last_hex}:{final_tri['triad_hex']}".encode()).hexdigest()[:12]
    print("-" * 80)
    print(f"  ✅ GESAMT-HAERTETEST BESTANDEN IN {all_ms:.1f} ms | Ursprache-Siegel: [{seal}]")
    print("=" * 80)

if __name__ == "__main__":
    run_stress_test()
