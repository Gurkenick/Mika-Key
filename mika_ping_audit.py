import re
import time
import socket
import statistics
import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

def ping_target(host: str, count: int = 8) -> dict:
    try:
        out = subprocess.check_output(
            ["ping", "-c", str(count), "-i", "0.2", "-W", "2", host],
            stderr=subprocess.DEVNULL, text=True
        )
        rtts = [float(m) for m in re.findall(r"time=([0-9.]+)\s*ms", out)]
        loss_match = re.search(r"([0-9.]+)%\s*packet loss", out)
        loss_pct = float(loss_match.group(1)) if loss_match else 0.0

        if not rtts:
            return {"host": host, "ok": False, "loss": 100.0}

        avg_ms = round(statistics.mean(rtts), 2)
        min_ms = round(min(rtts), 2)
        max_ms = round(max(rtts), 2)
        jitter_ms = round(statistics.pstdev(rtts), 2) if len(rtts) > 1 else 0.0
        return {
            "host": host, "ok": True,
            "min": min_ms, "avg": avg_ms, "max": max_ms,
            "jitter": jitter_ms, "loss": loss_pct
        }
    except Exception:
        return {"host": host, "ok": False, "loss": 100.0}

def run_meaningful_ping_audit():
    dna = CellCheckpointGuard().register_dna("MIKA_PING_AUDIT", "JITTER_TANGENT_V1")
    targets = [
        ("Router_Gateway", "192.168.0.1"),
        ("Cloudflare_DNS", "1.1.1.1"),
        ("Quad9_Security", "9.9.9.9"),
        ("GitHub_Backbone", "github.com"),
    ]

    print("=========================================================================")
    print(f" 📡 MIKA AUSSAGEKRAEFTIGER PING-, JITTER- & LATENZ-AUDIT | [{dna[:8]}]")
    print("=========================================================================")
    print(f"  {'ZIEL-KNOTEN':<17} | {'MIN':>6} | {'DURCHSCHN.':>10} | {'MAX':>6} | {'JITTER':>6} | {'VERLUST':>7}")
    print("-------------------------------------------------------------------------")

    all_avgs, all_jitters = [], []
    for label, addr in targets:
        res = ping_target(addr, count=8)
        if res["ok"]:
            all_avgs.append(res["avg"])
            all_jitters.append(res["jitter"])
            print(f"  {label:<17} | {res['min']:>5.2f}m | {res['avg']:>8.2f} ms | {res['max']:>5.2f}m | {res['jitter']:>5.2f}m | {res['loss']:>6.1f}%")
        else:
            print(f"  {label:<17} |   ---  |   TIMEOUT  |   ---  |   ---  |  100.0%")

    # DNS-Geschwindigkeit messen
    t_dns = time.perf_counter()
    try:
        socket.gethostbyname("gurkenick.github.io")
    except Exception:
        pass
    dns_ms = round((time.perf_counter() - t_dns) * 1000.0, 2)

    net_avg = round(statistics.mean(all_avgs[1:]), 2) if len(all_avgs) > 1 else 0.0
    net_jit = round(statistics.mean(all_jitters[1:]), 2) if len(all_jitters) > 1 else 0.0
    grade = "EXZELLENT (E-Sport & 165-Hz-Sync-Tauglich)" if (net_avg < 30.0 and net_jit < 5.0) else "STABIL (Alltags- & Streaming-Tauglich)"

    sig = UrspracheMessage("PING_AUDIT", "LATENCY_CERTIFIED", "BBR_FQ", f"AVG:{net_avg}ms|JIT:{net_jit}ms", is_delta=True).signature
    print("-------------------------------------------------------------------------")
    print(f"  Internet-Schnitt   : {net_avg} ms Ø-Latenz | {net_jit} ms Ø-Jitter | DNS: {dns_ms} ms")
    print(f"  Tangenten-Urteil   : {grade}")
    print(f"  Ursprache-Signatur : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    run_meaningful_ping_audit()
