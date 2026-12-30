"""Schreibt posts.md: Titel, Beschreibung, Hashtags und erster Kommentar für alle 30 Folgen. Aufruf: python 04_kanal/posts.py"""
from pathlib import Path
# Nr | Titel | Beschreibung | erster Kommentar | eigene Hashtags
D = '''1|Rüdiger bringt den Müll raus|Drei Meter bis zur Straße. Was soll da schiefgehen.|Welche Aufgabe hast du heute wieder verschoben?|müll haushalt
2|Rüdiger holt Brötchen|Zwei Stück. Er hat jetzt eine ganze Bäckerei.|Zwei Brötchen oder gleich der ganze Laden?|brötchen bäckerei
3|Rüdiger wechselt eine Glühbirne|Eine Birne. Deutschland war kurz dunkel.|Wer wechselt bei euch die Birnen?|glühbirne heimwerken
4|Rüdiger mäht den Rasen|Vier Quadratmeter. Von oben sieht es sehr ordentlich aus.|Mäht hier jemand auch einfach weiter?|rasenmähen garten
5|Rüdiger öffnet ein Gurkenglas|Der Deckel hält. Die Stadt dreht sich.|Wer bekommt bei euch die Gläser auf?|gurkenglas küche
6|Rüdiger nimmt ein Paket an|Er wurde zugestellt.|Hat bei euch wirklich mal jemand geklingelt?|paket lieferung
7|Rüdiger pumpt ein Fahrrad auf|Er drückt mit dem Finger. Noch etwas weich.|Wann war dein Reifen zuletzt hart genug?|fahrrad garage
8|Rüdiger kocht Kaffee|Eine Kanne. Das Land ist wach bis Donnerstag.|Kaffee oder Tee? Antworte ehrlich.|kaffee montag
9|Rüdiger hängt ein Bild auf|Gerade ist, wenn alles andere schief ist.|Hängt bei dir gerade etwas schief?|heimwerken wohnung
10|Rüdiger putzt ein Fenster|Ein Fleck. Dahinter war Dänemark.|Wie lange wartet dein Fenster schon?|fensterputzen haushalt
11|Rüdiger sucht eine Socke|Hier liegen alle. Auch deine.|Wie viele Einzelsocken hast du?|socken wäsche
12|Rüdiger gießt Blumen|Drei Tulpen. Der Fluss biegt jetzt links ab.|Welche Pflanze hast du auf dem Gewissen?|blumen nachbar
13|Rüdiger erwischt den Bus|Der Bus fährt ab. Die Straße kommt zurück.|Rennst du noch oder wartest du schon?|bus öpnv
14|Rüdiger vertreibt eine Wespe|Zweitausend Menschen sind sehr ruhig geblieben.|Stillhalten oder wegrennen?|wespe sommer
15|Rüdiger baut ein Regal auf|Eine Schraube fehlt. Die Stadt war nur gesteckt.|Wie viele Schrauben hattest du übrig?|regal möbelaufbau
16|Rüdiger repariert das Internet|Er hat Deutschland aus- und wieder eingeschaltet.|Wie viele Balken hast du gerade?|wlan internet
17|Rüdiger räumt Schnee|Der Haufen hat jetzt eine Postleitzahl.|Räumst du zu dir oder zum Nachbarn?|schnee winter
18|Rüdiger wirft einen Brief ein|Zwanzig Gramm. Expressversand.|Wann hast du zuletzt einen Brief geschrieben?|brief post
19|Rüdiger backt einen Kuchen|Hochofen, Umluft, mittlere Schiene.|Wessen Geburtstag hast du schon vergessen?|backen geburtstag
20|Rüdiger zahlt passend|Moment, er hat es klein.|Karte oder passend?|supermarkt kasse
21|Rüdiger lässt Badewasser ein|Achtunddreißig Grad. Auf dem Rhein hat er Vorfahrt.|Baden oder duschen?|badewanne rhein
22|Rüdiger stellt den Wecker|Zur Sicherheit weiht er das Land ein.|Wie oft drückst du auf Schlummern?|wecker schlaf
23|Rüdiger druckt eine Seite|Schriftgröße zwölf. Meter.|Welche Farbe fehlt deinem Drucker angeblich?|drucker büro
24|Rüdiger macht den Grill an|Diese Wurst heißt Bernd.|Wer bringt bei euch immer Nudelsalat mit?|grillen sommer
25|Rüdiger sucht die Fernbedienung|Das Wohnzimmer hat jetzt ein Museum.|Wo lag deine zuletzt?|fernbedienung sofa
26|Rüdiger ölt eine Tür|Ein Tropfen. Ein Hotel hat jetzt wirklich Meerblick.|Was quietscht bei dir seit Jahren?|heimwerken quietschen
27|Rüdiger liest den Stromzähler ab|Er brauchte etwas mehr Licht.|Kennst du deinen Zählerstand?|strom keller
28|Rüdiger besorgt ein Ei|Die Hühner haben jetzt die Mehrheit.|Würdest du ein Huhn wählen?|eier hühner
29|Rüdiger packt einen Koffer|Falls es dort kein Haus gibt.|Handgepäck oder ganzer Hausstand?|koffer urlaub
30|Rüdiger näht einen Knopf an|Der siebte Knopf. Es hängt etwas mehr daran als gedacht.|Hast du gemerkt, womit Folge 1 anfängt?|nähen staffelfinale'''
FEST = '#rüdigereskaliert #dashamwagleich #animation #humor #deutsch'
o = ['# Veröffentlichungstexte für alle 30 Folgen', '', 'Zum Kopieren. Der Titel ist für YouTube, die Beschreibung passt auf alle drei Plattformen. Den ersten Kommentar selbst schreiben und anpinnen.', '']
Z = [x.split('|') for x in D.split('\n')]; assert [int(z[0]) for z in Z] == list(range(1,31)) and all(len(z) == 5 for z in Z)
for n, t, b, k, h in Z:
    assert len(t) <= 60, t; o += [f'## Folge {n}', '', f'**Titel:** {t} #Shorts', '', f'> {b}', '>', f'> {FEST} '+' '.join('#'+x for x in h.split()), '', f'**Erster Kommentar:** {k}', '']
(Path(__file__).parent/'posts.md').write_text('\n'.join(o), encoding='utf-8'); print(len(Z), 'Folgen')
