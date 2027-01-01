"""Ton von Folge 1 bis 3 (die Folge erkennt das Skript am Plan), nur echte CC0-Aufnahmen, Zeiten aus plan.json.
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
def rollt(n, a, b, db=-26): g(n, a, '105053', db, 0, b-a, 1.25, loop=True, ab=.1)   # E-Roller
def rasen(n, a, b, db=0): lauf(n,a,b,-22+db); g(n,a,'386384',-25+db,0,b-a,.8,loop=True,an=.2,ab=.1); g(n,a,'407029',-25+db,1,b-a,1.4,an=.2,ab=.1)
ZWEI = 'tor' in D; DREI = 'flur' in D
if not ZWEI and not DREI:
    g('start',0,'389742',-33,0,D['start'],loop=True,ab=.3); tb = s('start',1)+.35; g('start',tb,'426256',-28,.3,.5); g('start',tb+.02,'414671',-23,pan=.3)
    tf = s('sultan')-.10; g('sultan',0,'389742',-36,0,.6); g('sultan',.45,'411841',-20,3.2,1.0,1.4,an=.3,ab=.2,pan=.5); rollt('sultan',.45,tf-.1,-24); g('sultan',tf-.45,'340606',-17,.2,.5,1.3); g('sultan',tf-.03,'402238',-14,0,.5,.7); g('sultan',tf,'332668',-11,0,.5,.8); g('sultan',tf,'435414',-22,0,.8,.6); g('sultan',tf+.80,'418229',-24,.2,.4,2.2)
    w = s('platz',2)+.42; g('platz',w-.6,'411841',-17,3.6,.7,1.4,an=.15,ab=.2,pan=.4); g('platz',w-.35,'340606',-17,.2,.45,1.3); g('platz',w,'405705',-17,0,.5); g('platz',w,'332668',-15,0,.4,.8); g('platz',s('platz',1),'426256',-26,.5,.5); g('platz',0,'389742',-38,0,D['platz'],loop=True)
    g('wette',0,'407029',-29,1,D['wette']); [g('wette',q*.28+.3,'341937',-25,q*.3,.22,1.6) for q in range(int(D['wette']/.28)-1)]; g('wette',.32,'332668',-18,0,.5,.6)
    for c in (.18,.62,1.05,1.42): g('rad',c-.10,'399453',-25,.4+c*.4,.26,1.35); g('rad',c,'427390',-28,0,.35)
    g('knopf',.46,'418229',-15,.2,.5,1.5); g('knopf',.10,'426256',-31,.5,.4); ruckel('knopf')
    g('stoss',.28,'395342',-20,0,.3); g('stoss',.52,'332668',-9,0,.6,.7); g('stoss',.52,'435414',-15,0,1.0,.8); g('stoss',.53,'109359',-13,.95,.7); g('stoss',.62,'354095',-17); g('stoss',.55,'427390',-14); g('stoss',.6,'411841',-17,3.9,1.2,1.3,ab=.5); g('stoss',.75,'333412',-20,0,.6,.8,pan=.4)
    rasen('lauf',0,D['lauf']); g('lauf',.35,'402238',-17,0,.6,.8); [g('lauf',q,'411841',-21,3.9,.6,1.7,pan=(-1)**i*.7,an=.1,ab=.3) for i,q in enumerate((1.2,1.7,2.1,2.45,2.8,3.1)) if q < D['lauf']-.2]
    tb = .42; rasen('blitz',0,tb+.3); g('blitz',tb-.04,'398412',-12); g('blitz',tb,'428904',-21,.8,.7); g('blitz',tb+.02,'411841',-15,3.9,1.2,1.4,an=.05,ab=.5); g('blitz',0,'319184',-36,2,D['blitz'],an=.02,ab=.2); g('blitz',s('blitz',1)-.05,'406278',-22,0,.3,1.3)
    t1 = s('ueber',1); rasen('ueber',0,D['ueber'],-3); rollt('ueber',0,D['ueber'],-23); [g('ueber',t1-.10+.26*q,'334672',-17,.05,.22,1.6,an=.01,ab=.06) for q in range(4)]; g('ueber',D['ueber']-.45,'411841',-15,3.7,.45,1.7,an=.05,ab=.1,pan=-.4)
    tr = min(1.35,D['rampe']*.45); rasen('rampe',0,tr+.5,-2); g('rampe',tr,'427390',-13); g('rampe',tr,'340606',-14,0,.4,1.1); g('rampe',tr+.26,'402238',-12,0,.7,.7); g('rampe',tr+.28,'162408',-19,0,D['rampe']-tr-.28,1.1,an=.05); g('rampe',tr+.55,'340606',-20,.4,.6,1.6)
    g('steckt',0,'162408',-20,0,D['steckt'],.7,an=.1,ab=.3); g('steckt',.2,'402238',-16,0,.5,1.2); g('steckt',.62,'332668',-9,0,.5,.8); g('steckt',.62,'427390',-12); g('steckt',.63,'435414',-19,0,1,.9); g('steckt',.75,'397449',-24,.2,.5)
    g('ham2',0,'319184',-36,3,D['ham2']); ruckel('ham2'); s2 = s('hoch',2); rasen('hoch',0,D['hoch']-.55,-3); [g('hoch',.2+q*.31,'332668',-22,0,.25,1.5+.1*(q%3),pan=(-1)**q*.3) for q in range(int((D['hoch']-.9)/.31))]; g('hoch',s2+.25,'418229',-19,.2,.4,2.6,pan=.3); g('hoch',s2+.7,'398412',-22,pan=.3); g('hoch',D['hoch']-.55,'402238',-12,0,.55,.7)
    g('flug',0,'418385',-29,2,D['flug'],ab=.05); [g('flug',.05+i/6,'406278',-29,0,.12,1.3,af=',lowpass=f=1500') for i in range(6)]; g('flug',D['flug']-.95,'386203',-22,0,.2); g('flug',D['flug']-.68,'332668',-15,0,.3,1.4)
    t1 = s('tritt',1); tk = t1+.62; g('tritt',0,'407029',-26,0,D['tritt']); g('tritt',0,'162408',-29,0,D['tritt'],.7); [g('tritt',q,'399453',-23,.5,.24,1.3) for q in (.3,.7,1.1) if q < t1-.3]; g('tritt',tk-.2,'395342',-16,0,.4); g('tritt',tk,'332668',-8,0,.6,.7); g('tritt',tk,'427390',-13); g('tritt',tk,'435414',-15,0,1.0,.9); g('tritt',tk+.08,'402238',-14,.1,.7,.8)
    ti = D['komet']-.62; g('komet',0,'386384',-20,0,ti,.6,loop=True,an=.3,ab=.05); g('komet',0,'162408',-20,0,ti,.8,an=.6,ab=.05); g('komet',ti,'435414',-8,0,.62,.55); g('komet',ti,'332668',-10,0,.6,.6); g('komet',ti+.03,'417752',-17,.4,.59,.7)
    g('held',0,'407029',-20,0,D['held'],1.5,ab=.1); g('held',0,'435414',-20,.3,1.2,.5,ab=.6); g('held',.05,'402238',-15,0,.6,.7); g('held',D['held']-.6,'411841',-17,3.7,.6,1.5,an=.2,ab=.1)
    g('welle',0,'398038',-10); g('welle',0,'332668',-8,0,.6,.5); g('welle',0,'431390',-20,0,D['welle'],.6,an=.3,ab=.2); g('welle',.3,'425074',-21,.5,D['welle']-.3,an=.4,ab=.2); g('welle',.2,'417752',-20,.4,1.8,.7,ab=.5); ts = .55; g('rauf',0,'425074',-21,2,D['rauf'],1.1); g('rauf',ts-.05,'417752',-15,.4,1.0,1.2,ab=.4); g('rauf',ts+.45,'332668',-13,0,.4,.9); g('rauf',s('rauf',1)-.3,'402238',-17,0,.5,1.1); g('rauf',D['rauf']-.6,'411841',-17,3.9,.6,1.1,an=.2,ab=.1); g('einlauf',0,'417752',-13,.5,1.5,.7); g('einlauf',0,'425074',-19,.5,D['einlauf'],an=.05,ab=.2); g('einlauf',0,'398038',-16); g('einlauf',.9,'420716',-26,1.0,.8,ab=.3)
    t1 = s('duell',1); g('duell',0,'425074',-22,3,D['duell'],1.2); g('duell',.1,'417752',-22,.4,1.4); g('duell',D['duell']-.9,'174892',-28,3,.9)
    th = s('ankunft')+1.0; g('ankunft',0,'425074',-19,.5,th+.4,.9,ab=.5); g('ankunft',0,'431390',-22,0,th-.2,.7,ab=.3); g('ankunft',th-.35,'417752',-15,.4,1.6,.9,ab=.6); g('ankunft',th,'427390',-12); g('ankunft',th,'332668',-13,0,.4,.9); g('ankunft',th+.2,'222879',-25,0,1.8,ab=.6); g('ankunft',th-.1,'402238',-20,0,.6,1.3,pan=-.5); [g('ankunft',th+.2+.39*q,'398038',-26,0,.2,1.7) for q in range(6)]
    t1 = s('alt',1); g('alt',0,'389712',-20,0,1.0,ab=.15); g('alt',.60,'393663',-17,.5,1.3,ab=.6); g('alt',1.5,'406278',-20,0,.3); g('alt',1.65,'426256',-23,.5,.8); g('alt',2.3,'427390',-22); g('alt',t1,'402238',-21,0,.4,1.4); g('alt',t1+1.25,'332668',-13,0,.4,.9); g('alt',t1+1.3,'432329',-28,.4,1.2,ab=.3); g('alt',D['alt']-1.2,'389712',-24,2,1.2,1.1); g('alt',0,'389742',-38,0,D['alt'],loop=True)
    g('ende',0,'402238',-14,0,.6,.7); g('ende',.02,'332668',-14,0,.5,.7); g('ende',.30,'426256',-24,.5,.4); t1 = s('ende',1); rollt('ende',max(0,t1-.1),min(D['ende'],t1+1.9),-25); ruckel('ham3'); l_ = s('ham3')+1.10; g('ham3',l_+.1,'389658',-14,2.2,D['ham3']-l_-.1,1.2); g('ham3',l_+.2,'402238',-12,0,.4,.8); g('ham3',D['ham3']-.16,'332668',-9,0,.16,.8,ab=.03)
elif ZWEI:
    g('tor',0,'389742',-33,0,D['tor'],loop=True,ab=.3); g('tor',.75,'426256',-24,.5,.5); g('tor',s('tor',1)+.8,'414671',-23,pan=.3)
    tf = s('sultan')-.10; g('sultan',0,'389742',-36,0,.6); g('sultan',.45,'411841',-20,3.2,1.0,1.4,an=.3,ab=.2,pan=.5); rollt('sultan',.45,tf-.1,-24); g('sultan',tf-.45,'340606',-17,.2,.5,1.3); g('sultan',tf-.03,'402238',-14,0,.5,.7); g('sultan',tf,'332668',-11,0,.5,.8); g('sultan',tf,'435414',-22,0,.8,.6); g('sultan',tf+.80,'418229',-24,.2,.4,2.2)
    g('ampel',0,'319184',-36,2,D['ampel'],an=.1,ab=.2); [g('ampel',.3+.5*q,'406278',-30,0,.1,.8) for q in range(int((D['ampel']-.5)/.5))]; t2 = s('ampel',2); rollt('ampel',max(0,t2-.5),min(D['ampel'],t2+1.0),-20); g('ampel',t2+.05,'402238',-14,0,.7,1.0); g('ampel',t2+.35,'414671',-24,pan=.4)
    g('knopf',.46,'418229',-15,.2,.5,1.5); g('knopf',.10,'426256',-31,.5,.4); ruckel('knopf')
    t1 = s('moebel',1); lauf('moebel',0,D['moebel'],-23); rollt('moebel',t1-.1,D['moebel'],-23); g('moebel',t1+.40,'399453',-18,.4,.35,1.2); g('moebel',t1+.80,'406278',-19,0,.2,.8); g('moebel',t1-.12,'402238',-19,0,.4,1.4)
    t0 = s('stuhl',1)-.25; DROP = t0; g('stuhl',.55,'332668',-15,0,.4,1.0); g('stuhl',.58,'399453',-20,.4,.3,1.0); g('stuhl',t0,'402238',-12,0,.7,.7); g('stuhl',t0,'435414',-20,0,1,.8); rasen('stuhl',t0,D['stuhl']); rollt('stuhl',t0,D['stuhl'],-20); [g('stuhl',q,'411841',-20,3.9,.6,1.7,pan=(-1)**i*.7,an=.1,ab=.3) for i,q in enumerate((t0+.9,t0+1.4,t0+1.9,t0+2.4)) if q < D['stuhl']-.2]
    t1 = s('wasch',1); t2 = s('wasch',2); g('wasch',0,'431390',-23,0,D['wasch'],1.2,an=.1,ab=.1); g('wasch',0,'389658',-24,2.2,min(4,D['wasch']),.6,an=.2,ab=.3); rollt('wasch',0,D['wasch'],-24); [g('wasch',t1+.45+.06*q,'418229',-19,.2,.15,2.2+.2*q) for q in range(4)]; g('wasch',t1+.85,'418229',-17,.2,.5,2.9); g('wasch',t2+.42,'427390',-11); g('wasch',t2+.42,'354095',-15); g('wasch',t2+.42,'332668',-11,0,.5,.9)
    tv = s('baecker',1)-.10; g('baecker',0,'319184',-36,2,D['baecker'],ab=.2); rasen('baecker',max(0,tv-1.2),tv+.7,-3); g('baecker',tv-.35,'411841',-13,3.7,1.0,1.4,an=.2,ab=.4); g('baecker',tv+.10,'411841',-14,3.7,1.0,1.7,an=.2,ab=.4); g('baecker',tv,'402238',-13,0,.6,.8); g('baecker',tv+.05,'397449',-22,.2,.8); g('baecker',tv+.1,'426256',-20,.5,.8)
    ruckel('ham2')
    g('erde',.7,'402238',-14,0,.8,.6); g('erde',.7,'386384',-22,0,D['erde']-.7,.6,loop=True,an=.3,ab=.3); g('erde',0,'162408',-24,0,min(4,D['erde']),.6,an=.4,ab=.4); g('erde',D['erde']-.5,'402238',-13,0,.5,1.0)
    def vorbei(n, a, b, db=0): rasen(n,0,min(D[n],b+.5),-4+db); g(n,a-.35,'411841',-13+db,3.7,.9,1.5,an=.2,ab=.4,pan=.5); g(n,b-.35,'411841',-14+db,3.7,.9,1.8,an=.2,ab=.4,pan=-.4); g(n,a-.02,'402238',-13+db,0,.5,.8); g(n,b,'402238',-15+db,0,.5,1.1)
    tv = s('wueste')-.30; vorbei('wueste',tv,tv+.10); g('wueste',tv+.55,'407029',-23,1,D['wueste']-tv-.55,1.2,ab=.1); rasen('wueste',tv+.6,D['wueste'],-5); vorbei('mauer',.78,1.04); vorbei('dschungel',.76,1.02); vorbei('eis',.75,1.15); g('eis',.85,'398038',-20,0,.2,1.9); g('eis',1.0,'398038',-20,0,.2,2.3); g('dschungel',0,'319184',-28,4,D['dschungel'],1.3)
    tb = s('meer')+.75; g('meer',0,'425074',-20,.5,D['meer'],an=.1,ab=.2); rasen('meer',0,tb,-5); g('meer',tb-.1,'340606',-16,0,.8,.8,ab=.3); g('meer',tb,'417752',-17,.4,min(1.8,D['meer']-tb),1.0,ab=.4); g('meer',tb+.05,'334672',-15,.05,1.2,.8,ab=.4)
    th = s('stopp')+.45; rasen('stopp',0,th-.4,-3); g('stopp',th-.75,'340606',-12,0,.75,1.0,ab=.06); g('stopp',th,'332668',-14,0,.4,1.0); g('stopp',th,'418229',-20,.2,.5,2.0); g('stopp',th+.1,'334672',-22,.05,1.2,.7,ab=.6); g('stopp',th+.3,'319184',-36,2,max(.3,D['stopp']-th-.3))
    t1 = s('pointe',1); g('pointe',.05,'418229',-18,.2,.6,2.4); [g('pointe',.15+.3*q,'406278',-24,0,.12,1.0) for q in range(3)]; g('pointe',.95,'426256',-21,.5,.5); g('pointe',t1+.2,'332668',-14,0,.4,.8); g('pointe',t1+1.55,'332668',-12,0,.4,.9); g('pointe',0,'319184',-36,2,min(8,D['pointe']))
    g('ende',0,'402238',-14,0,.6,.7); g('ende',.02,'332668',-14,0,.5,.7); g('ende',.30,'426256',-24,.5,.4); t1 = s('ende'); rollt('ende',t1+.9,D['ende'],-25); ruckel('ham3'); l_ = s('ham3')+1.10; g('ham3',l_+.1,'389658',-14,2.2,D['ham3']-l_-.1,1.2); g('ham3',l_+.2,'402238',-12,0,.4,.8); g('ham3',D['ham3']-.16,'332668',-9,0,.16,.8,ab=.03)
elif DREI:
    HORN = 0
    g('flur',0,'434344',-30,0,.95,ab=.05); [g('flur',q,'249931',-24,0,.15,1.3) for q in (.35,.70)]; g('flur',.95,'249931',-16,0,.3,.9); g('flur',1.3,'426256',-28,.5,.4); g('flur',s('flur',1)-.1,'426256',-22,.5,.5)
    g('leiter',0,'389742',-34,0,D['leiter'],loop=True,ab=.2); [g('leiter',.2+.5*q,'406278',-28,0,.12,.9,pan=.3) for q in range(int((D['leiter']-.3)/.5))]; t1 = s('leiter',1); [g('leiter',.3+.21*q,'426256',-29,.5,.14,1.6) for q in range(int((t1+.4)/.21))]; g('leiter',t1-.15,'402238',-20,0,.4,1.3)
    g('knopf',.46,'418229',-15,.2,.5,1.5); g('knopf',.10,'426256',-31,.5,.4); ruckel('knopf')
    [(g('turm',q,'332668',-10+i,0,.5,.7+.1*i),g('turm',q,'402238',-17,0,.4,.8)) for i,q in enumerate((.66,1.21,1.71))]; g('turm',1.60,'411841',-20,3.9,.5,1.7); g('turm',2.05,'332668',-15,0,.4,1.1); [g('turm',q,'402465',-25,1.0,1.0,1.1,an=.1,ab=.2) for q in (2.3,3.4) if q < D['turm']-.3]
    DROP = .42; t1 = s('dach',1); g('dach',.42,'427390',-11); g('dach',.42,'354095',-14); g('dach',.42,'332668',-9,0,.5,.7); g('dach',.42,'435414',-21,0,1,.7); g('dach',t1+.70,'245410',-13,0,1.0,1.3); g('dach',.9,'407029',-30,1,D['dach']-.9,ab=.2)
    t1 = s('fern',1); g('fern',0,'407029',-29,1,D['fern'],ab=.1); g('fern',t1+.27,'411841',-15,3.7,.7,1.4,an=.1,ab=.2); g('fern',t1+.43,'402238',-12,0,.6,.7); g('fern',t1+.45,'354095',-19)
    rasen('tragen',0,D['tragen'],-1); [g('tragen',q,'332668',-20,0,.25,.5) for q in np.arange(.3,D['tragen']-.2,.55)]; rollt('tragen',max(0,s('tragen',1)-.6),D['tragen'],-24); g('tragen',s('tragen',1)-.4,'411841',-18,3.7,.8,1.5,an=.2,ab=.3); g('tragen',0,'411841',-17,3.7,.8,.9,an=.1,ab=.3)
    t1 = s('dreh',1); g('dreh',0,'389742',-35,0,D['dreh'],loop=True,ab=.2); g('dreh',.1,'402465',-23,1.0,1.0,.9,an=.1,ab=.2); [(g('dreh',t1+.25+.42*i,'402465',-15,1.0,.40,.6),g('dreh',t1+.25+.42*i,'332668',-14,0,.35,.6),g('dreh',t1+.27+.42*i,'354095',-25)) for i in range(5) if t1+.25+.42*i < D['dreh']-.1]
    ruckel('ham2'); t1 = s('dunkel',1); dt = max(.12,(t1-.80)/8); [g('dunkel',.55+dt*i,'332668',-15,0,.3,1.3-.09*i) for i in range(8)]; g('dunkel',t1-.05,'402238',-12,0,.8,.6); g('dunkel',t1,'434344',-24,0,D['dunkel']-t1,.7,an=.1,ab=.2)
    t1 = s('schiff',1); g('schiff',.05,'420716',-13,HORN,2.2,.9,an=.05,ab=.5); g('schiff',0,'386384',-20,0,t1+.2,.5,loop=True,an=.2,ab=.3); g('schiff',t1+.15,'332668',-10,0,.6,.5); g('schiff',t1+.15,'402465',-20,1.0,1.0,.5,ab=.3); g('schiff',t1+.95,'420716',-22,HORN,.45,1.7)
    t1 = s('schwester',1); t2 = s('schwester',2); g('schwester',0,'434344',-31,0,D['schwester'],.8,loop=True,ab=.1); [g('schwester',.1+.28*q,'406278',-23,0,.12,1.2) for q in range(3)]; g('schwester',t1+.60,'332668',-16,0,.3,1.3); g('schwester',t1+.60,'418229',-22,.2,.3,2.4); g('schwester',t2-.3,'402238',-15,0,.5,1.0); rollt('schwester',t2-.4,t2+.1,-22)
    t1 = s('pointe',1); g('pointe',.35,'426256',-26,.5,.4); g('pointe',t1-.3,'402238',-18,0,.9,.6); g('pointe',t1+.2,'434344',-25,0,D['pointe']-t1-.2,1.0,loop=True,an=.4,ab=.2); [g('pointe',t1+1.4+.11*q,'418229',-21,.2,.15,2.0+.2*q) for q in range(5) if t1+1.4+.11*q < D['pointe']-.1]; g('pointe',min(t1+2.0,D['pointe']-.4),'332668',-12,0,.4,.9)
    g('ende',0,'402238',-14,0,.6,.7); g('ende',.02,'332668',-14,0,.5,.7); g('ende',.30,'426256',-24,.5,.4); t1 = s('ende'); rollt('ende',t1+.9,D['ende'],-25); ruckel('ham3'); l_ = s('ham3')+1.10; g('ham3',l_+.1,'389658',-14,2.2,D['ham3']-l_-.1,1.2); g('ham3',l_+.2,'402238',-12,0,.4,.8); g('ham3',D['ham3']-.16,'332668',-9,0,.16,.8,ab=.03)
V, sr = sf.read(sys.argv[3]); V = np.interp(np.arange(N)*sr/R, np.arange(len(V)), V); V = pegel(V, -16.5); h = np.convolve(np.abs(V), np.ones(int(.12*R))/int(.12*R), 'same'); duck = 1-.42*np.clip(h/h.max()*6, 0, 1); O = S*duck[:,None]+V[:,None]
if sys.argv[4] != '-':   # Musik: kräftiger Teil vorweg, dann Aufbau, Drop genau auf den ersten Schubs, danach Schleife ohne Loch
    x = pegel(lade(sys.argv[4]), -20); dr = A['stuhl']+DROP if ZWEI else A['dach']+DROP if DREI else A['stoss']+.52; f = int(.35*R); teil = lambda a, b: x[int(a*R):int(b*R)].copy()
    def dran(o, n): o = o.copy(); n = n.copy(); o[-f:] *= np.linspace(1,0,f); o[-f:] += n[:f]*np.linspace(0,1,f); return np.concatenate([o, n[f:]])
    auf = 3.7; m = dran(teil(24,24+dr-auf+.35), teil(7.45-auf,55)); 
    while len(m) < N: m = dran(m, teil(7.45,55))
    m = m[:N]; k = int(2*R); c_ = np.concatenate([[0],np.cumsum(np.pad(m**2,(k//2,k-k//2-1),mode='edge'))]); r_ = np.sqrt((c_[k:]-c_[:-k])/k+1e-9); gz = np.clip((10**(-20/20)/r_)**.75, .6, 3); a_, b_ = int((dr-auf)*R), int(dr*R); gz[a_:b_] = np.minimum(gz[a_:b_], 1.2)
    O += (rand_(m*gz, .05, .3)*(1-.38*np.clip(h/h.max()*6, 0, 1)))[:,None]
sf.write(sys.argv[5], np.tanh(O*1.1)*.9, R); print('dauer', round(N/R,2), 'Clips', ' '.join(sorted(QUELLEN)))
