"""Schnittplan einer Folge aus den Erzähleraufnahmen: Stimme, Schnittzeiten, Untertitel.
Aufruf: python film_plan.py <Ordner mit <Einstellung>_<Nr>.wav> <Ausgabeordner> [Folge, sonst 1]   -> stimme.wav, plan.json
Mehrere Fassungen je Einstellung: Die Spracherkennung wählt die verständlichste. Fehlt eine Aufnahme, wird ihre Länge geschätzt."""
import sys, json, re, wave, pathlib, difflib, numpy as np
SR = 44100; HIER = pathlib.Path(__file__).parent; TEMPO = 1.14
# Einstellung, Vorlauf, Nachlauf (Sekunden), Sätze. R = Rüdigers Satz
FILM = [('start',.55,.10,'Rüdiger muss die Mülltonne rausbringen.|Sie muss drei Meter vor, und er hat noch drei Minuten.'),('sultan',1.75,.75,'Das ist Sultan.|Sein Nachbar.'),
 ('platz',.20,.25,'Rüdiger hat den Platz reserviert.|Mit einem Handtuch.|Sultan nimmt ihn trotzdem.'),('wette',.25,.35,'Wer um acht da steht, bekommt den Platz.'),('rad',.25,.10,'Leider klemmt ein Rad.'),('knopf',.85,.15,'R'),
 ('stoss',.15,.35,'Er drückt ein kleines bisschen zu fest.'),('lauf',.20,.05,'Rüdiger rennt hinterher und wird mit 247 geblitzt.'),('blitz',.55,.30,'Den Führerschein darf er behalten.|Er war ja zu Fuß.'),
 ('ueber',.25,.55,'Sultan überholt mit 260.|Rüdiger bekommt noch sein Parfüm ab.'),('rampe',.15,.75,'Die Tonne nimmt die Rampe vom Autotransporter.'),('steckt',.80,.40,'Jetzt steckt sie in einem Flugzeug.'),('ham2',.38,.10,'R'),
 ('hoch',.20,.95,'Rüdiger nimmt das Treppenhaus.|Von außen.|Sultan nimmt den Aufzug.'),('flug',.55,.85,'Der Herr in Reihe zwölf hatte extra einen ruhigen Platz gebucht.'),('tritt',.15,.75,'Die Tonne klemmt schon wieder.|Rüdiger tritt einmal dagegen.'),
 ('komet',.45,.95,'Sie landet in der Nordsee.'),('held',.25,.35,'Rüdiger holt sie da wieder raus.'),('welle',.45,.40,'Der Einschlag macht eine Welle.|Zum Glück muss die in seine Richtung.'),('rauf',.50,.55,'Rüdiger springt auf die Tonne.|Sultan steht schon oben.'),('einlauf',1.7,0,''),('duell',.35,.45,'Sultan reitet die Welle auf dem Roller.|Ohne Hände.'),
 ('ankunft',.70,.55,'Um Punkt acht steht die Tonne auf Rüdigers Platz.|Das Handtuch ist jetzt in Dänemark.'),('alt',.55,.70,'Aber heute wird nur Altpapier abgeholt und kein Restmüll.|Sultan hat Rüdigers Müllkalender vertauscht.'),
 ('ende',.35,.10,'In der nächsten Folge muss Rüdiger Brötchen holen.|Der Bäcker schließt in drei Minuten.'),('ham3',.35,.72,'R')]
FILM2 = [('tor',.55,.15,'Rüdiger muss zwei Brötchen holen.|Der Bäcker schließt in drei Minuten.'),('sultan',1.75,.55,'Sultan will auch zwei.|Es gibt aber nur noch zwei.'),('ampel',.45,.65,'Die Ampel ist rot.|Rüdiger wartet.|Sultan nicht.'),('knopf',.85,.15,'R'),
 ('moebel',.30,.45,'Rüdiger kürzt durchs Möbelhaus ab.|Sultan hat die Pfeile umgedreht.'),('stuhl',.30,.65,'Er nimmt einen Bürostuhl.|Der hat Rollen, aber keine Bremse.'),('wasch',.30,.55,'Der kürzeste Weg geht durch die Waschanlage.|Rüdiger zahlt.|Sultan nicht.'),
 ('baecker',.35,.55,'Da ist der Bäcker.|Da war der Bäcker.'),('ham2',.38,.10,'R'),('erde',.30,.70,'Umdrehen darf er nicht, das ist eine Einbahnstraße.|Also fährt er einmal um die Erde.'),('wueste',1.15,.55,'Sultan hängt sich hinten dran.|Das spart Akku.'),
 ('mauer',1.35,0,''),('dschungel',1.35,0,''),('eis',1.5,0,''),('meer',.35,1.0,'Zum Bremsen nimmt er die Hausschuhe.'),('stopp',.75,.35,'Um Punkt sechs steht er vor der Tür.|Er kommt jetzt von der anderen Seite.'),
 ('pointe',.55,.95,'Die zwei Brötchen waren für Rüdiger zurückgelegt.|Sultan hat gesagt, er ist Rüdiger.'),('ende',.35,.15,'In der nächsten Folge muss Rüdiger eine Glühbirne wechseln.'),('ham3',.35,.72,'R')]
