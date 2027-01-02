"""Einblendungen für Folge 1 und 2 (die Folge erkennt das Skript am Plan): Ort und Uhr, Abstand zur Straße, Namensschild, Tempo, Blitzerfoto, Punktestand, Vorschau, Untertitel.
Aufruf: python einblendungen_film.py <plan.json> <Ausgabe> [Teil/Teile] [Bildliste]"""
import sys, json, math, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from einblendungen import *
P = json.load(open(sys.argv[1])); L = {n:(a,b) for n,a,b in P['schnitt']}; H = Path(__file__).parent; FO = Image.open(H/'blitzfoto_247.png').convert('RGBA'); LI = (112,58,196,255); H_ = 1920
satz = lambda n,k=0: [q for q in P['saetze'] if q[0] == n][k][1]
ORT = [('start','start','VORGARTEN','07:57'),('platz','stoss','VORGARTEN','07:57'),('lauf','rampe','INNENSTADT','07:58'),('steckt','flug','ÜBER DER STADT','07:58'),('tritt','tritt','TRAGFLÄCHE','07:59'),('komet','rauf','NORDSEE','07:59'),('einlauf','duell','INNENSTADT','07:59'),('ankunft','ankunft','VORGARTEN','08:00'),('alt','alt','VORGARTEN','08:00')]
WEG_ = {'start':(3,3),'stoss':(3,60),'lauf':(60,900),'ueber':(900,2400),'steckt':(2400,11000),'komet':(11000,480000),'welle':(480000,450000),'rauf':(450000,400000),'einlauf':(400000,900),'duell':(900,90),'ankunft':(90,0)}
ZWEI = 'tor' in L; ZIEL, NAME, STAND, NEXT = 'BIS ZUR STRASSE: ', 'REGELN GELTEN FÜR ANDERE', '1 : 0', 'RÜDIGER HOLT BRÖTCHEN'
if ZWEI:
    ZIEL, NAME, STAND, NEXT = 'BIS ZUM BÄCKER: ', 'HAT NOCH NIE GEWARTET', '2 : 0', 'RÜDIGER WECHSELT DIE GLÜHBIRNE'
    ORT = [('tor','tor','VORGARTEN','17:57'),('ampel','knopf','INNENSTADT','17:57'),('moebel','moebel','MÖBELHAUS','17:58'),('stuhl','stuhl','INNENSTADT','17:58'),('wasch','wasch','WASCHANLAGE','17:58'),('baecker','ham2','BÄCKEREI','17:58'),('erde','erde','EINMAL RUM','17:59'),('wueste','wueste','WÜSTE','17:59'),('mauer','mauer','CHINA','17:59'),('dschungel','dschungel','DSCHUNGEL','17:59'),('eis','eis','SÜDPOL','17:59'),('meer','meer','ATLANTIK','17:59'),('stopp','pointe','BÄCKEREI','18:00')]
    WEG_ = {'tor':(800,800),'moebel':(700,900),'stuhl':(900,300),'wasch':(300,80),'baecker':(80,0),'erde':(40075000,31000000),'wueste':(24000000,21000000),'mauer':(17000000,16000000),'dschungel':(12000000,11000000),'eis':(7000000,6000000),'meer':(3000000,900000),'stopp':(2000,0)}
DREI = 'flur' in L
if DREI:
    STAND, NEXT = '3 : 0', 'RÜDIGER MÄHT DEN RASEN'; WEG_ = {}
    ORT = [('flur','flur','FLUR','19:56'),('leiter','knopf','VORGARTEN','19:57'),('turm','turm','FLUR','19:57'),('dach','fern','DACH','19:58'),('tragen','tragen','INNENSTADT','19:58'),('dreh','dreh','VORGARTEN','19:59'),('ham2','ham2','FLUR','19:59'),('dunkel','dunkel','DEUTSCHLAND','19:59'),('schiff','schiff','VORGARTEN','19:59'),('schwester','schwester','FLUR','20:00'),('pointe','pointe','HAUSWAND','20:00')]
D1 = 'maeher' in L; D2 = 'haustuer' in L; DUELL = D1 or D2
if D1:
    NAME, STAND, WEG_, NEXT = 'BREMST NUR FÜR SELFIES', '1 : 0', {}, 'NUR EINER FLIEGT NACH MALLORCA'
    ORT = [('fenster','knopf','RÜDIGERS FENSTER','16:58'),('test','vier','INNENSTADT','17:10'),('klau','klau','NACHBARS GARTEN','17:12'),('maeher','maeher','RÜDIGERS GARAGE','17:22'),('dose','dose','INNENSTADT','17:25'),('flughafen','flughafen','FLUGHAFEN','17:40'),('turbine','turbine','RÜDIGERS GARAGE','17:50'),('los','vorne','INNENSTADT','18:00'),('kurve','pointe','RÜDIGERS HAUS','18:01'),('ende','ende','BEI BEIDEN ZU HAUSE','20:15')]
