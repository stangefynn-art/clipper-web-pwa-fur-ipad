"""Ton von Folge 1 (neuer Look), nur echte CC0-Aufnahmen, Zeiten aus plan.json.
Aufruf: python ton_film_01.py <Clip-Ordner> <plan.json> <stimme.wav> <Musik.wav oder -> <aus.wav>"""
import sys, json, subprocess, numpy as np, soundfile as sf
from pathlib import Path
R = 44100; C = Path(sys.argv[1]); P = json.load(open(sys.argv[2])); N = int(P['dauer']*R); A = {n:a for n,a,b in P['schnitt']}; D = {n:b-a for n,a,b in P['schnitt']}
s = lambda n, k=0: [q[1] for q in P['saetze'] if q[0] == n][k]-A[n]
def lade(p, b=0, d=None, af=''): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(b),*(['-t',str(d)] if d else []),'-i',str(p),'-af',f'aresample={R}'+af,'-ac','1','-f','s16le','-'], capture_output=True, check=True).stdout, np.int16)/32768
def pegel(x, db): return x*10**(db/20)/np.sqrt((x**2).mean()+1e-9)
def rand_(x, a=.01, b=.06): x = x.copy(); i, j = max(1,int(a*R)), max(1,int(b*R)); i, j = min(i,len(x)//2), min(j,len(x)//2); x[:i] *= np.linspace(0,1,i); x[-j:] *= np.linspace(1,0,j); return x
S = np.zeros((N,2)); QUELLEN = set()
def g(n, t, clip, db, b=0, d=None, tempo=1, pan=0, an=.005, ab=.08, af='', loop=False):
    """Geräusch in Einstellung n nach t Sekunden. tempo < 1 = tiefer und länger. Bilder- und Tonschnitt fallen zusammen: am Szenenende ausblenden."""
    QUELLEN.add(clip); x = lade(C/f'{clip}.wav', b, d*tempo if d and not loop else None, (f',asetrate={R}*{tempo},aresample={R}' if tempo != 1 else '')+af)
    if loop:
        q = int(.15*R); o = x
        while len(o) < d*R: o = np.concatenate([o[:-q], o[-q:]*np.linspace(1,0,q)+x[:q]*np.linspace(0,1,q), x[q:]])
        x = o[:int(d*R)]
    x = rand_(pegel(x, db), an, ab); i = int((A[n]+t)*R); x = x[:N-i]; w = (pan+1)*np.pi/4; S[i:i+len(x),0] += x*np.cos(w)*1.414; S[i:i+len(x),1] += x*np.sin(w)*1.414
def lauf(n, a, b, db=-24):
    g(n, a, '105053', db, 0, b-a, .85, loop=True, ab=.2); g(n, a, '389658', db+1, 2.2, b-a, 1.1, ab=.2)
def ruckel(n):
    for q in (0,.30,.62): g(n, s(n)+q, '389665', -21, .35, .5, .7)
g('start',0,'389742',-33,0,D['start'],loop=True,ab=.3); g('start',2.95,'414671',-24,pan=.3)
for c in (.18,.62,1.05,1.42): g('rad',c-.10,'399453',-25,.4+c*.4,.26,1.35); g('rad',c,'427390',-29,0,.35)
g('knopf',.46,'418229',-15,.2,.5,1.5); g('knopf',.10,'426256',-31,.5,.4); ruckel('knopf')
g('gaerten',0,'109359',-14,.95,.6); lauf('gaerten',0,D['gaerten'])
for i,q in enumerate((34,28,23,18,13.4)): t = (39.5-.55-q)/9.6; g('gaerten',t,('109359','164472','354095','406278','164472')[i],-16,1.0 if i == 0 else 0,.6,pan=(-.3,.3,-.2,.2,0)[i]); g('gaerten',t,'332668',-18,0,.4)
g('gaerten',1.6,'341937',-27,0,D['gaerten']-1.6,an=.5)
tf = s('blitz')+.62
g('blitz',0,'319184',-34,2,D['blitz'],an=.02,ab=.2); lauf('blitz',0,tf+.35); g('blitz',.5,'406164',-29,.2,.9,pan=-.5); g('blitz',tf-.04,'398412',-15); g('blitz',tf,'428904',-24,.8,.7); g('blitz',tf+.02,'411841',-18,3.9,1.2,1.3,an=.2,ab=.5); g('blitz',tf+.4,'341937',-29,0,D['blitz']-tf-.4,an=.2)
t1 = s('pause',1); g('pause',0,'319184',-40,4,D['pause']); g('pause',0,'428931',-25,2,D['pause'],.9); g('pause',t1-.7,'411841',-21,3.7,1.5,1.3,.3,.4,.6); g('pause',t1-.15,'138029',-26,0,1.0); g('pause',D['pause']-.35,'406278',-22,0,.3)
g('schanze',0,'407029',-23,4.8,D['schanze'],an=.05,ab=.2); g('schanze',.05,'402238',-18,0,1.2,.7); g('schanze',.4,'432329',-27,.4,1.8,an=.2,ab=.5)
for q in (s('schanze',1)-.55,s('schanze',1)-.35,s('schanze',1)+.10): g('schanze',q,'406278',-22,0,.3,1.3)
g('schanze',s('schanze',1)+.2,'333392',-25,.2,D['schanze']-s('schanze',1)-.2,ab=.2)
g('wolke',0,'402238',-17,0,.5,1.2); g('wolke',.38,'389665',-15,.3,.7,.6); g('wolke',.95,'397449',-22,.2,.5); g('wolke',1.4,'426256',-29,.3,3.2,.9,an=.2,ab=.6); g('wolke',0,'407029',-34,0,D['wolke'],an=.3,ab=.3)
g('ham2',0,'426256',-33,.3,D['ham2']); ruckel('ham2')
g('leiter',.04,'386203',-20,0,.5)
for i in range(16): g('leiter',.45+.5*(i/16)**.45,'386203',-24+i*.3,0,.12,1+.06*i)
g('leiter',.95,'332668',-15,0,.4,.8); g('leiter',.95,'427390',-22)
for i in range(int((D['leiter']-1.1)*6)): g('leiter',1.1+i/6,'406278',-29,0,.12,1.2+.1*(i%2),pan=(-.2,.2)[i%2])
g('flug',0,'418385',-30,2,D['flug'],ab=.05); [g('flug',.05+i/6,'406278',-31,0,.12,1.3,af=',lowpass=f=1500') for i in range(5)]; g('flug',1.05,'418229',-21,.2,.4,1.8); g('flug',s('flug',1),'341937',-30,0,D['flug']-s('flug',1),af=',lowpass=f=2500')
tk = s('tritt')+.55; g('tritt',0,'407029',-32,0,D['tritt']); g('tritt',tk-.2,'395342',-19,0,.4); g('tritt',tk,'405705',-13,0,.6); g('tritt',tk,'427390',-17); g('tritt',tk+.05,'402238',-18,.1,.7,.8)
g('nordsee',0,'425074',-33,0,D['nordsee'],ab=.2); g('nordsee',0,'162408',-20,0,.5,1.2,an=.02,ab=.1); g('nordsee',.48,'435414',-13,0,.9,.75); g('nordsee',.52,'417752',-19,.4,1.0,.8,ab=.5); g('nordsee',.8,'174892',-31,3,1.5); g('nordsee',D['nordsee']-1.05,'431390',-18,0,1.05,.9,an=.2,ab=.1); g('nordsee',D['nordsee']-.45,'190580',-24,.2,.4)
g('russland',0,'407029',-29,0,D['russland'],ab=.2); g('russland',.4,'425074',-29,1,D['russland']-.4,an=.2,ab=.3); g('russland',.53,'332668',-14,0,.4,1.1); g('russland',.53,'406278',-17,0,.3); g('russland',1.0,'174892',-28,5.5,1.2); g('russland',s('russland',2)+.05,'233171',-24,0,.9,.7)
th = s('welle',1)-.15; g('welle',0,'431390',-28,0,th,.6,an=.3,ab=.4); g('welle',0,'425074',-27,.5,D['welle'],an=.3,ab=.2); g('welle',th,'417752',-24,.5,1.8,ab=.5); g('welle',th+.15,'406164',-22,.2,.7,pan=.3); g('welle',.9,'420716',-32,1.0,1.4,ab=.4); g('welle',D['welle']-.75,'417752',-15,.5,.75,.8)
g('wal',0,'222879',-26,0,1.2,ab=.4); g('wal',0,'389742',-38,0,D['wal'],loop=True); g('wal',s('wal',1)-.38,'435257',-17,0,1.5,.42,ab=.3,af=',lowpass=f=1400'); g('wal',D['wal']-1.0,'417752',-30,.8,.9)
ta = s('altpapier')+.05; g('altpapier',0,'389712',-22,0,ta+.1,ab=.1); g('altpapier',ta-.35,'393663',-18,.5,1.4,ab=.6); g('altpapier',ta,'389742',-37,0,D['altpapier']-ta)
g('ende',.08,'402238',-22,.2,.5,1.3); g('ende',.1,'341937',-28,0,D['ende']-.1); g('ende',s('ende',1)-.1,'426256',-25,.5,.6); g('ende',0,'389742',-38,0,D['ende'],loop=True); ruckel('ham3')
V, sr = sf.read(sys.argv[3]); V = np.interp(np.arange(N)*sr/R, np.arange(len(V)), V); V = pegel(V, -18.5); h = np.convolve(np.abs(V), np.ones(int(.12*R))/int(.12*R), 'same'); duck = 1-.74*np.clip(h/h.max()*6, 0, 1); O = S*duck[:,None]+V[:,None]
if sys.argv[4] != '-':
    m = lade(sys.argv[4], max(0, 7.45-A['gaerten']), None); v = max(0, A['gaerten']-7.45); m = np.concatenate([np.zeros(int(v*R)), pegel(m, -31)]); k = int(1.0*R)   # Drop genau auf den ersten Schubs
    while len(m) < N: m = np.concatenate([m[:-k], m[-k:]*np.linspace(1,0,k)+m[int(16*R):int(17*R)]*np.linspace(0,1,k), m[int(17*R):]])
    O += (rand_(m[:N], .3, .8)*duck)[:,None]
sf.write(sys.argv[5], np.tanh(O*1.1)*.9, R); print('dauer', round(N/R,2), 'Clips', ' '.join(sorted(QUELLEN)))
