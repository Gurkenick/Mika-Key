# MIKA Core – System-Landkarte & Quellendiagramm

## 1. Flussdiagramm (Kontroll- & Entscheidungsfluss)

```mermaid
flowchart TD
    subgraph OBSERVE [1. Beobachtung - Die Brille]
        OS[Linux / Windows / Steam & Proton] --> BRILLE[Inspektions-Sensoren]
        BRILLE --> URSPRACHE[Ursprache-Generator + SHA256]
    end

    subgraph SWARM [2. Schwarm-Kollektiv & Zero-Trust]
        URSPRACHE --> DELTA{1-Bit Delta-Filter}
        DELTA -- "OK_BIT (Einklang)" --> KONSENS[Mehrheits-Konsens]
        DELTA -- "Spam / Flut" --> RATELIMIT[Rate-Limiter: Abwurf]
        DELTA -- "Abweichung / Angriff" --> CHECK{Integritäts- & Regelprüfung}
    end

    subgraph DECEPTION [3. Deception & Heilung]
        CHECK -- "Sabotage erkannt" --> HONEYPOT[Stille Umleitung: Honigtopf]
        HONEYPOT --> FAKE[Schein-Erfolg vorgaukeln]
        HONEYPOT --> IMMUNE[Muster extrahieren & Schwarm immunisieren]
        IMMUNE --> RESET[Zustands-Reset]
        RESET --> DOUBLEAGENT[Rückführung als Doppelagent]
        DOUBLEAGENT -. "Bewährung" .-> KONSENS
    end

    subgraph TANGENT [4. Duale Raum-Überlagerung]
        KONSENS --> ALPHA[Raum Alpha: Spar-These Min]
        KONSENS --> OMEGA[Raum Omega: Chaos-Antithese Max]
        ALPHA & OMEGA --> INTERFERENZ((Tangenten-Synthese))
    end

    subgraph CONDUCTOR [5. MIKA Dirigent & Sicherheit]
        INTERFERENZ --> MIKA[MIKA Conductor]
        KILL((ZENTRALER KILL-SWITCH)) -. "Sofortiger Entzug" .-> MIKA
        MIKA -- "Vier-Augen-Prinzip" --> ADAPTER[OS-Übersetzer / Worker]
        ADAPTER --> OS
    end
```

## 2. Quellendiagramm (Datenquellen & Abhängigkeiten)

```mermaid
flowchart LR
    subgraph SOURCES [Primäre Datenquellen]
        S1[(Steam / Proton Dateisystem)]
        S2[(System-Metriken: Watt / RAM / CPU)]
        S3[(Schwarm-Sensoren: 1.000 Agenten)]
        S4[(Honigtopf-Logs: Beweismittel)]
    end

    subgraph MODULES [MIKA Core Module]
        M1[proton_adapter.py]
        M2[ursprache.py]
        M3[swarm_honeypot.py]
        M4[tangent_engine.py]
        M5[mika_conductor.py]
    end

    subgraph SINKS [Wahrheits- & Aktionsziele]
        Z1[(Unveränderliches Logbuch)]
        Z2[(SHA256-Backup-Archiv)]
        Z3[(Tangentialer Betriebspunkt)]
        Z4[System-Aktionen]
    end

    S1 -- "Read-Only Scan" --> M1
    S2 -- "Min/Max Grenzen" --> M4
    S3 -- "Signierte Signale" --> M2
    M1 --> M2
    M2 --> M3
    M3 -- "Anomalie isolieren" --> S4
    S4 -- "Immunitäts-Muster" --> M3
    M3 -- "Verifizierte Events" --> Z1
    M1 -- "Human-in-the-Loop" --> Z2
    M3 --> M4
    M4 --> Z3
    Z3 --> M5
    Z1 --> M5
    M5 -- "Freigabe" --> Z4
```

## 3. Schutz vor Single Point of Failure (Split-Tasking & Takt-Kennlinie)

```mermaid
flowchart TD
    TAKT((Takt-Kennlinie / EKG)) <--> MIKA[MIKA Conductor]
    TAKT <--> SWARM[Schwarm-Kollektiv]

    MIKA -- "Teilaufgabe A" --> AG_A[Agent A: Struktur-Prüfer]
    MIKA -- "Teilaufgabe B" --> AG_B[Agent B: Integritäts-Prüfer]
    AG_A & AG_B -- "Nur gemeinsam gültig" --> SYNTH((Komplementär-Schlüssel))

    SWARM -- "Überwacht Mikas Logik & Takt" --> AUDIT{Schwarm-Audit}
    AUDIT -- "Kennlinie sauber" --> SYNTH
    AUDIT -- "Kennlinie verzerrt / Mika weicht ab" --> VETO[Schwarm-Veto: Sofort-Stopp]
    SYNTH --> EXEC[Ausführung im System]
```

## 4. Eskalationsstufe: Der Phagozyten-Brutaltrupp (Biologisches Immunsystem)

```mermaid
flowchart LR
    HP[Honigtopf-Quarantaene] -- "Heilung gescheitert / Wiederholungstaeter" --> AUDIT{Schwarm-Konsens}
    AUDIT -- "Freigabe erteilt" --> PHAGO[Phagozyten-Brutaltrupp]
    PHAGO --> ENGULF[1. Einkapselung: Kanäle kappen]
    ENGULF --> DIGEST[2. Zersetzung: Prozess & Speicher auflösen]
    DIGEST --> ANTIGEN[3. Antigen-Präsentation an Edge-Gatekeeper]
```

## 5. Präventiver Zellschutz (DNA-Checkpoints & Apoptose)

```mermaid
flowchart TD
    NEW[Neue Agenten-Teilung / Kopie] --> G1{DNA-Checkpoint G1/G2}
    G1 -- "DNA-Hash == Bauplan" --> APPROVE[Teilung freigegeben: Gesunder Agent]
    G1 -- "DNA-Mutation erkannt" --> APOPTOSIS[Apoptose: Selbst-Abschaltung vor Start]
    APOPTOSIS -. "Verhindert Metastasierung" .-> SAFE((System bleibt sauber))
```

## 6. Kontinuierliches Training: Der Sparringspartner (Adversarial Self-Play)

```mermaid
flowchart LR
    SPARRING[Sparringspartner / Red-Team] -- "Simulierte Kombi-Angriffe" --> SHIELD[4-Stufen-Schutzschild]
    SHIELD -- "Zellschutz / Gatekeeper / Honigtopf / Phagozyten" --> RESULT{Abwehr-Check}
    RESULT -- "Abgewehrt" --> TRAINED[Immunität gestärkt]
    RESULT -- "Lücke gefunden" --> PATCH[Neues Antigen / DNA-Update]
    PATCH -. "Schließt Lücke" .-> SHIELD
```