if D2:
    NAME, STAND, ZIEL, NEXT = 'GUCKT MIT, ZAHLT NICHT', '2 : 0', 'BIS MALLORCA: ', 'NUR NOCH EIN PARKPLATZ'
    ORT = [('sofa','knopf','RÜDIGERS WOHNZIMMER','20:15'),('haustuer','haustuer','VORGARTEN','20:16'),('buero','buero','REISEBÜRO','20:20'),('los','los','AUTOBAHN','20:30'),('stau','stau','AUTOBAHN','23:30'),('alpen','alpen','ALPEN','07:00'),('tunnel','lawine','ALPEN','08:00'),('hafen','ham2','HAFEN','12:00'),('meer','flug','MITTELMEER','12:05'),('strand','pointe','MALLORCA','12:30'),('ende','ende','MORGEN','09:00')]
    WEG_ = {'los':(1846000,1830000),'stau':(1400000,1400000),'alpen':(980000,980000),'tunnel':(970000,965000),'hafen':(260000,260000),'flug':(180000,20000)}
def meter(t):
    for n,(v0,v1) in WEG_.items():
        a, b = L[n]; a += 2.4 if n == 'start' else 0
        if ZWEI and n in ('baecker','stopp') and t >= a:
            c = satz('baecker',1)-.10 if n == 'baecker' else satz('stopp')+.45
            if c <= t < b: return ('ZU WEIT: '+f'{(t-c)*42:.0f} m',False) if n == 'baecker' else (ZIEL+'1 cm',True)
            b = c if t < c else b
        if a <= t < b:
            u = min(1, max(0, (t-a-.1)/(min(1.3,b-a-.2) if v1 > v0 else (satz('ankunft')+1.0-a if n == 'ankunft' else b-a-.4)))); v = v1 if u >= 1 or v0 == v1 else math.exp(math.log(v0+1)+(math.log(v1+1)-math.log(v0+1))*(1-(1-u)**2))-1; return ZIEL+(f'{v/1e3:,.0f} km'.replace(',','.') if v >= 1000 else f'{v:.0f} m'), v < .5
ENDE = {s.split()[-1] for *_,s in P['saetze']}; HAM = [(a,b+.25) for *_,a,b,s in P['saetze'] if s == 'R']; tb = L['blitz'][0]+.40 if 'blitz' in L else 1e9; tf = satz('sultan',1)-.08 if 'sultan' in L else 1e9
def blitz(im, t, t0, d, st, f=(255,250,240)): return Image.alpha_composite(im, Image.new('RGBA', im.size, f+(int(255*st*(1-(t-t0)/d)),))) if t0 <= t < t0+d else im
def linien(im, t, st):
    """Tempostriche vom Rand zur Mitte."""
    r = random.Random(int(t*12)); d = ImageDraw.Draw(im); 
    for _ in range(34): w = r.uniform(0,2*math.pi); a = r.uniform(640,820); b = 1250; dw = r.uniform(.004,.013); d.polygon([(540+a*math.cos(w)*.86,960+a*1.25*math.sin(w))]+[(540+b*math.cos(w+s*dw),960+b*math.sin(w+s*dw)) for s in (-1,1)], fill=(255,250,238,int(190*st)))
_k = {}
def schild(titel, unter, farbe_):
    if (titel,unter) not in _k:
        f, g = F(150), F(56); b = int(max(f.getlength(titel),g.getlength(unter)))+110; im = Image.new('RGBA',(b+30,300)); d = ImageDraw.Draw(im); d.polygon([(34,16),(b+24,16),(b-6,206),(4,206)], fill=AU); d.polygon([(38,8),(b+14,8),(b-16,196),(8,196)], fill=farbe_, outline=AU, width=8); d.text((b/2+4,102), titel, font=f, fill=CR, anchor='mm', stroke_width=7, stroke_fill=AU); w = g.getlength(unter); d.rounded_rectangle((b/2-w/2-26,190,b/2+w/2+26,272), 16, fill=CR, outline=AU, width=6); d.text((b/2,230), unter, font=g, fill=AU, anchor='mm'); _k[titel,unter] = im
    return _k[titel,unter]