FILM3 = [('flur',1.05,.20,'Rüdiger muss die Glühbirne im Flur wechseln.|In vier Minuten kommt seine Schwester.'),('leiter',.30,.70,'Er braucht nur seine Leiter.|Sultan hat sie gerade verkauft.'),('knopf',.85,.15,'R'),
 ('turm',.30,.65,'Also stapelt Rüdiger seine Möbel.|Er ist sehr gründlich.'),('dach',.75,.65,'Leider ist er jetzt zu hoch.|Und die neue Birne ist kaputt.'),('fern',.40,.60,'Da hinten brennt noch eine.|Die nimmt er.'),
 ('tragen',.35,.55,'Rüdiger trägt den Leuchtturm nach Hause.|Sultan fährt ohne Licht.|Er hat ja jetzt welches.'),('dreh',.35,.95,'Der Leuchtturm passt nicht ganz.|Rüdiger dreht ihn trotzdem rein.'),('ham2',.38,.10,'R'),
 ('dunkel',.35,.80,'In ganz Deutschland geht das Licht aus.|Nur in seinem Flur nicht.'),('schiff',.60,.60,'Ein Schiff hält sich an den Leuchtturm.|Es kommt jetzt auch.'),('schwester',.40,.60,'Um Punkt acht ist es im Flur hell.|Seine Schwester braucht eine Sonnenbrille.|Sultan verkauft welche.'),
 ('pointe',.50,1.05,'Die alte Glühbirne war gar nicht kaputt.|Sultan lädt mit Rüdigers Strom seinen Roller.'),('ende',.35,.15,'In der nächsten Folge muss Rüdiger den Rasen mähen.'),('ham3',.35,.72,'R')]
DUELL1 = [('fenster', 0.6, 0.3, 'Rüdiger schaut aus dem Fenster.'),
 ('sultan', 0.7, 1.15, 'Wer fährt denn da so schnell?|Es ist Sultan.|Und er lacht Rüdiger aus.'),
 ('plan', 0.35, 0.95, 'Rüdigers Ego ist angefressen.|Er will schneller sein.'),
 ('knopf', 0.85, 0.15, 'R'),
 ('test', 0.45, 0.5, 'Null auf hundert in neunzehn Sekunden.|Rüdigers Schwester überholt.|Mit dem Rollator.'),
 ('vier', 0.45, 0.7, 'Und Sultan?|Vier Sekunden.'),
 ('klau', 0.45, 1.3, 'Rüdiger braucht mehr Leistung.|Der Nachbar mäht gerade seinen Rasen.|Jetzt nicht mehr.'),
 ('maeher', 0.3, 0.8, 'Zehn Minuten später sitzt der Motor perfekt.|Die Werkstatt eher weniger.'),
 ('dose', 0.4, 1.1, 'Sultan geht nur kurz tanken.|Und zwar Red Bull.'),
 ('flughafen', 0.45, 1.1, 'Rüdiger braucht etwas Größeres.|Der Flughafen hätte da was.'),
 ('turbine', 0.35, 1.0, 'Ein kurzer Test.|Das Garagentor wohnt jetzt beim Nachbarn.'),
 ('los', 0.55, 2.0, 'Und wer steht da an der Ampel?|Natürlich Sultan.'),
 ('gang2', 0.2, 0.75, 'Rüdiger schaltet in den zweiten Gang.'),
 ('gang3', 0.2, 0.7, 'Sultan auch.|Mit dem Ellenbogen.'),
 ('gang4', 0.35, 1.6, 'Da steht ein Blitzer.|Stand.'),
 ('gang6', 0.35, 0.45, 'Fünfter Gang.|Mehr hat der Corsa nicht.'),
 ('ham2', 0.38, 0.1, 'R'),
 ('wucht', 1.0, 0.6, 'Jetzt schon.'),
 ('vorne', 0.35, 1.0, 'Rüdiger ist vorne.|Eigentlich hat er schon gewonnen.|Eine Kurve.'),
 ('kurve', 0.45, 1.3, 'Sultan nimmt die Kurve.|Rüdiger nimmt das Haus.'),
 ('pointe', 0.55, 1.15, 'Es ist sein eigenes.|Punkt für Sultan.'),
 ('ende', 0.6, 1.1, 'Am Abend schauen beide fern.|Eine Reise nach Mallorca.|Doch es gibt nur noch einen Platz.'),
 ('ham3', 0.35, 0.72, 'R')]
