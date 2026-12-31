"""Schnittplan von Folge 1 aus dem Sprechertext. Erzeugt Platzhalterstimme, Schnittzeiten und Untertitel.
Aufruf: python film_plan.py <Stimmenordner> <Ausgabeordner>   -> stimme.wav, plan.json
Mit fertigem Erzähler (ElevenLabs) nur sprich() ersetzen, alle Schnitte passen sich von selbst an."""
import sys, json, re, wave, pathlib, numpy as np
SR = 44100; HIER = pathlib.Path(__file__).parent
# Einstellung, Vorlauf, Nachlauf (Sekunden), Sätze. R = Rüdigers Satz
FILM = [('start',.75,.25,'Rüdiger bringt die Tonne raus.|Drei Meter.|Zwei Minuten.'),('rad',.45,.35,'Das Rad klemmt.|Es sucht Streit.'),('knopf',.85,.25,'R'),
 ('gaerten',.55,.45,'Er schiebt mit Gefühl.|Das Gefühl ist Wut.'),('blitz',.75,.75,'Er wird geblitzt.|Zu Fuß.'),('pause',.45,.55,'Die Müllabfuhr macht Pause.|Einer lebt noch.'),
 ('schanze',.50,.45,'Er springt vier Kilometer.|Punktabzug wegen Hausschuhen.'),('wolke',.45,.30,'Die Tonne parkt in einer Wolke.|Über Bremen regnet es Klopapier.|Gebrauchtes.'),('ham2',.45,.25,'R'),
 ('leiter',.35,.35,'Er holt die kleine Leiter.|Die große ist für drinnen.'),('flug',.55,.45,'Reihe zwölf bekommt Würstchen.|Die Aussicht war gratis.'),('tritt',.20,.25,'Ein sanfter Tritt.'),('nordsee',.95,.65,'Die Nordsee ist jetzt in Sibirien.'),
 ('russland',.35,.35,'Russland vermietet Strandkörbe.|Minus vierzig Grad.|Meerblick.'),('welle',.80,.90,'Rüdiger surft nach Hause.|Rechts vor links.'),('wal',.35,.40,'Acht Uhr.|Die Tonne steht.|Das war der Wal.'),
 ('altpapier',.70,.50,'Heute ist leider Altpapier.'),('ende',.45,.30,'Die Würstchen sind durch.|Rüdiger muss Brötchen holen.|Deutschland zittert.'),('ham3',.40,.70,'R')]
def laut(a): return a*(.11/max(1e-6, np.sqrt((a[abs(a) > .02]**2).mean())))
def lade():
    w = wave.open(str(HIER/'ton/aufnahmen/das_ham_wa_gleich.wav')); a = np.frombuffer(w.readframes(-1), np.int16).reshape(-1, w.getnchannels()).mean(1)/32768; q = w.getframerate(); a = np.interp(np.arange(0,len(a),q/SR), np.arange(len(a)), a); i = np.where(abs(a) > .015)[0]; return laut(a[max(0,i[0]-800):i[-1]+2500])*1.1
def stimme(ordner):
    from piper import PiperVoice, SynthesisConfig
    v = PiperVoice.load(str(pathlib.Path(ordner)/'de_DE-thorsten-medium.onnx'))
    def sprich(s):
        c = list(v.synthesize(s, SynthesisConfig(length_scale=.80))); a = np.concatenate([x.audio_float_array for x in c]); h = c[0].sample_rate*.86; a = np.interp(np.arange(0,len(a),h/SR), np.arange(len(a)), a); i = np.where(abs(a) > .015)[0]; return laut(a[max(0,i[0]-600):i[-1]+1800])
    return sprich
if __name__ == '__main__':
    aus = pathlib.Path(sys.argv[2]); aus.mkdir(parents=True, exist_ok=True); sprich = stimme(sys.argv[1]); R = lade(); t = 0; T = []; S = []; U = []; SA = []
    for n,vor,nach,text in FILM:
        a0 = t; t += vor
        for k,s in enumerate(text.split('|')):
            if k: t += .26
            a = R if s == 'R' else sprich(s); T.append((t,a)); d = len(a)/SR; SA.append((n,round(t,3),round(t+d,3),s)); W = 'Das ham wa gleich.'.split() if s == 'R' else s.split(); L = [len(w)+1.6+(1.2 if w[-1] in '.!' else 0) for w in W]; p = t
            for w,l in zip(W,L): U.append((round(p,3),round(p+d*l/sum(L),3),w)); p += d*l/sum(L)
            U[-1] = (U[-1][0],round(U[-1][1]+.22,3),U[-1][2]); t += d
        t = round((t+nach)*24)/24; S.append((n,round(a0,4),round(t,4)))
    o = np.zeros(int((t+.1)*SR))
    for b,a in T: i = int(b*SR); o[i:i+len(a)] += a[:len(o)-i]
    w = wave.open(str(aus/'stimme.wav'),'w'); w.setparams((1,2,SR,0,'NONE','')); w.writeframes((np.clip(o,-.98,.98)*32767).astype('<i2').tobytes()); json.dump({'schnitt':S,'saetze':SA,'worte':U,'dauer':t}, open(aus/'plan.json','w'), ensure_ascii=False, indent=0)
    for n,a,b in S: print(f'{n:10s}{a:6.2f}{b:7.2f}{b-a:6.2f}')
