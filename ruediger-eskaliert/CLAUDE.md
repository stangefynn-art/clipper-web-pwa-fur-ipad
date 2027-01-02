# Rüdiger eskaliert: Anweisung für Claude

Deutschsprachiger 3D-Kurzvideo-Kanal, 9:16. Zwei Nachbarn duellieren sich: Rüdiger (56, spießig, türkiser Opel Corsa) und Sultan (22, arrogant, Aura, schwarzer BMW M4). Ziel sind später zwei Videos am Tag.

**Zuerst `WEITER_AM_PC.md` lesen.** Dort steht, wo wir stehen und was als Nächstes kommt. Nach jedem Arbeitsschritt dort den Stand nachtragen.

## Was gilt, bei Widerspruch in dieser Reihenfolge

1. Diese Datei und `WEITER_AM_PC.md`
2. `02_drehbuecher/duell_0X_*.md`: gültige Drehbücher mit Kameraplan
3. `01_serienbibel/duell_regeln.md`, `sultan.md`, `kamera_und_look.md`, `referenz_analyse.md`
4. `01_serienbibel/erzaehlstil.md`, nur der Kommentator-Stil zählt
Nicht mehr gültig: `02_drehbuecher/archiv/`, `texte/`, `hoerspiel/`, `staffelplan.md`, die Folgen 1 bis 5 in `03_produktion/blender/folge_0X.py`. Der Code dort wird aber als Baukasten weiterbenutzt, nicht löschen.

## So arbeitet der Kanalinhaber

- Deutsch, einfach, kurz. Kein Technikwissen voraussetzen. Ergebnis zuerst, am Ende höchstens eine Frage.
- Er gibt Handlung, Testbilder und Video einzeln frei. Ohne Freigabe kein langes Rendern.
- Ehrlich sagen, was nicht geht oder nicht geprüft ist. Ton kann Claude nur messen, nicht hören.
- Ein Drehbuch zeigt man ihm als Tabelle: Nummer, was man sieht, Erzähler.

## Feste Regeln

**Geschichte**
- Jedes Video über 60 Sekunden, ein einziges einfaches Ziel, eine durchgehende Handlung ohne Ortssprung, Start mitten in der Bewegung.
- Einer von beiden hat immer einen Auftritt: „Und wer ... da? Es ist Sultan.“
- Jeder Gegenstand kommt sichtbar irgendwoher, jeder Schaden bleibt in der nächsten Szene und Folge.
- Sultan gewinnt fast immer, durch Coolness und jedes Mal auf neue Art. Vor einem Sieg für Rüdiger erst fragen.
- Sultans Haus, Auto und Kleidung gehen nicht kaputt. Die extreme Aura mit lila Licht gibt es nur in Duell 6.
- Alles bleibt auf der Erde. Humor frech, aber niemand wird beleidigt. Keine Witze über Herkunft, keine Drogen, Waffen, Banden, nichts Sexuelles.
- Verworfen: Grillen, Klo-Folge, Gartenzwerg, Haus weggeschleppt, Corsa geklaut, Blitzerfoto als Rache, Maut, Bohrer, „wieder gestern“.

**Sprache**
- Erzähler: neutraler Mann, kommentiert live, sehr kurze Sätze, sagt Trockenes, während das Bild eskaliert. Beispiele: „Zehn Minuten später ...“, „Eigentlich optimal. Doch ...“, „Punkt für Sultan.“
- Rüdiger sagt nur „Das ham wa gleich.“, mindestens dreimal pro Folge. Immer die Aufnahme `03_produktion/ton/aufnahmen/das_ham_wa_gleich.wav`.
- Sultan sagt „Juckt mich nicht, Bruder.“, einmal pro Folge, Stimme von ElevenLabs, leichter natürlicher Akzent, keine Parodie. Ausnahme am Ende von Duell 5: „Das juckt mich, Bruder.“
- Schluss: geteiltes Bild, „Team Rüdiger oder Team Sultan?“, dazu die Vorschau auf die nächste Folge. Ausnahme Duell 5.

**Bild**
- Kleiner Tacho oben in der Mitte, Zeit und Ort darunter, nur solange jemand im Auto sitzt. Orange Rüdiger, lila Sultan.
- Keine Skala am Rand, keine Tafeln in der Luft. Gangzahlen nur aufgedruckt am Schalthebel.
- Untertitel: ein Wort, immer dieselbe Stelle, nichts darunter.
- Autos geschlossen, dazu Innenansichten. Höchstens ein Drittel des Rennens spielt innen.
- Kein Ende der Karte sichtbar. Kein Auto, Arm oder Kopf steckt in etwas.
- Knopf-Ritual höchstens einmal pro Folge.

**Recht**
- Aus den Referenzvideos nur die Machart, nie Figuren, Sprüche, Bilder oder Ton.
- Geräusche und Materialien nur mit freier Lizenz, Quelle in `03_produktion/quellen.md`.
- TikTok: Fassung ohne Musik hochladen, Song in der App hinzufügen. YouTube: nie die Fassung mit dem Song. Instagram: ohne Musik, bis geprüft.
- Nennung in jeder Beschreibung, solange diese Modelle vorkommen: 3D-Modelle (bearbeitet, CC BY 4.0, Sketchfab): „BMW M4 Competition“ von samsidparty, „Opel Corsa E 2014-2019“ von Merc_TV, „RED BULL ENERGY DRINK CAN“ von martin_dalm.
- Dieses Repository ist öffentlich. `material/`, Modelle, Song, Aufnahmen und Uploads nie hochladen. Schlüssel nie in den Chat oder ins Projekt schreiben.

## Vor jeder Abgabe

1. `python 03_produktion/blender/pruefung.py duell_0X_film` und die Treffer ansehen.
2. Alle Einstellungen im Halbsekundentakt als Bogen ansehen und die Geschichte prüfen: Wie kam er dahin? Ist der Schaden noch da? Gleiche Uhrzeit, gleiches Licht, gleiche Anbauteile? Große Momente ganz zu sehen?
3. Erst kleine Testbilder, dann Freigabe, dann lang rendern.