DUELL2 = [('sofa', 0.9, 0.35, 'Rüdiger schaut ganz entspannt fern.|Eine Reise nach Mallorca, und es gibt nur noch einen Platz.'),
 ('sultan', 0.9, 1.0, 'Doch wer schaut denn da mit?|Es ist Sultan.'),
 ('ort', 0.35, 0.9, 'Buchen kann man nur vor Ort.|Wer zuerst da ist, darf mit.'),
 ('knopf', 0.85, 0.15, 'R'),
 ('haustuer', 0.5, 1.0, 'Rüdiger nimmt die Haustür.|Leider mit dem Auto.'),
 ('buero', 0.9, 0.6, 'Beide sind gleichzeitig da.|Doch das Reisebüro hat zu.|Vor Ort heißt nämlich: auf Mallorca.'),
 ('los', 0.35, 1.0, 'Also fahren sie eben nach Mallorca.'),
 ('stau', 0.45, 1.0, 'Stau.|Rüdiger bildet vorbildlich eine Rettungsgasse.|Sultan findet das sehr nett von ihm.'),
 ('alpen', 0.45, 1.2, 'Jetzt kommen die Alpen.|Außenrum würde Stunden dauern.|Doch Rüdiger hat ja noch den Rasenmäher dran.'),
 ('tunnel', 0.45, 0.5, 'Eine Stunde später ist der Tunnel fertig.|Doch Sultan fährt einfach oben drüber.|Quer.'),
 ('lawine', 0.9, 1.1, 'Der Tunnel ist jetzt eher zu.'),
 ('hafen', 0.45, 0.5, 'Die letzte Fähre ist weg.|Eigentlich ist das Rennen hier vorbei.'),
 ('ham2', 0.38, 0.1, 'R'),
 ('meer', 0.35, 1.5, 'Doch Rüdiger hat ja noch seine Geheimwaffe.'),
 ('flug', 0.35, 1.1, 'Rüdiger kann also übers Wasser fahren.|Sultan hat Red Bull im Tank.|Und kann jetzt fliegen.'),
 ('strand', 0.5, 0.4, 'Es wird knapp.|Und Rüdiger ist zuerst da.|Der letzte Platz gehört ihm.'),
 ('ticket', 0.35, 0.5, 'Eigentlich perfekt.|Doch der Flug startet in Deutschland.|In drei Minuten.'),
 ('pointe', 0.4, 1.2, 'Rüdiger muss also wieder zurück.|Sultan eher weniger.|Punkt für Sultan.'),
 ('ende', 0.35, 0.15, 'In der nächsten Folge gibt es nur noch einen Parkplatz.'),
 ('ham3', 0.35, 0.72, 'R')]
def laut(a): return a*(.11/max(1e-6, np.sqrt((a[abs(a) > .02]**2).mean())))
def lies(p, rate=SR):
    w = wave.open(str(p)); a = np.frombuffer(w.readframes(-1), np.int16).reshape(-1, w.getnchannels()).mean(1)/32768; q = w.getframerate(); return np.interp(np.arange(0,len(a),q/rate), np.arange(len(a)), a)
def lade(): a = lies(HIER/'ton/aufnahmen/das_ham_wa_gleich.wav'); i = np.where(abs(a) > .015)[0]; return laut(a[max(0,i[0]-800):i[-1]+2500])*1.1
def norm(s): return re.sub(r'[^a-zäöüß0-9 ]','',s.lower().replace('zweihundertsiebenundvierzig','247').replace('zweihundertsechzig','260').replace(' 3 ',' drei ').replace(' 8 ',' acht ').replace(' 12 ',' zwölf '))
_m = None
def hoere(p):
    """Wörter mit Zeiten, zwischengespeichert neben der Aufnahme."""
    global _m; c = p.with_suffix('.json')
    if c.exists(): return json.load(open(c))
    if _m is None:
        from faster_whisper import WhisperModel; _m = WhisperModel('small', compute_type='int8', cpu_threads=2)
    W = [(w.word.strip(),round(w.start,3),round(w.end,3)) for s in _m.transcribe(lies(p,16000).astype(np.float32), language='de', word_timestamps=True)[0] for w in s.words]; json.dump(W, open(c,'w'), ensure_ascii=False); return W
