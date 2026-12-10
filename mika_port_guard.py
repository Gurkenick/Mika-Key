import subprocess
from mika_core.cell_guard import CellCheckpointGuard
from mika_core.ursprache import UrspracheMessage

WATCHED_PORTS = {"22": "SSH-Fernwartung", "8080": "Web-UI / Proxy", "8888": "MIKA Web-Studio"}

def audit_active_connections():
    dna = CellCheckpointGuard().register_dna("MIKA_PORT_GUARD", "ZERO_TRUST_SHIELD_V1")
    try:
        out = subprocess.check_output(["ss", "-tulnp"], stderr=subprocess.DEVNULL, text=True)
    except Exception:
        out = ""

    findings = []
    for line in out.splitlines():
        for port, label in WATCHED_PORTS.items():
            if f":{port} " in line or f":{port}\t" in line:
                exposure = "LOKAL (127.0.0.1)" if "127.0.0.1" in line or "::1" in line else "NETZWERK-OFFEN (0.0.0.0 / *)"
                findings.append((port, label, exposure))

    sig = UrspracheMessage("PORT_GUARD", "SHIELD_AUDIT", "PORTS_22_8080", f"ACTIVE:{len(findings)}", is_delta=True).signature

    print("=========================================================================")
    print(f" MIKA SCHRITT 2: AKTIVER PORT-WAECHTER (ZERO TRUST) | DNA:[{dna[:8]}]")
    print("=========================================================================")
    if not findings:
        print("  Status             : ALLE UEBERWACHTEN PORTS GESCHLOSSEN")
    else:
        for port, label, exp in findings:
            warn = "[!]" if "NETZWERK-OFFEN" in exp else "[OK]"
            print(f"  {warn} Port {port:<5} ({label:<17}) -> Sichtbarkeit: {exp}")
    print("-------------------------------------------------------------------------")
    print("  Schutz-Empfehlung  : Oeffentliche Ports (0.0.0.0) bei Nichtgebrauch an 127.0.0.1 binden.")
    print(f"  Ursprache-Audit    : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    audit_active_connections()