def tafel():
    if 'tafel' not in _k:
        im = Image.new('RGBA',(980,230)); d = ImageDraw.Draw(im); d.rounded_rectangle((6,6,974,224), 34, fill=CR, outline=AU, width=9); d.rounded_rectangle((6,6,330,224), 34, fill=LI, outline=AU, width=9); d.rounded_rectangle((650,6,974,224), 34, fill=(20,125,125), outline=AU, width=9); d.text((168,112),'SULTAN',font=F(80),fill=CR,anchor='mm',stroke_width=4,stroke_fill=AU); d.text((812,112),'RÜDIGER',font=F(72),fill=CR,anchor='mm',stroke_width=4,stroke_fill=AU); d.text((490,112),STAND,font=F(130),fill=OR,anchor='mm',stroke_width=8,stroke_fill=AU); _k['tafel'] = im
    return _k['tafel']
import os
RUECK = []
if D2:   # Rückblenden: echte Bilder aus Duell 1, warm eingefärbt. (ab, Dauer, Einstellung in Duell 1, Startzeit dort)
    P1 = json.load(open(H/'ton/plan_duell_01.json')); L1 = {n:(a,b) for n,a,b in P1['schnitt']}; S1 = lambda n,k=0: [q for q in P1['saetze'] if q[0] == n][k][1]; BILD1 = Path(os.environ.get('RUECKBLICK',H/'bilder_duell_01')); me = max(q[2] for q in P['saetze'] if q[0] == 'meer')
    RUECK = [(satz('alpen',2)-.06,1.0,S1('maeher',1)-1.25),(me+.06,1.05,S1('turbine',1)-.95),(satz('flug',1)-.06,1.0,L1['dose'][0]+.55)]
