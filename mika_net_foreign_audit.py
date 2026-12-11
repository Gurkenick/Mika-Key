import os
import re
import time
import datetime
import subprocess
from collections import deque
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage
from mika_spark_suppressor import SparkSuppressor
from mika_router_guard import scan_lan_neighbors, check_gateway_pulse

PROTOCOL_FILE = os.path.expanduser("~/mika_core/mika_volatile_protocol.log")
KNOWN_SAFE_PROCS = {
    "opera", "steam", "steamwebhelper", "python3", "systemd-resolve",
    "NetworkManager", "dhclient", "avahi-daemon", "cupsd", "sshd", "chrome", "firefox"
}

def capture_socket_snapshot() -> list[dict]:
    entries = []
    try:
        out = subprocess.check_output(["ss", "-tunap"], stderr=subprocess.DEVNULL, text=True)
        for line in out.splitlines()[1:]:
            parts = line.split()
            if len(parts) < 5:
                continue
            proto = parts[0]
            state = parts[1]
            local_addr = parts[4]
            peer_addr = parts[5] if len(parts) > 5 else "0.0.0.0:*"
            proc_raw = " ".join(parts[6:]) if len(parts) > 6 else ""
            proc_match = re.search(r'"([^"]+)",pid=(\d+)', proc_raw)
            proc_name = proc_match.group(1) if proc_match else "system/kernel"
            pid = proc_match.group(2) if proc_match else "-"
            entries.append({
                "proto": proto,
                "state": state,
                "local": local_addr,
                "peer": peer_addr,
                "proc": proc_name,
                "pid": pid
            })
    except Exception:
        pass
    return entries

def run_network_foreign_and_volatile_audit():
    dna = CellCheckpointGuard().register_dna("MIKA_FOREIGN_AUDIT", "VOLATILE_NET_V1")
    spark = SparkSuppressor()
    t0 = time.perf_counter()

    # 1. Heimnetz- & Gateway-Gesundheitscheck
    gw_ms = check_gateway_pulse("192.168.0.1")
    lan_devices = scan_lan_neighbors()

    # 2. 5 schnelle Mikro-Abtastungen (erfasst extrem fluchtige Prozesse & Sockets!)
    seen_snapshots = {}
    appearance_counts = {}
    for _ in range(5):
        snap = capture_socket_snapshot()
        current_keys = set()
        for item in snap:
            key = f"{item['proto']}|{item['state']}|{item['local']}->{item['peer']}|{item['proc']}:{item['pid']}"
            seen_snapshots[key] = item
            current_keys.add(key)
        for k in current_keys:
            appearance_counts[k] = appearance_counts.get(k, 0) + 1
        time.sleep(0.04)

    foreign_procs = []
    volatile_events = []
    trusted_active = 0

    for key, item in seen_snapshots.items():
        hits = appearance_counts.get(key, 1)
        is_volatile = (hits < 5) or (item["state"] in ("SYN-SENT", "TIME-WAIT", "FIN-WAIT-1", "FIN-WAIT-2", "CLOSE-WAIT"))
        is_foreign = (item["proc"] not in KNOWN_SAFE_PROCS) and (item["proc"] != "system/kernel")

        if is_volatile:
            volatile_events.append((hits, item))
        if is_foreign:
            # Pruefe Fremdprozess sofort ueber den Keim-Ersticker
            chk = spark.inspect_first_pulse(item["proc"], "NET_SOCKET_BIND", 0.45)
            foreign_procs.append((item, chk["blocked"]))
        else:
            trusted_active += 1

    # 3. Protokoll bei fluchtigen Dingen & Fremdprozessen schreiben (kompakter Ring-Speicher)
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    existing_lines = deque(maxlen=60)
    if os.path.exists(PROTOCOL_FILE):
        with open(PROTOCOL_FILE, "r", encoding="utf-8") as f:
            for line in f:
                existing_lines.append(line.rstrip("\n"))

    sig = UrspracheMessage(
        "FOREIGN_AUDIT", "VOLATILE_LOG",
        f"FOR:{len(foreign_procs)}", f"VOL:{len(volatile_events)}", is_delta=True
    ).signature

    log_entry = (
        f"[{now_str}] DNA:{dna[:8]} | Router:{gw_ms}ms | LAN-Knoten:{len(lan_devices)} | "
        f"Fremdprozesse:{len(foreign_procs)} | Fluechtig:{len(volatile_events)} | Sig:[{sig}]"
    )
    existing_lines.append(log_entry)
    for hits, v in volatile_events[:10]:
        existing_lines.append(f"   -> FLUECHTIG ({hits}/5 Takte): {v['proc']} (PID {v['pid']}) [{v['state']}] {v['local']} -> {v['peer']}")
    for f_item, blocked in foreign_procs[:10]:
        existing_lines.append(f"   -> FREMDPROZESS: {f_item['proc']} (PID {f_item['pid']}) {f_item['peer']} | Keim-Block:{blocked}")

    with open(PROTOCOL_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(existing_lines) + "\n")

    dt_ms = round((time.perf_counter() - t0) * 1000.0, 1)

    print("=========================================================================")
    print(f" 🕵️  MIKA NETZWERK-GESUNDHEITSCHECK & FREMDPROZESS-AUDIT | [{dna[:8]}]")
    print("=========================================================================")
    print(f"  Router & Heimnetz    : 192.168.0.1 ({gw_ms} ms) | {len(lan_devices)} aktive LAN/WLAN-Knoten")
    print(f"  Vertraute Sockets    : {trusted_active} bekannte System- & App-Verbindungen stabil")
    print(f"  Fremdprozesse        : {len(foreign_procs)} unbekannte Prozesse erkannt")
    print(f"  Fluechtige Ereignisse: {len(volatile_events)} kurzlebige Sockets in 5 Blitz-Takten erfasst")
    print("-------------------------------------------------------------------------")
    if foreign_procs:
        for f_item, blocked in foreign_procs:
            print(f"  ⚠️ FREMDPROZESS : {f_item['proc']} (PID {f_item['pid']}) -> {f_item['peer']} [Keim-Pruefung: {'BLOCKIERT' if blocked else 'BEOBACHTET'}]")
    else:
        print("  ✅ FREMDPROZESSE: 0 unbekannte Fremdprozesse aktiv – alle Dienste im Tangenten-Korridor!")

    if volatile_events:
        print("  ⚡ FLUECHTIGE VERBINDUNGEN (Im Protokoll gesichert):")
        for hits, v in volatile_events[:6]:
            print(f"     • [{hits}/5 Takte] {v['proc']:<16} (PID {v['pid']:<6}) | {v['state']:<10} | {v['peer']}")
    else:
        print("  ✅ FLUECHTIGKEIT : Keine nervoesen Kurzzeit-Sockets festgestellt.")

    print("-------------------------------------------------------------------------")
    print(f"  Protokoll-Datei      : {PROTOCOL_FILE}")
    print(f"  Scan-Dauer & Siegel  : {dt_ms} ms | Ursprache-Signatur: [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_network_foreign_and_volatile_audit()
