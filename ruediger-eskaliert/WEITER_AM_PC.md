# Hier geht es weiter

Stand: 2. Januar 2027. Alles bis hier wurde am iPad mit Claude in der Cloud gemacht.

## Die Staffel

| Nr | Duell | Stand nach der Folge | Drehbuch | Video |
|---|---|---|---|---|
| 1 | 0 auf 100 | 1 : 0 Sultan | Handlung freigegeben | alte Fassung gerendert, wird neu gebaut |
| 2 | Mallorca | 2 : 0 | freigegeben | alte Fassung gerendert, wird neu gebaut |
| 3 | Der letzte Parkplatz | 3 : 0 | freigegeben | offen |
| 4 | Die Lautstärke | 4 : 0 | freigegeben | offen |
| 5 | Der TÜV | 4 : 1, Rüdigers einziger Sieg | freigegeben | offen |
| 6 | Sultans Rache | 5 : 1 | freigegeben | offen |
| 7 | Der Bus | 6 : 1 | Ende geändert, **Freigabe noch bestätigen** | offen |
| 8 | Das Paket | 7 : 1 | geschrieben, **wartet auf Freigabe** | offen |
| 9 | offen | | Idee: Rüdiger baut sein Haus mit einem Bausatz wieder auf, eine Schraube fehlt | |

Weitere Ideen: Liege im Freibad, zweite Kasse, Fernbedienung, Aufzug, Weihnachtslichter.

## Nächste Schritte, in dieser Reihenfolge

1. **Einrichten:** `START_HIER.bat` holt Blender, packt das Material ein und rendert fünf Testbilder auf der RTX 4080. Ergebnis steht in `ausgabe/einrichtung.txt`.
2. **Duell 7 und 8** freigeben lassen.
3. **Stimmen:** ElevenLabs verbinden. Der Kanalinhaber legt den Schlüssel selbst als Umgebungsvariable `ELEVENLABS_API_KEY` ab. Erst Sultans zwei Sätze, dann eine Probe für den Erzähler. Der Erzähler soll wie `material/vorlagen/stimme_vorlage.wav` klingen: sachlicher Bericht, viel Betonung.
4. **Duell 1, die ersten 15 Sekunden** nach dem neuen Drehbuch bauen: erst Standbilder, dann bewegt, 30 Bilder pro Sekunde. Daran feilen, bis es packt.
5. **Duell 1 ganz**, Testbilder, Freigabe, Full HD.
6. **Duell 2**, vorher Durchbruch, Lawine und Schmelzwasser einzeln testen.
7. **Kanal anlegen:** `04_kanal/kanalpaket.md` stammt noch vom alten Konzept und muss an die Duelle angepasst werden. Offene Frage: Name „Rüdiger eskaliert“ behalten?
8. Nach 10 bis 15 Videos auswerten, dann erst Steuerzentrale und zweiter Kanal.

## Was den bisherigen Videos gefehlt hat

Zu viele Ortssprünge, zu stille Kamera, zu viele Innenaufnahmen, kaum Bass, große Momente nicht gezeigt. Lösung: `01_serienbibel/kamera_und_look.md`. Fehlerliste: `02_drehbuecher/pc_version_korrekturen.md`.

## Technik

| Was | Wo |
|---|---|
| Autos mit Innenraum | `03_produktion/blender/corsa_e.py`, `m4.py`, Karosserie `blech.py` |
| Figuren, Stadt, Himmel, Material | `bausteine.py`, `duell.py`, `stadt.py`, `umgebung.py`, `material.py` |
| Renderer, Kamera, Unschärfe | `werkzeug.py`, Funktion `haupt` |
| Alte Szenen als Vorlage | `duell_01_film.py`, `duell_02_film.py` |
| Zeitplan aus den Aufnahmen | `film_plan.py` |
| Untertitel und Anzeigen | `einblendungen_film.py` |
| Tonmischung | `ton/ton_film_01.py`, Geräusche in `material/ton_clips` |
| Zusammensetzen | `zusammensetzen.sh` |

**Am PC noch anzupassen**
- `zusammensetzen.sh` und `material/hilfsskripte/` sind für Linux. Für Windows in Python nachbauen, die Filterwerte daraus übernehmen.
- `FPS` steht auf 24, die Cloud renderte nur jedes zweite Bild. Ziel sind 30.
- Der Tacho ist noch nicht gebaut, die alte km/h-Zeile noch im Code.
- `START_HIER.bat` und der Test auf Windows sind noch nie gelaufen. Auf Linux wurde `pc/einrichten.py` geprüft.