def rueckblick(t):
    for a,d,q in RUECK:
        if a <= t < a+d:
            i = int((q+t-a)*24); i -= i%2; f = BILD1/f'{i:05d}.png'
            if not f.exists(): return None
            b = Image.open(f).convert('L').resize((W,H_),Image.LANCZOS); from PIL import ImageOps, ImageFilter
            b = ImageOps.colorize(b,(38,20,12),(255,238,205),(176,120,74)).convert('RGBA'); v = Image.new('L',(W,H_),150); ImageDraw.Draw(v).rounded_rectangle((70,90,W-70,H_-90),160,fill=0); b.paste((24,12,8),(0,0,W,H_),v.resize((W//8,H_//8)).filter(ImageFilter.GaussianBlur(12)).resize((W,H_))); k = 1+.10*(t-a); b = b.resize((int(W*k),int(H_*k))).crop((int(W*(k-1)/2),int(H_*(k-1)/2),int(W*(k-1)/2)+W,int(H_*(k-1)/2)+H_)); w = max(0,1-(t-a)/.10,1-(a+d-t)/.10); return Image.blend(b,Image.new('RGBA',b.size,(255,244,225,255)),min(1,w)*.85)
    return None
def bild(t):
    rb = rueckblick(t); im = rb or Image.new('RGBA', (W,H_)); da = lambda n: L[n][0] <= t < L[n][1]
    for n,x,y in (('lauf',.9,1),('ueber',.0,.75),('held',0,.85),('stuhl',2.6,.9),('meer',3.1 if D2 else 0,.7),('tragen',0,.7),('gang2',1.6,.5),('gang3',1.9,.5),('vorne',.95,.8),('los',2.4,.8),('laster',0,.3)):
        if n in L and da(n) and t-L[n][0] >= x: linien(im,t,y*min(1,(t-L[n][0]-x)/.5))
    if t > HAM[-1][1]+.25: linien(im,t,1)
    for v,n,ort,uhr in ORT:
        a, b = L[v][0], L[n][1]
        if rb: lege(im, stempel('NEULICH','17:22' if t < L['tunnel'][0] else '17:50' if t < L['flug'][0] else '17:25',0), 420, 250, 1, 2.5, 1); break
        if a <= t < b: q = t-a; s = stempel(ort,uhr,0); br = min(1,960/s.width); k = 1+.9*max(0,1-q/.13); lege(im, s, 40+s.width*br/2+4*math.sin(q*60)*math.exp(-q*14), 250, k*br, 2.5, min(1,q/.05+.2)); break
    q = None if rb else meter(t)
    if q: f = F(46); w = int(f.getlength(q[0])); d = ImageDraw.Draw(im); d.rounded_rectangle((52,328,52+w+44,408), 20, fill=(20,125,95) if q[1] else OR, outline=AU, width=6); d.text((74+w/2,367), q[0], font=f, fill=CR, anchor='mm', stroke_width=3, stroke_fill=AU)
    if tf <= t < (satz('sultan',2)-.06 if D1 else L['sultan'][1]-.02) if tf < 1e8 else False: q = t-tf; k = min(1,q/.13); lege(im, schild('SULTAN',NAME,LI), 540-900*(1-k)**2, 1205, 1+.12*max(0,1-abs(q-.17)/.08), 4)
    im = blitz(im,t,tf,.16,.85)
    for n,v0,v1,fa in (('lauf',12,247,OR),('ueber',247,260,LI)):
        if n in L and da(n):
            q = min(1,(t-L[n][0])/((L[n][1]-L[n][0])*(.85 if n == 'lauf' else .35))); v = int(v0+(v1-v0)*q); s_ = 1+.05*math.sin(t*50)*q; f = F(120*s_); d = ImageDraw.Draw(im); txt(d,(540+3*math.sin(t*70)*q,1660),f'{v} km/h',f,fa if v > 60 else CR,14)
    if D1:
        tk = satz('los',1)+1.99; ku = [(L['test'][0],L['vier'][1],0,9,CR),(tk,L['los'][1],0,90,OR),(satz('gang2')+1.36,L['gang2'][1],90,130,OR),(satz('gang3',1)+.72,L['gang3'][1],130,180,LI),(L['gang4'][0]+.1,satz('gang4',1)+.50,180,230,OR),(L['vorne'][0]+.95,satz('kurve',1)+.62,280,400,OR)]
        for a,b,v0,v1,fa in ku:
            if a <= t < b: q = (t-a)/(b-a); v = int(v0+(v1-v0)*q); gr = v1 > 9; f = F((96 if not gr else 120*(1+.05*math.sin(t*50)*q))); txt(ImageDraw.Draw(im),(540+(3*math.sin(t*70)*q if gr else 0),1660),f'{v} km/h',f,fa,14)
        im = blitz(im,t,satz('gang4',1)-.38,.24,1)
    if tb <= t < L.get('blitz',(0,0))[1]:
        im = blitz(im,t,tb,.22,1)
        if t >= tb+.16: q = min(1,(t-tb-.16)/.12); lege(im, FO, 555, 830, .7+.3*q, 7-4*q)
    a = (satz('pointe',1 if D1 else 2)+.20) if DUELL else satz('pointe',1)+1.9 if DREI else satz('pointe',1)+1.5 if ZWEI else satz('alt',1)+1.25
    if a <= t < L['pointe' if ZWEI or DREI or DUELL else 'alt'][1]: q = t-a; lege(im, tafel(), 540, 1705, 1+.8*max(0,1-q/.14), -2, min(1,q/.05+.2))
    if 'ende' in L and t >= L['ende'][0]:
        k = min(1,(t-L['ende'][0])/.25); k = 1-(1-k)**3; d = ImageDraw.Draw(im); o = int(190*k); d.rectangle((0,0,W,o),fill=AU); d.rectangle((0,1920-int(330*k),W,1920),fill=AU); d.rectangle((0,o,W,o+10),fill=OR); d.rectangle((0,1920-int(330*k)-10,W,1920-int(330*k)),fill=OR); lege(im, schild('NÄCHSTE FOLGE',NEXT,OR), 540, 1720+400*(1-k), .92, 0)
    for a,b,w in P['worte']:
        if a <= t < b:
            ham = any(x-.05 <= t < y for x,y in HAM); v = ham or w in ENDE; q = min(1,(t-a)/.09); s = .72+.40*q-.12*max(0,min(1,(t-a-.09)/.08)); g = 210 if ham and w == 'gleich.' else 178 if ham else 164 if v else 142; g = min(g, 142*900/max(1,F(142).getlength(w))); x = 540+(8*math.sin(t*90) if ham and w == 'gleich.' and t-a < .5 else 0); txt(ImageDraw.Draw(im), (x,1465), w, F(g*s), OR if v else CR, 17); break
    im = blitz(im,t,L['komet'][1]-.62 if 'komet' in L else 1e9,.16,.6,(255,246,228)); r = P['dauer']-t
    return Image.alpha_composite(im, Image.new('RGBA',(W,H_),(0,0,0,int(255*min(1,max(0,(.17-r)/.10)))))) if r < .17 else im
if __name__ == '__main__':
    aus = Path(sys.argv[2]); aus.mkdir(parents=True, exist_ok=True); k,n = map(int,(sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/')); B = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else [i for i in range(int(P['dauer']*FPS+1e-6)) if i%n == k]
    for i in B: bild(i/FPS).save(aus/f'{i:05d}.png', compress_level=1)