def zeiten(woerter, W, n):
    """Ordnet die gehörten Zeiten den Wörtern des Drehbuchs zu, Lücken werden gleichmäßig gefüllt."""
    a = [norm(w) for w in woerter]; b = [norm(w[0]) for w in W]; Z = [None]*len(a)
    for x,y,l in difflib.SequenceMatcher(None,a,b,False).get_matching_blocks():
        for i in range(l): Z[x+i] = [W[y+i][1],W[y+i][2]]
    i = 0
    while i < len(Z):
        if Z[i] is None:
            j = i
            while j < len(Z) and Z[j] is None: j += 1
            v = Z[i-1][1] if i else (W[0][1] if W else 0); e = Z[j][0] if j < len(Z) else max(v+.2, W[-1][2] if W else n); l = [len(w)+1 for w in woerter[i:j]]; p = v
            for q in range(j-i): d = (e-v)*l[q]/sum(l); Z[i+q] = [p,p+d]; p += d
            i = j
        else: i += 1
    return Z
if __name__ == '__main__':
    ein, aus = map(pathlib.Path, sys.argv[1:3]); FILM = {'2':FILM2,'3':FILM3,'d1':DUELL1,'d2':DUELL2}.get((sys.argv[3:]+['1'])[0],FILM); aus.mkdir(parents=True, exist_ok=True); R = lade(); t = 0; T = []; S = []; U = []; SA = []; info = []
    for n,vor,nach,text in FILM:
        a0 = t; t += vor; saetze = text.split('|'); woerter = [w for s in saetze for w in s.split()]
        if not text: t = round((t+nach)*24)/24; S.append((n,round(a0,4),round(t,4))); continue
        if text == 'R':
            d = len(R)/SR; T.append((t,R)); SA.append((n,round(t,3),round(t+d,3),'R')); W = 'Das ham wa gleich.'.split(); L = [5,4,3,8]; p = t
            for w,l in zip(W,L): U.append((round(p,3),round(p+d*l/20,3),w)); p += d*l/20
            t += d
        else:
            best = None
            for p in sorted(ein.glob(n+'_*.wav')):
                W = hoere(p); g = difflib.SequenceMatcher(None,norm(' '.join(woerter)),norm(' '.join(w[0] for w in W))).ratio(); best = max(best or (0,), (round(g,3),str(p),W), key=lambda q: q[0])
            if best: a = laut(lies(best[1])); i = np.where(abs(a) > .012)[0]; i0 = max(0,i[0]-600); a = a[i0:i[-1]+2600]; Z = [((x-i0/SR)/TEMPO,(y-i0/SR)/TEMPO) for x,y in zeiten(woerter,best[2],len(a)/SR)]; d = len(a)/SR/TEMPO; T.append((t,a)); info.append((n,best[0],pathlib.Path(best[1]).name))
            else:
                L = [len(w)+1.6+(4 if w[-1] in '.!' else 0) for w in woerter]; d = sum(L)/15.5; p = 0; Z = []; info.append((n,'geschätzt'))
                for l in L: Z.append((p,p+l/15.5)); p += l/15.5
            i = 0
            for s in saetze: k = len(s.split()); SA.append((n,round(t+max(0,Z[i][0]),3),round(t+Z[i+k-1][1],3),s)); i += k
            U += [(round(t+max(0,x),3),round(t+max(x+.08,y),3),w) for (x,y),w in zip(Z,woerter)]; t += d
        U[-1] = (U[-1][0],round(U[-1][1]+.22,3),U[-1][2]); t = round((t+nach)*24)/24; S.append((n,round(a0,4),round(t,4)))
    import subprocess; o = np.zeros(int((t+.1)*SR))
    for b,a in T:
        if a is not R: a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={TEMPO}','-f','f32le','-'], input=a.astype('<f4').tobytes(), capture_output=True).stdout,'<f4')
        i = int(b*SR); o[i:i+len(a)] += a[:len(o)-i]
    w = wave.open(str(aus/'stimme.wav'),'w'); w.setparams((1,2,SR,0,'NONE','')); w.writeframes((np.clip(o,-.98,.98)*32767).astype('<i2').tobytes()); json.dump({'schnitt':S,'saetze':SA,'worte':U,'dauer':t}, open(aus/'plan.json','w'), ensure_ascii=False, indent=0)
    for q in info: print(*q)
    for n,a,b in S: print(f'{n:9s}{a:6.2f}{b:7.2f}{b-a:6.2f}')
