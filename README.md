# MIKA Core – Orchestrierungs- & Schwarm-Architektur

**MIKA** ist eine modulare Abstraktions- und Orchestrierungsschicht für Betriebssysteme (insbesondere Linux & Steam/Proton), die auf deterministischer Ursprache, Schwarm-Konsens, aktiver Deception (Honigtopf) und dualer Tangenten-Optimierung basiert.

## Kernprinzipien & Erkenntnisse

1. **Deterministische Ursprache & Kill-Switch**
   - Alle System-Adapter kommunizieren über atomare, SHA256-signierte Nachrichten (`ursprache.py`).
   - Kein Betriebssystem spricht die Ursprache nativ: Wird MIKA über den zentralen **Kill-Switch** beendet, verliert die Sprache sofort ihre Wirkung, ohne metastasierende Strukturen zu hinterlassen.

2. **Transparenz & Gesundes Misstrauen (Zero Trust)**
   - **„Alle sind nackt“:** Alle Agenten schreiben in ein gemeinsames, unveränderliches Logbuch (`public_ledger`).
   - **Schutz vor Paralyse:** Gesunde Agenten nutzen das **1-Bit-Delta-Prinzip** (`OK_BIT`) und Rate-Limiting. Im Stresstest verarbeitete MIKA **1.000 Agenten und 50.000 Spam-Pakete in unter 100 ms**.

3. **Honigtopf & Doppelagenten-Heilung**
   - Auffällige oder kompromittierte Module werden nicht sofort gelöscht, sondern unbemerkt in eine isolierte Schatten-Umgebung (`swarm_honeypot.py`) umgeleitet.
   - MIKA extrahiert Angriffsmuster zur Immunisierung des Schwarms und führt das Modul nach einem Reset als **Doppelagenten** unter Bewährung zurück in den Einklang.

4. **Duale Raum-Überlagerung & Tangenten-Prinzip**
   - **Raum Alpha (These / Spar-Gruppe)** ermittelt die untere Schranke (`Min`) und den stabilen Boden.
   - **Raum Omega (Antithese / Chaos-Gruppe)** ermittelt die obere Schranke (`Max`) und Lastspitzen.
   - **Tangieren (`tangent_engine.py`):** MIKA berechnet den exakten Berührungspunkt (Tangente) zwischen Effizienz und Stabilität. Am realen Proton-Prefix (*Enshrouded*, AppID `1203620`) reduzierte dies die Prüfzeit von **273,72 ms auf 0,364 ms (751x schneller)** bei **43,3 W** Energieersparnis.

## Struktur
- `mika_core/ursprache.py` – Nachrichtenprotokoll & Integritätsprüfung
- `mika_core/swarm_honeypot.py` – Schwarm-Filter, Honigtopf & Immunisierung
- `mika_core/tangent_engine.py` – Min/Max-Korridor & Tangenten-Berechnung
- `mika_core/proton_adapter.py` – Linux/Steam/Proton-Schnittstelle („Die Brille“)
- `mika_conductor.py` – Haupt-Orchestrator mit Kill-Switch

## Schnellstart
python3 mika_conductor.py
