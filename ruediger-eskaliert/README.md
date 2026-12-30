# Rüdiger eskaliert

Deutschsprachiger 3D-Kurzvideo-Kanal (9:16, 60-75 Sekunden). Dieser Ordner ist unabhängig von der Clipper-App im selben Repository.

## Stand

| Schritt | Ordner | Status |
|---|---|---|
| Referenzanalyse | `00_analyse/` | freigegeben |
| Phase 1: Serienbibel | `01_serienbibel/` | freigegeben |
| Phase 2: Drehbücher | `02_drehbuecher/` | fertig, wartet auf Freigabe |
| Phase 3: Produktion | `03_produktion/` | offen |

Ordner entstehen erst, wenn die jeweilige Phase beginnt.

## Regeln

- Figuren, Design, Fahrzeuge, Gags, Texte und Sounds sind eigenständig. Keine echten Marken, Logos oder Personen.
- Aus dem Referenzvideo liegt hier nichts: keine Bilder, kein Ton, kein Transkript.
- Sounds und Musik nur mit freier Lizenz, jede Quelle wird notiert.
- Nach jeder Phase folgt eine Freigabe.

## Drehbücher ändern

Text in `02_drehbuecher/daten/folge_XX.txt` bearbeiten, dann `python3 02_drehbuecher/bauen.py` ausführen. Das erzeugt die lesbaren Tabellen (`.md`) und die Daten für die Produktion (`.json`) neu.
