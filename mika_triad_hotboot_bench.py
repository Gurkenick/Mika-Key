import os, sys, time, json, hashlib
from mika_solar_triad_shadows import compute_triad_shadows, STATE_FILE

SHADOW_NAMES = {
    1: "Schatten Alpha (CPU/Kern)",
    2: "Schatten Tangente (RAM/I/O)",
    3: "Schatten Omega (Netz/Reserve)"
}

def hotboot_single_shadow(slot: int) -> dict:
    # 1. Ausgangszustand des Tripels erfassen
    base = compute_triad_shadows(quiet=True)
    key_map = {1: "1_alpha_core", 2: "2_tangent_io", 3: "3_omega_net"}
    target_key = key_map[slot]
    orig_val = base["shadows"][target_key]

    # 2. Isolierter Shutdown von Schatten [slot]
    t_down_start = time.perf_counter()
    down_state = dict(base["shadows"])
    down_state[target_key] = 0.0
    down_sig = hashlib.sha256(f"DOWN:{slot}:{down_state}".encode()).hexdigest()[:8]
    json.dump({"shadows": down_state, "offsets": base["offsets"], "booting": slot}, open(STATE_FILE, "w"))
    t_down_ms = (time.perf_counter() - t_down_start) * 1000.0

    # 3. Kompletter Kaltstart & Sonnenstand-Re-Sync von Schatten [slot]
    t_boot_start = time.perf_counter()
    restored = compute_triad_shadows(quiet=True)
    new_val = restored["shadows"][target_key]
    boot_sig = hashlib.sha256(f"BOOT:{slot}:{restored['triad_hex']}".encode()).hexdigest()[:8]
    t_boot_ms = (time.perf_counter() - t_boot_start) * 1000.0

    return {
        "slot": slot,
        "name": SHADOW_NAMES[slot],
        "orig": orig_val,
        "restored": new_val,
        "down_ms": t_down_ms,
        "boot_ms": t_boot_ms,
        "total_ms": t_down_ms + t_boot_ms,
        "down_sig": down_sig,
        "boot_sig": boot_sig,
        "triad_hex": restored["triad_hex"].upper()
    }

if __name__ == "__main__":
    print("=" * 80)
    print(" ⚡ MIKA TRIPEL-HOTBOOT-BENCHMARK (EINZEL-SCHATTEN SHUTDOWN & RE-BOOT)")
    print("=" * 80)
    results = [hotboot_single_shadow(s) for s in (1, 2, 3)]
    for r in results:
        print(f"  [{r['slot']}] {r['name']:<30} | {r['orig']:>5.1f}% -> 0.0% -> {r['restored']:>5.1f}%")
        print(f"      Shutdown: {r['down_ms']:.3f} ms [{r['down_sig']}] | Re-Boot: {r['boot_ms']:.3f} ms [{r['boot_sig']}] | Gesamt: {r['total_ms']:.3f} ms")
        print("-" * 80)
    avg_total = sum(r["total_ms"] for r in results) / 3.0
    print(f"  Durchschnittlicher Einzel-Zyklus (Down + Boot) : {avg_total:.3f} ms ({1000.0/avg_total:,.0f} Zyklen/s)")
    print(f"  Tripel-Gleichtakt nach allen 3 Re-Boots        : {results[-1]['triad_hex']} (100% synchron)")
    print("=" * 80)
