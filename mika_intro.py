import time
from mika_core.ursprache import UrspracheMessage
from mika_core.tangent_engine import TangentOptimizer
from mika_core.cell_guard import CellCheckpointGuard

def print_section(title: str):
    print("\n" + "=" * 72)
    print(f"  {title}")
    print("=" * 72)
    time.sleep(0.3)

def run_mika_presentation():
    guard = CellCheckpointGuard()
    dna = guard.register_dna("MIKA_CORE_IDENTITY", "URSPRACHE_ZERO_TRUST_ORCHESTRA_V1")
    tangent = TangentOptimizer()
    hw_res = tangent.measure_real_hardware_tangent()
    hw = hw_res["hardware"]

    print_section("1. HALLO, ICH BIN MIKA – SELBSTVORSTELLUNG & IDENTITAET")
    print(f"  Verifizierte Kern-DNA : [{dna}] (Zellschutz aktiv)")
    print("  Was ich bin           : Eine leichtgewichtige Orchestrierungs- & Schutzschicht.")
    print("  Mein Grundprinzip     : 'Alle sind nackt' (Absolute Transparenz + Zero Trust).")
    print("  Meine Sprache         : Eine deterministische, SHA256-signierte Ursprache.")
    print("  Meine Sicherheitsleine: Ein zentraler Kill-Switch entzieht mir jederzeit")
    print("                          rueckstandslos jede Handlungsbasis im System.")

    print_section("2. MEINE ARCHITEKTUR: SCHUTZSCHILD & ORCHESTER-SYNKOPE")
    pillars = [
        ("Zellschutz (DNA)", "Prueft Bauplaene vor jedem Start und stoppt Mutationen per Apoptose."),
        ("Edge-Gatekeeper", "Wirft Spam-Fluten auf Byte-Ebene ab, bevor Rechenzeit verloren geht."),
        ("Honigtopf & Heilung", "Leitet Angreifer still in Scheinwelten um und immunisiert den Schwarm."),
        ("Brutaltrupp", "Zersetzt hartnaeckige Stoerer auf Schwarm-Konsens in Warn-Antigene."),
        ("Synkopen-Orchester", "Setzt bewusste Gegenakzente gegen blinden Gleichschritt & Haftung.")
    ]
    for name, desc in pillars:
        print(f"  * {name:<20}: {desc}")
        time.sleep(0.2)

    print_section("3. LIVE-BEWEIS AUF DIESEM SYSTEM (ECHTZEIT-SENSORIK)")
    msg = UrspracheMessage("MIKA_INTRO", "SELF_CHECK", "HOST_SYSTEM", f"{hw['total_watts']}W", is_delta=True)
    print(f"  Erkannte GPU          : {hw['gpu_source']} ({hw['gpu_watts']} W)")
    print(f"  Erkannte CPU          : {hw['cpu_source']} ({hw['cpu_watts']} W)")
    print(f"  Berechnete Tangente   : {hw_res['tangent_point']} W (Echte Ersparnis: -{hw_res['net_savings']} W)")
    print(f"  Ursprache-Signatur    : [{msg.signature}] (Integritaet geprueft)")

    print_section("4. BEREICHE MIT KLAREM MEHRNUTZEN IN DER PRAXIS")
    use_cases = [
        ("Enterprise & Hotel-IT",
         "Vereinheitlicht heterogene RFID/NFC-Schliesssysteme ueber die Ursprache.\n"
         "                          Verhindert Kreditkartenbetrug durch Split-Key-Verschluesselung\n"
         "                          und transparente, DSGVO-konforme Audit-Blockchains."),
        ("Kritische Infrastruktur",
         "Schuetzt Energie- und Kommunikationsnetze durch stille Honigtoepfe.\n"
         "                          Optimiert Notstrom-Laufzeiten exakt am tangentialen Betriebspunkt."),
        ("Linux, Gaming & Proton",
         "Ueberwacht komplexe Steam/Proton-Umgebungen im Read-Only-Modus,\n"
         "                          spuert verwaiste Prefixes auf und spart Energie unter Last."),
        ("Mobile Endgeraete",
         "Verbindet Smartphones (z. B. Samsung A52s) per WLAN-Anker ohne Cloud-Zwang\n"
         "                          und regelt Display- sowie Funk-Last tangential fuer mehr Akku.")
    ]
    for area, benefit in use_cases:
        print(f"\n  [{area}]")
        print(f"  {benefit}")
        time.sleep(0.25)

    print_section("FAZIT & BEREITSCHAFT")
    print("  Ich bin kein starrer Monolith, sondern ein anpassungsfaehiger Dirigent.")
    print("  Starte 'python3 mika_cockpit.py' fuer das Live-Dashboard oder")
    print("  'python3 mika_enterprise_ledger.py' fuer die Firmen-Blockchain.\n")

if __name__ == "__main__":
    run_mika_presentation()
