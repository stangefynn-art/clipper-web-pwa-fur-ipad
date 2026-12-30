# Produktion

Alle Folgen sind 59,9 Sekunden lang, geschnitten auf 126,95 Schläge pro Minute. Zeile n im Text gehört zur Einstellung n im Schnitt.

| Schritt | Datei |
|---|---|
| Figuren und Kulissen | `blender/bausteine.py`, `blender/szenen.py`, `blender/werkzeug.py` |
| Szenen einer Folge | `blender/folge_NN.py` |
| Startzeiten für den Sprecher | `python plan.py <Folge>` schreibt `ton/sprecher/folge_NN.txt` |
| Testbilder | `python testbilder.py <Folge> <Ordner>` |
| Ton mischen | `python ton/ton_serie.py <Folge> <Stimmordner oder -> <Musik oder -> <aus.wav> <untertitel.json>` |
| Untertitel und Anzeigen | `python einblendungen_serie.py <Folge> <untertitel.json oder -> <Ordner>` |
| Alles zusammen am PC | `../START_HIER.bat` |

Der Ton für den PC gehört nach `../ton/folge_NN.wav` und `../ton/folge_NN.json`.

Fertige Bilder werden beim Rendern übersprungen, nach einem Abbruch also einfach neu starten. **Wenn eine Szene geändert wurde, ihre alten Bilder vorher aus `ausgabe/folge_NN/bilder` löschen.**

Programme: Python 3.13 und die Pakete aus `../pc/pakete.txt`. Die Skripte `ton_folge_01.py`, `erzaehler*.py`, `sprecher*` und `zusammensetzen.sh` stammen aus älteren Fassungen.
