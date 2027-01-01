"""Folge 2 in Bewegung: Rüdiger holt Brötchen, Sultan auch. Aufruf wie folge_01_film.py. Schnittplan: ton/plan_folge_02.json"""
import os; os.environ['RUEDI_PLAN'] = 'plan_folge_02.json'
import folge_01_film as F1
from folge_01_film import *
import folge_02 as f2
from szenen import buerste, sitzen, gisela
ORA, LIL = (1,.30,.04), (.45,.10,1.0)
def zettel_(titel, unter, e=None):
    Z = gelenk('Zettel',e); quader((0,0,0),(1.0,.02,.74),farbe('weiss'),Z,.01); schrift(titel,(0,-.016,.13),min(.21,1.45/len(titel)),mat('dunkel',DUNKEL,.15),Z); schrift(unter,(0,-.016,-.15),.125,farbe('rot'),Z); return Z
class Paar:
    """Rüdiger auf dem Bürostuhl und Sultan auf dem Roller, beide fahren nach -y. Spuren bleiben am Boden stehen."""
    def __init__(s, staubfarbe=(.80,.72,.62), n=44, seil=False, stuhl=True, spur=True, knoepfe=2):
        s.W = gelenk('Paar'); s.C = gelenk('Stuhlfahrt',s.W); f2.buerostuhl(s.C) if stuhl else None; s.R = ruediger(knoepfe,.8); s.R.w.parent = s.C; s.R.w.location = (0,-.02,.16)
        if stuhl: sitzen(s.R,-1.35)
        s.S,s.g,s.RA,s.BL = sultan_faehrt(); s.g.parent = s.W; m = dunst('spur%s'%(staubfarbe,),staubfarbe,.55); s.D = [(kugel((0,0,0),1,m,s.W),random.Random(i).random(),random.Random(i+99).uniform(-1,1),random.Random(i+7).uniform(.12,.40),i%2) for i in range(n)]
        s.F = [(kugel((0,0,0),1,leucht('funke',(1,.55,.12),14),s.W),random.Random(i+3).random(),random.Random(i+31).uniform(-1,1)) for i in range(26)] if spur else []; s.G = [[kugel((0,0,0),1,glut(nm,f,7),s.W) for _ in range(9)] for nm,f in (('spurglut',ORA),('spurlila',LIL))] if spur else []; s.L = schlauch([(0,0,0)]*3,.022,farbe('orange'),s.W) if seil else None
    def __call__(s, t, yR, yS, xR=.8, xS=-.8, v=45, z=lambda y: 0, gross=1, breit=1):
        Y,U = yR(t),yS(t); x = xR+.10*sin(t*3.1); s.C.location = (x,Y,z(Y)+.02+.02*abs(sin(t*40))); s.C.rotation_euler = (.05*sin(t*9),.05*sin(t*7),.07*sin(t*3.1+1)); s.R.strähne.rotation_euler = (.9+.2*sin(t*47),0,0)
        [a.setze(((a.s*.40,0,1.24),(a.s*.62,-.10,.98),(a.s*.44,-.40,.80+.02*sin(t*40)))) for a in s.R.arme]; s.R.K.rotation_euler = (.03*sin(t*31),0,.10*sin(t*3)); fahrend(s.S,s.g,s.RA,xS,U,t,9); s.g.location.z = z(U)+.01*abs(sin(t*23)); s.S.K.rotation_euler = (-.12,0,.0); xs = (x,xS); ys = (yR,yS)
        for o,p,b,c,w in s.D:
            k = math.floor(t/.8-p); t0 = (k+p)*.8; r = (t-t0)/.8; Y0 = ys[w](t0)+.6; o.location = (xs[w]+b*.5*(1+r)*breit,Y0,z(Y0)+.12+.8*r*c*3); o.scale = (max(.001,c*(.5+2.2*r)*(1-r)**.5*1.8*gross),)*3
        for o,p,b in s.F: r = (t/.28+p)%1; Y0 = Y+.3+v*.07*r; o.location = (x+b*(.2+1.0*r),Y0,z(Y0)+.06+2.4*r*(1-r)*abs(b)); o.scale = (max(.001,.036*(1-r)),)*3
        for i,L in enumerate(s.G):
            for j,o in enumerate(L): u = ys[i](max(0,t-.012-.015*j)); k = 1-j/9; o.location = (xs[i],u+.75,z(u+.75)+.12+.03*sin(t*60+j)); o.scale = (.11*k,.34*k+.01,.08*k+.02*k*sin(t*70+j*2))
        if s.L:
            a,b = Vector((x,Y+.42,z(Y)+.95)),Vector((xS+.05,U-.50,z(U)+1.25)); m = (a+b)/2-Vector((0,0,.12+.05*sin(t*20)))
            for q,p in zip(s.L.data.splines[0].bezier_points,(a,m,b)): q.co = p; q.handle_left_type = q.handle_right_type = 'AUTO'
def lauf_y(tv, v, d=0): return lambda t: -v*(t-tv)+d
# ---------------------------------------------------------------- 1 Vorgarten und Stadt
def tor():
    gasse(); R = ruediger(0,.1); R.ort(-1.75,-.35,.03,.10); Z = zettel_('BRÖTCHEN','NOCH 3 MINUTEN'); k = Kam(30); D = DA['tor']; s1 = satz('tor',1); V_ = taube((-.62,-1.02,1.22),-.4); H = [kugel((0,0,0),(.085,.075,.065),mat('broetchen',(.62,.28,.07),.5)) for _ in range(0)]
    def u(t):
        z = raus(t,0,.8); q = e(t,.9,D); k(mix(mix((-3.4,-12.5,3.0),(-2.2,-6.6,1.55),z),(-1.65,-4.9,1.55),q), mix((-1.3,1,1.9),(-1.55,-.3,1.50),max(z*.7,q)), 30, .05*(1-z), .004, t); h = raus(t,.75,1.10); Z.location = mix((-3.6,-1.6,.5),(-1.35,-1.50,1.02),h); Z.rotation_euler = (-.10+.04*sin(t*3),.12-.5*(1-h),.12)
        R.arme[1].setze(armmix(STEH_R,((.40,0,1.24),(.60,-.44,1.00),(.38,-1.00,.90)),h)); R.arme[0].setze(armmix(STEH_L,((-.40,0,1.24),(-.62,-.24,1.0),(-.22,-.58,1.22)),e(t,s1+.2,s1+.5))); R.K.rotation_euler = (.30*e(t,1.0,1.2)*(1-e(t,s1+.1,s1+.3))+.34*e(t,s1+.5,s1+.7)*(1-e(t,D-.5,D-.3)),0,.10+.22*e(t,1.0,1.2)-.35*e(t,s1+.4,s1+.6)); f = max(0,t-s1-.8); V_.location = (-.62+1.2*f*f,-.98-1.2*f,1.10+2.6*f+1.4*f*f); V_.rotation_euler = (-.5*min(1,f*4),.35*sin(t*42)*(f > 0),-.5+.7*(int(t*2.2)%2)*(f == 0))
    return u
def ampelmast(x, y, dreh=0):
    g = gelenk('Ampel',None,(x,y,.12)); g.rotation_euler[2] = dreh; zylinder((0,0,1.7),.07,3.4,mat('mast',(.05,.055,.07),.4),g); quader((0,-.06,2.95),(.50,.36,1.16),mat('mast',(.05,.055,.07),.4),g,.07); kugel((0,-.26,3.22),(.18,.07,.18),leucht('ampelrot',(1,.03,.01),9),g); kugel((0,-.24,2.72),(.17,.05,.17),mat('ampelaus',(.02,.10,.04),.3),g); quader((0,-.36,3.47),(.46,.28,.03),mat('mast',(.05,.055,.07),.4),g,.01); return g
def ampel():
    """Rot, völlig leere Straße: Rüdiger steht stramm, Sultan rollt einfach durch."""
    strasse(); PA = passanten(leute(),[(i,x,y,d,0) for i,x,y,d in ((0,-6.2,-5,.6),(1,6.4,-1.5,-.5),(3,5.9,6,-.3))]); ampelmast(3.4,-10.6); R = ruediger(0,.1); S,g,RA,BL = sultan_faehrt(); D = DA['ampel']; s1,s2 = satz('ampel',1),satz('ampel',2); k = Kam(30); V_ = taube((.55,-11.4,.0),.3)
    [N_.q((-3.6+j*.9,-13.4,.006),(.50,2.6,.012),'strich') for N_ in [Netze()] for j in range(9)]
    def u(t):
        R.ort(1.35,-10.9,0,.05); R.steh(); PA(t,99); R.K.rotation_euler = (-.05,0,.80*(e(t,.3,.5)-e(t,.9,1.05))-.80*(e(t,1.15,1.35)-e(t,1.8,2.0))+.85*(e(t,s2-.35,s2-.15)-0*e(t,s2+.5,s2+.7))-1.6*e(t,s2+.10,s2+.40)); R.w.rotation_euler[1] = 0; R.beine[1].rotation_euler[0] = -.25*max(0,sin(t*9))*(s1 < t < s2-.3)
        q = (t-(s2-.10))/.62; y = -10.6-9*q; g.location = (-.55,y,0); g.rotation_euler = (0,.04*sin(t*3),0); [setattr(r,'rotation_euler',(-24*t,0,0)) for r in RA]; S.K.rotation_euler = (-.15,0,.0+.5*e(q,-.5,-.1)*(1-e(q,.3,.6))); lenker(S,e(q,-.45,-.10)*(1-e(q,.75,1))); V_.rotation_euler = (0,0,.3+.8*(int(t*1.7)%2)); w = max(0,q-.05); V_.location = (.55+1.5*w,-11.4-w,2.6*w*w+w) if w else (.55,-11.4,0)
        z = e(t,s2-.6,s2-.1); k(mix((.2,-18.6,1.35),(.9,-17.6,1.15),e(t,0,D)), mix((1.45,-10.5,1.85),(.75,-10.5,1.65),z), 30-2*z, .015, .003+stoss(t,s2+.32,.05), t)
    return u
def moebelhaus_():
    """Langer Gang mit Pfeilen auf dem Boden, Regale und Sofas bis zum Horizont."""
    welt((.86,.88,.92),1.1); quader((0,30,-.05),(60,120,.1),foto('m_beton','granite_tile',5.0,(1.05,1.0,.93),.12,2.3,.12,0,False,.45),None,0); quader((0,88,3.5),(60,.3,8),farbe('creme'),None,0); quader((0,30,7.2),(60,120,.1),mat('hallendecke',(.55,.57,.60),.8),None,0); N = Netze(); rnd = random.Random(4)
    [flaeche((0,y,6.6),(0,y,0),1250,5.5,(1,.95,.88)) for y in (-4,6,16,28,42,58)]; flaeche((-3,-9,4.5),(0,1,1.4),900,4,(1,.94,.86))
    for y in range(-6,80,6): [N.q((x,y,6.95),(.22,3.6,.08),'lampe') for x in (-3,3)]
    for s in (-1,1):
        for j in range(26):
            y = -4+j*3.0; N.q((s*7.4,y,3.0),(2.0,.10,6.0),'orange'); [N.q((s*7.4,y+1.5,z),(1.9,2.9,.09),'holz') for z in (.5,2.3,4.1)]
            for z in (.55,2.35,4.15):
                for q in range(2): h = rnd.uniform(.6,1.4); N.q((s*7.3,y+.8+1.3*q,z+h/2),(1.5,rnd.uniform(.8,1.15),h),rnd.choice(('tuerkis','creme','orange','lila','gelb','holz')))
    N.fertig(); SO = [f2.sofa(None,0,0,c) for c in ((.05,.20,.34),(.62,.16,.06),(.10,.30,.22),(.55,.36,.10))]
    for j in range(22):
        for s in (-1,1): c,_ = kopie(SO[(j*3+(s > 0))%4]); c.location = (s*4.2,-2+j*2.9,0); c.rotation_euler[2] = -s*pi/2
    [setattr(o,'location',(0,0,-40)) for o in SO]
    for j,tx in enumerate(('SOFAS','NOCH MEHR SOFAS','AUSGANG?','FAST AUSGANG','WIEDER SOFAS','AUSGANG*','*NICHT HIER')): quader((0,4+j*7,5.2),(4.4,.10,.95),mat('kittel',AUBERGINE,.8),None,.04); schrift(tx,(0,3.93+j*7,5.2),.46,farbe('weiss')); [zylinder((x,4+j*7,6.3),.02,1.4,farbe('metall')) for x in (-1.9,1.9)]
def pfeil(y, x=0):
    g = gelenk('Pfeil',None,(x,y,.012)); zylinder((0,0,0),.95,.012,farbe('gelb'),g); d = mat('pfeilrot',(.70,.05,.02),.5); quader((0,.22,.009),(.26,.80,.008),d,g,0); netz([(-.50,-.12,.014),(.50,-.12,.014),(0,-.74,.014)],[(0,2,1)],d,g); return g
def moebel():
    """Sultan dreht im Vorbeifahren den Pfeil um, Rüdiger folgt ihm brav in die falsche Richtung."""
    moebelhaus_(); PF = [pfeil(3.2+q*3.4,.35) for q in range(12)]; R = ruediger(1,.4); R.knie_an(); S,g,RA,BL = sultan_faehrt(); D = DA['moebel']; s1 = satz('moebel',1); k = Kam(26); td = s1+.45; be = beinrad(R)
    def u(t):
        if t < s1-.12:   # Rüdiger rennt den Pfeilen nach
            Y = 26-9.5*t; [setattr(p,'rotation_euler',(0,0,0)) for p in PF]; R.ort(.35,Y,0,0); R.renn(t,3.4,.32); be(t,0); R.K.rotation_euler = (.25,0,.35*sin(t*6)); g.location = (0,0,-60); k((-.9+.5*sin(t),Y-5.6,1.05), (.25,Y,1.35), 25, .04*sin(t*3), .010, t); return
        q = (t-td)/.62; y = 3.0-6.5*q if q < 0 else 3.0-1.2*q; y = 3.35-4.2*min(0,q)-3.2*max(0,q)
        g.location = (-.95,y,0); g.rotation_euler = (0,-.10*math.exp(-(q*2)**2),0); [setattr(r,'rotation_euler',(-10*t,0,0)) for r in RA]; S.beine[1].rotation_euler = (-.35,.75*math.exp(-(q*2.2)**2),0); S.K.rotation_euler = (-.10,0,.35*(1-e(t,td+.3,td+.6))); PF[0].rotation_euler = (0,0,pi*raus(t,td-.05,td+.40)); [setattr(p,'rotation_euler',(0,0,0)) for p in PF[1:]]
        tr = td+.62; rr = max(0,t-tr); Yr = 13.5-9.4*max(0,t-td+.05)+0; st = 3.9; 
        if Yr > st: R.ort(.35,Yr,0,0); R.renn(t,3.4,.32); R.K.rotation_euler = (.30,0,0)
        else: w = (st-Yr)/9.4; dr = e(w,.05,.28); R.ort(.35,st+9.4*max(0,w-.28),0,pi*dr); R.renn(t,3.4,.32) if w > .28 else R.steh(); R.K.rotation_euler = (.45*(1-e(w,.2,.4)),0,0)
        be(t,0); z = e(t,td+.35,td+.8); k(mix((1.9,-2.6,1.25),(1.5,-3.2,1.55),z), mix((-.35,3.6,.85),(.1,5.5,1.25),z), 24, .03, .004+stoss(t,td,.03), t)
    return u
def neigung(k, w):
    """Kippt das Bild: Die Straße sieht wie ein steiler Berg aus."""
    return w
def stuhl():
    """Rüdiger lässt sich auf den Bürostuhl fallen und schießt bergab durch die Stadt."""
    P = _jagd_(); D = DA['stuhl']; s1 = satz('stuhl',1); t0 = s1-.25; v = lambda t: 0 if t < t0 else min(58,20*(t-t0)**1.2+6); I = [0]
    for i in range(400): I.append(I[-1]+v(i/48)/48)
    weg_ = lambda t: I[min(399,int(max(0,t)*48))]+(max(0,t)*48%1)*(I[min(399,int(max(0,t)*48)+1)]-I[min(399,int(max(0,t)*48))]); y = lambda t: 34-weg_(t); p = Paar(knoepfe=1); k = Kam(28)
    def u(t):
        Y = y(t); an = e(t,t0+.2,t0+1.0); ys = lambda q: y(q)+30-31.5*e(q,t0+.7,D-.1); p(t,y,ys,.75,-.95,v(t)); P(t,Y); h = e(t,.30,.62)
        if t < t0: p.R.w.location = (0,-.75*(1-h)-.02,.16-.16*(1-h)+.35*sin(pi*h)); [setattr(b,'rotation_euler',(-1.35*h,0,0)) for b in p.R.beine]; p.C.location.z = .02-.05*sin(pi*e(t,.6,.8)); p.R.strähne.rotation_euler = (.2*math.exp(-max(0,t-.7)*4)*sin(t*25),0,0); [o.__setattr__('scale',(.001,)*3) for o,*_ in p.D+p.F]; [o.__setattr__('scale',(.001,)*3) for L in p.G for o in L]
        else: p.R.w.location = (0,-.02,.16); sitzen(p.R,-1.35); ho = e(t,t0+.6,t0+.85); [a.setze(armmix(((a.s*.40,0,1.24),(a.s*.62,-.10,.98),(a.s*.44,-.40,.80)),((a.s*.40,0,1.24),(a.s*.70,.05,1.55),(a.s*.74+.05*sin(t*30),.10,2.0)),ho)) for a in p.R.arme]
        q = e(t,t0,t0+.7); k(mix((-1.2,Y-5.4,1.35),(1.85,Y-4.5,.72),q), mix((.6,Y,1.25),(.25,Y+.4,1.25),q), 30-3*q, .28*e(t,t0-.35,t0+.15)+.03*sin(t*2.2)*q, .004+.020*an, t)
    return u
def _jagd_(n=26):
    strasse(46,-165); A = autos(); parker(A,[(j,3.35,30-j*7.0,0) for j in range(n)]+[(j+2,-3.35,33-j*6.4,pi) for j in range(n+2)]); weg(A); return passanten(leute(),GEHER)
def wasch():
    """Nebeneinander durch die Waschanlage: Rüdiger wirft Münzen ein, Sultan fährt die Schranke um."""
    welt((.55,.66,.78),.9); [flaeche((0,y,4.5),(0,y,0),420,3.2,(.88,.96,1)) for y in (-3,3,10,19)]; flaeche((0,-7,3.2),(0,1,1.2),650,3.2,(1,.93,.84)); quader((0,30,-.05),(14,140,.1),foto('m_nass','concrete_pavers',3.0,(.62,.74,.80),.4,1.2,.2,0,False,.25),None,0); G = gelenk('Tunnel'); N = Netze()
    for s in (-1,1): N.q((s*3.5,40,2.4),(.2,150,4.8),'tuerkis'); N.q((s*3.38,40,1.0),(.06,150,.30),'orange'); N.q((s*3.38,40,1.45),(.06,150,.10),'creme')
    N.q((0,40,4.85),(7,150,.1),'creme')
    for j in range(30): y = -10+j*3.4; [N.q((s*3.2,y,2.4),(.26,.26,4.8),'metall') for s in (-1,1)]; N.q((0,y,4.6),(6.6,.26,.26),'orange'); N.q((0,y+1.7,4.74),(3.2,.22,.06),'lampe')
    N.fertig(G,0); random.seed(6); Bu = []
    for j in range(14):
        for s in (-1,1): b = gelenk('Buerste',G,(s*2.45,2+j*4.6,0)); zylinder((0,0,2.0),.10,4.0,farbe('metall'),b); buerste(b,300,mat('borste%d'%(j%2),((.90,.16,.03),(.03,.36,.42))[j%2],.7),.85,3.7); Bu.append((b,s))
    p = Paar((.90,.95,1.0),40,False,True,False,1); m = mat('schaum',(.92,.96,.98),.35); sc = dunst('schaumrand',(.95,.98,1),.8); D = DA['wasch']; s1,s2 = satz('wasch',1),satz('wasch',2); V = 11; rn = random.Random(2); SC = [(kugel((0,0,0),1,m,p.R.w),(rn.uniform(-.42,.42),rn.uniform(-.40,.15),rn.uniform(.7,1.55)),rn.uniform(.06,.16)) for _ in range(26)]+[(kugel((0,0,0),1,m,p.R.K),(rn.uniform(-.34,.34),rn.uniform(-.25,.25),.40+rn.uniform(0,.22)),rn.uniform(.10,.20)) for _ in range(14)]; BL = [(kugel((0,0,0),1,mat('blase',(.9,.95,1),.05)),rn.uniform(-2.6,2.6),rn.random(),rn.uniform(.03,.10)) for _ in range(60)]
    KA = gelenk('Kasse',G); quader((0,0,.8),(.55,.5,1.6),farbe('orange'),KA,.05); quader((-.02,-.27,1.25),(.42,.03,.34),mat('dunkel',DUNKEL,.15),KA,.01); schrift('9,90',(-.02,-.295,1.22),.17,leucht('ziffer',(.3,1,.4),5),KA); q2 = gelenk('KS',KA,(0,0,2.0)); quader((0,0,0),(.95,.08,.42),farbe('weiss'),q2,.03); schrift('ZAHLEN',(0,-.05,0),.23,farbe('rot'),q2); quader((0,0,1.75),(.06,.06,.3),farbe('metall'),KA,.01)
    SB = gelenk('Schranke',G); quader((-1.0,0,.55),(.28,.28,1.1),farbe('gelb'),SB,.03); H = [gelenk('Halb%d'%i,SB,(-.85+i*1.05,0,1.05)) for i in (0,1)]; [quader((.10+j*.26,0,0),(.26,.07,.15),farbe(('rot','weiss')[j%2]),h,.005) for h in H for j in range(4)]; MU = [kugel((0,0,0),(.07,.02,.07),gold()) for _ in range(4)]; yk = 4.2+V*(s1+.62); ysb = V*(s2+.42)-.9; KA.location = (2.0,yk-V*0-4.2,0); KA.location = (1.95,V*(s1+.62)-.3,0); SB.location = (-.85,ysb,0); k = Kam(25)
    def u(t):
        G.location.y = -V*t; p(t,lambda q: 0,lambda q: .35,.85,-.85,0,gross=.7); [setattr(b,'rotation_euler',(0,0,s*t*11)) for b,s in Bu]; q = e(t,.3,1.4)
        for i,(o,l,r) in enumerate(SC): o.location = l; o.scale = (max(.001,r*q*(1+.15*sin(t*9+i))),)*3
        for o,x,ph,r in BL: w = (t*.9+ph)%1; o.location = (x+.2*sin(t*3+ph*6),-4+7*w,.3+3.2*((ph*7+t*.3)%1)); o.scale = (r,)*3
        z1 = e(t,s1-.1,s1+.2)*(1-e(t,s1+.85,s1+1.1)); p.R.arme[1].setze(armmix(((.40,0,1.24),(.62,-.10,.98),(.44,-.40,.80)),((.40,0,1.24),(.68,-.25,1.10),(.86,-.55,1.22)),z1)); p.R.K.rotation_euler = (.06*sin(t*9),0,.55*z1-.75*e(t,s2+.45,s2+.65))
        for i,o in enumerate(MU): r = (t-s1-.42-.05*i)/.28; o.location = (.85+.86+.40*r,-.50+.05*r,1.40+.35*r-.55*r*r) if 0 < r < 1 else (0,0,-9); o.rotation_euler = (9*r,0,5*r)
        b = max(0,t-s2-.42); hit = b > 0; H[1].location = (.20+1.2*b,-V*1.0*b*1.15*0-3.5*b,1.05+4.2*b-6*b*b); H[1].rotation_euler = (9*b,12*b,4*b); H[0].rotation_euler = (0,-.0,-1.35*raus(b,0,.12)+.25*sin(b*22)*math.exp(-b*5)*hit)
        p.S.K.rotation_euler = (-.16,0,-.10); lenker(p.S,0); verschraenkt(p.S,e(t,s2-.1,s2+.15),(((-.36,0,1.46),(-.52,-.22,1.24),(-.30,-.40,1.26)),((.36,0,1.46),(.52,-.22,1.24),(.30,-.40,1.26))))
        g_ = e(t,s2-.2,s2+.1); k(mix((.55*sin(t*1.4),-5.6,1.45),(.35,-5.2,1.45),e(t,s1,s2)), mix((.55*z1,.5,1.40),(-.35,.5,1.40),g_), 25+2*g_, .05*sin(t*2.6), .010+stoss(t,s2+.42,.12), t)
    return u
def strassenbaecker():
    """Innenstadt mit der Bäckerei auf der rechten Seite, Ladenfront zeigt zur Straße (nach -x)."""
    strasse(); A = autos(); parker(A,[(j,3.35,30-j*7.0,0) for j in range(12) if j not in (3,4,5)]+[(j*5+2,-3.35,36-j*7.4,pi) for j in range(3) if j != 1]); weg(A); L = f2.laden(); L.rotation_euler[2] = -pi/2; L.location = (HAUS+1.35,2.2,.10); L.scale = (1.12,)*3; bpy.context.view_layer.update(); [o.location.__setattr__('z',-60) for o in list(bpy.context.scene.objects) if not o.parent and ((abs(o.location.x-RAND-1.45) < .05 and -6 < o.location.y < 8) or (abs(o.location.x-RAND-.28) < .05 and -3 < o.location.y < 0))]; return L
def baeckermann():
    B_ = statist((.88,.86,.82),(.30,.16,.08),dick=1.25,hose=(.80,.78,.74)); m = gelenk('Bmuetze',B_.K,(0,0,.38)); w = mat('muetze_b',(.90,.89,.86),.8); zylinder((0,0,.08),.34,.26,w,m,bevel=.03); [kugel((.20*cos(a),.20*sin(a),.28),(.24,.24,.18),w,m) for a in [i*1.05 for i in range(6)]]; return B_,m
def baecker():
    """Kamera steht fest vor der Bäckerei, beide schießen vorbei."""
    L = strassenbaecker(); B_,M = baeckermann(); D = DA['baecker']; s1 = satz('baecker',1); tv = s1-.10; yR = lauf_y(tv,42,.5); yS = lauf_y(tv+.42,42,.5); p = Paar(n=60); k = Kam(24); SC = gelenk('Schild'); quader((0,0,0),(.05,1.05,.62),farbe('weiss'),SC,.02); schrift('GLEICH ZU',(-.035,0,0),.19,farbe('rot'),SC,(pi/2,0,-pi/2)); r2 = random.Random(78); PA = [(quader((0,0,0),(.24,.32,.008),mat('papier',(.90,.88,.82),.9),None,0),r2.uniform(-1,1),r2.uniform(.5,1.5),r2.uniform(-1,1)) for i in range(16)]
    def u(t):
        p(t,yR,yS,.55,-.45,42,gross=.7); d = max(0,t-tv); w = math.exp(-d*2.4)*sin(d*24)*(d > 0); B_.ort(5.75,3.75,.12,-pi/2-.25); B_.arme[1].setze(armmix(((.42,0,1.16),(.62,-.10,.95),(.52,-.22,.75)),((.42,0,1.16),(.66,-.25,1.35),(.40,-.45,1.62)),e(t,.2,.5)*(1-e(t,tv,tv+.2)))); B_.K.rotation_euler = (0,0,-.65*(1-e(t,tv-.05,tv+.10))*e(t,.3,.6)*-1+.95*e(t,tv,tv+.12)*-1); B_.w.rotation_euler[1] = .10*w
        f = max(0,t-tv-.04); M.location = (.9*f+.3*sin(f*7)*f,.3*f,.38+3.4*f-2.7*f*f if f < 1.3 else .5); M.location.x = -2.2*f; M.rotation_euler = (4*f,5*f,0); SC.location = (HAUS-1.05,1.15,2.05); SC.rotation_euler = (.6*w,.10*w,0); L.rotation_euler = (.0,.014*w,-pi/2)
        for i,(o,a,b,c) in enumerate(PA): o.location = (3.6-1.8*a-1.2*d,2.5+4*c-9*d*b*math.exp(-d*1.2),.02+(3.0*d-1.9*d*d)*b if d and (3.0*d-1.9*d*d) > 0 else .14); o.rotation_euler = (7*d*b,5*d,9*d*a)
        q = e(t,0,tv-.3); s_ = math.exp(-((t-tv-.12)/.16)**2); k(mix((-2.8,-5.5,1.35),(-2.6,-5.1,1.35),q), mix((2.9,3.4,1.80),(4.2,2.7,1.80),e(t,tv+.35,tv+.9)), 21, .02+.05*w, .003+stoss(t,tv,.10)+stoss(t,tv+.42,.07), t)
    return u
def _kul2():
    strassenbaecker(); passanten(leute(),GEHER)(.2,9)
ham2 = nahe('ham2',(.2,-2.4,0),0,2,_kul2)
# ---------------------------------------------------------------- 2 Einmal um die Erde
def erde_():
    """Zwei Feuerspuren, orange und lila, ziehen einmal um die ganze Kugel."""
    welt((.02,.04,.10),.35,(.002,.004,.012)); sterne(1600,900,4,.7); ort = erdkugel(); a = ort(10,50).normalized(); b = Vector((0,0,1)).cross(a).normalized(); b = (b+Vector((0,0,-.25))).normalized(); b = (b-a*b.dot(a)).normalized(); n = a.cross(b); so = sonne((0,0,0),5.0,(1,.95,.88),.01); so.rotation_euler = (-(a+n*.35+b*.55)).to_track_quat('-Z','Y').to_euler(); so2 = sonne((0,0,0),.9,(.55,.7,1),.01); so2.rotation_euler = (a-b*.4).to_track_quat('-Z','Y').to_euler(); D = DA['erde']; t0 = .75; t1 = D-.35; k = Kam(34)
    P = lambda w,h,s: (a*cos(w)+b*sin(w))*(100+h)+n*s; ph = lambda t: 2*pi*(e(t,t0,t1)*.35+.65*max(0,min(1,(t-t0)/(t1-t0)))); m_ = [glut('erdspur%d'%i,f,st) for i,(f,st) in enumerate(((ORA,5),(LIL,5)))]; K_ = [kugel((0,0,0),1,glut('erdkopf%d'%i,(1,.75,.4) if i == 0 else (.8,.6,1),16)) for i in (0,1)]; SP = [[(kugel((0,0,0),1,m_[i]),j) for j in range(150)] for i in (0,1)]; F_ = [(kugel((0,0,0),1,m_[0]),j) for j in range(0)]
    def u(t):
        w = ph(t)
        for i in (0,1):
            wi = max(0,w-(.10 if i else 0)-.06*sin(t*3)*i); s = -3.4 if i == 0 else 3.4; K_[i].location = P(wi,4.6,s); K_[i].scale = (max(.001,3.4*(1+.12*sin(t*50+i)) if t > t0 else 0),)*3
            for o,j in SP[i]: q = wi-j*.042; o.location = P(q,3.9,s) if q > 0 else (0,0,0); g = max(1.0,3.0*(1-j/16)); o.scale = (g,)*3 if q > 0 else (.001,)*3
        z = e(t,.0,t0+.5); wk = .30*sin(w); k(a*mix((190,0,0),(300,0,0),z)[0]+b*(40+18*sin(w*.5))+n*60, a*mix((70,0,0),(0,0,0),z)[0], 34, .06, .10, t)
    return u
def duene(name, f, seed=3, h=7, y1=700, breit=500, flach=9):
    H = lambda x,y: (.5+.5*hoch(x*.55,y*.55,seed))*h*min(1,max(0,(abs(x)-flach)/26))**1.3+max(0,(y-90)/60)*min(1,max(0,(y-90)/80))*(1+hoch(x*.10,y*.10,seed+2))*1.6; n = 150; X = lambda i: breit*math.copysign(abs(2*i/n-1)**1.7,2*i/n-1); Y = lambda j: -60+(y1+60)*(j/n)**1.6
    o = netz([(X(i),Y(j),H(X(i),Y(j))-.02) for j in range(n+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],f); [setattr(p,'use_smooth',True) for p in o.data.polygons]; return H
def kamel():
    g = gelenk('Kamel'); m = foto('kamelfell','knitted_fleece',1.4,(1.25,.80,.42),.6,1.2,.2); d = mat('dunkel',DUNKEL,.15); kugel((0,0,1.75),(.52,.98,.55),m,g); [kugel((0,y,2.28),(.30,.34,.42),m,g) for y in (-.32,.42)]; [schlauch([(x,y,1.55),(x*1.05,y+.03,.85),(x,y,.06)],[.17,.11,.10],m,g) for x in (-.28,.28) for y in (-.62,.66)]; [kugel((x,y-.05,.07),(.14,.18,.08),d,g) for x in (-.28,.28) for y in (-.62,.66)]
    H = gelenk('Hals',g,(0,-.80,1.80)); schlauch([(0,0,0),(0,-.42,.05),(0,-.62,.50),(0,-.66,.95)],[.26,.22,.18,.17],m,H); K = gelenk('KKopf',H,(0,-.68,1.08)); kugel((0,-.05,0),(.24,.30,.23),m,K); kugel((0,-.36,-.06),(.18,.25,.16),m,K); [kugel((x*.19,-.12,.12),(.075,.075,.085),farbe('weiss'),K) for x in (-1,1)]; [kugel((x*.225,-.165,.115),.040,d,K) for x in (-1,1)]; [halb((x*.19,-.12,.135),(.085,.085,.085),m,K,.02,.2) for x in (-1,1)]; [kugel((x*.2,.12,.18),(.05,.05,.12),m,K) for x in (-1,1)]
    U = kugel((0,-.42,-.17),(.145,.17,.06),mat('lippe_k',(.42,.20,.12),.6),K); return g,H,K,U
def wueste():
    stadt.licht(); sa = foto('m_sand','white_rough_plaster',5.0,(1.25,.78,.40),.8,1.15,.15); duene('Sand',sa); quader((0,-355,-.06),(1000,600,.1),sa,None,0); rnd = random.Random(2); [netz([(x-r,y,-1),(x,y-r,-1),(x+r,y,-1),(x,y+r,-1),(x,y,r*.95)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],foto('m_pyr','granite_tile',7.0,(1.3,.95,.60),.8,1.7,.3)) for x,y,r in ((-34,150,26),(26,190,34),(66,150,17))]; N = Netze(); [N.k((x,y,.1),(r,r*.8,r*.6),'putz0') for x,y,r in [(rnd.choice((-1,1))*rnd.uniform(5,16),rnd.uniform(-6,60),rnd.uniform(.10,.45)) for _ in range(46)]]; N.fertig(None,0)
    KG = gelenk('Kaktus',None,(6.2,13,0)); gr = mat('kaktus',(.06,.26,.08),.7); [schlauch(p_,r,gr,KG) for p_,r in (([(0,0,-.2),(0,0,1.5),(0,0,3.0)],[.34,.34,.26]),([(0,0,1.2),(.75,0,1.3),(.85,0,2.2)],[.18,.20,.16]),([(0,0,1.6),(-.65,0,1.7),(-.75,0,2.4)],[.16,.18,.14]))]; g,H,K,U = kamel(); g.location = (-2.7,.6,0); g.rotation_euler[2] = .72; D = DA['wueste']; tv = satz('wueste',0)-.30; tc = tv+.62; s1 = satz('wueste',1); p = Paar((.95,.70,.42),90,True); yR = lauf_y(tv,34); yS = lambda t: yR(t)+3.6; k = Kam(27); luftdunst(900,(.80,.70,.58),.8,60)
    def u(t):
        p(t,yR,yS,1.55,1.40,34,gross=1.7,breit=1.6); d = t-tv; lenker(p.S,0); p.S.K.rotation_euler = (-.14,0,-.5*e(t,.4,.8)); p.S.arme[1].setze(((.36,0,1.46),(.60,-.10,1.2),(.42,-.30,1.02))); bl = -.55*e(d,-.9,-.1)+1.35*e(d,-.05,.22); K.rotation_euler = (0,0,.45-bl*.85); H.rotation_euler = (0,0,-.35*bl); U.location = (.05*sin(t*9),-.42,-.17-.03*abs(sin(t*9)))
        if t >= tc:   # mitfahren: Rüdiger zieht, Sultan ruht sich aus
            Y = yR(t); q = e(t,tc,D); p.S.K.rotation_euler = (-.22,0,-.25*e(t,tc+.5,tc+.8)); verschraenkt(p.S); p.R.K.rotation_euler = (.05,0,-1.5*(e(t,s1-.1,s1+.15)-e(t,s1+.75,s1+1.0))); k(mix((-1.5,Y-5.0,1.15),(-1.1,Y-5.4,1.35),q), mix((.95,Y+.6,1.45),(1.05,Y+.6,1.50),q), 29, .05*sin(t*2.4), .018, t); return
        z = e(d,.05,.5); k(mix((-.7,-6.9,1.75),(-.9,-6.5,1.75),e(t,0,D)), mix((.10,3,1.85),(-.6,1,1.95),z), 27, .02, .004+stoss(d,0,.14), t)
    return u
def mauer():
    """Oben auf einer endlosen Mauer über grüne Berge."""
    stadt.licht(); X_ = lambda y: 0 if y < 26 else 26*sin((y-26)*.022)*min(1,(y-26)/50); Z_ = lambda y: 0 if y < 26 else 9*(1-cos((y-26)*.045))*.7+(y-26)*.05; st = foto('m_mauer','granite_tile',1.8,(1.15,.98,.80),1.0,1.9,.5); n = 150; Xi = lambda i: 520*math.copysign(abs(2*i/n-1)**1.6,2*i/n-1); Yj = lambda j: -40+800*(j/n)**1.5
    def H(x,y): q = min(1,abs(x-X_(y))/60); return Z_(y)-5.5-22*q**.8+16*hoch(x*.32,y*.32,1.2)*q
    o = netz([(Xi(i),Yj(j),H(Xi(i),Yj(j))) for j in range(n+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],foto('m_berg_g','leafy_grass',9.0,(.62,1,.42),1,1.0,.45)); [setattr(q,'use_smooth',True) for q in o.data.polygons]
    v,f = [],[]; ys = [-14+2.0*i for i in range(150)]
    for y in ys: x,z = X_(y),Z_(y); v += [(x-2.7,y,z-14),(x-2.7,y,z+.55),(x-2.3,y,z+.55),(x-2.3,y,z),(x+2.3,y,z),(x+2.3,y,z+.55),(x+2.7,y,z+.55),(x+2.7,y,z-14)]
    for j in range(len(ys)-1): f += [(j*8+i,(j+1)*8+i,(j+1)*8+i+1,j*8+i+1) for i in range(7)]
    netz(v,f,st); N = Netze(); [N.q((X_(y)+s*2.5,y,Z_(y)+.85),(.42,.95,.75),'grau') for y in [-14+1.9*i for i in range(150)] for s in (-1,1)]
    for y in (38,92,150): x,z = X_(y),Z_(y); N.q((x,y,z+1.5),(7,7,9),'grau'); [N.q((x+a*3.1,y+b*3.1,z+6.4),(.9,.9,1.0),'grau') for a in (-1,0,1) for b in (-1,0,1) if a or b]; N.q((x,y,z+7.6),(4.6,4.6,2.4),'rot'); N.z((x,y,z+9.6),4.6,1.8,'schiefer',4,.4)
    N.q((X_(38),34.45,Z_(38)+1.2),(1.9,.1,3.4),'dunkelgruen'); N.fertig(None,.02); random.seed(5); wald([(x,y,H(x,y)-.3,random.uniform(1.0,2.4)) for x,y in [(random.choice((-1,1))*random.uniform(9,90),random.uniform(2,220)) for _ in range(170)]]); D = DA['mauer']; tv = .92; p = Paar((.75,.70,.62),50); yS = lauf_y(tv-.14,44); yR = lauf_y(tv+.12,44); k = Kam(25); luftdunst(900,(.60,.70,.86),.9,60)
    def u(t): p(t,yR,yS,1.30,.05,44,gross=.75); verschraenkt(p.S); k((-1.75,-4.4,1.15), mix((.5,9,1.6),(1.1,3,1.2),e(t,tv-.2,tv+.3)), 25, .05, .008+stoss(t,tv-.14,.10)+stoss(t,tv+.12,.10), t)
    return u
def faultier():
    g = gelenk('Faultier'); m = foto('faulfell','knitted_fleece',1.0,(.75,.58,.40),.8,1.2,.2); h = mat('faulgesicht',(.80,.66,.46),.8); d = mat('dunkel',DUNKEL,.15); kugel((0,0,-.85),(.34,.30,.52),m,g); K = gelenk('FK',g,(0,-.12,-1.52)); kugel((0,0,0),(.30,.28,.27),m,K); kugel((0,-.13,0),(.23,.18,.20),h,K); [kugel((s*.10,-.285,.03),(.060,.03,.045),mat('maske',(.12,.06,.03),.8),K) for s in (-1,1)]; [kugel((s*.10,-.305,.035),.024,d,K) for s in (-1,1)]; kugel((0,-.32,-.03),(.045,.03,.035),d,K); schlauch([(-.10,-.285,-.09),(0,-.31,-.115),(.10,-.285,-.09)],.012,d,K)
    schlauch([(-.24,0,-.55),(-.40,0,-.20),(-.22,0,.06)],[.11,.09,.07],m,g); schlauch([(.10,0,-.45),(.20,.05,-.15),(.12,0,.06)],[.11,.09,.07],m,g); A = Arm(((.26,-.05,-.62),(.60,-.20,-.75),(.55,-.30,-1.05)),m,m,h,g,.9); return g,K,A
def dschungel():
    stadt.licht(); boden((.05,.12,.03),'dschungelboden',400,-.03); quader((0,40,-.02),(5.4,140,.05),foto('m_pfad','worn_asphalt',4.0,(1.0,.62,.34),1.2,1.1,.5),None,0); BA = [baum(41),baum(42),baum(47)]; rnd = random.Random(6); Bt = blattmat('grossblatt',(.05,.24,.04)); Bh = blattmat('hellblatt',(.16,.36,.05))
    for _ in range(150): s = rnd.choice((-1,1)); x,y = s*rnd.uniform(4.6,26),rnd.uniform(-3,95); c,_z = kopie(BA[rnd.randrange(3)]); gq = rnd.uniform(1.0,2.6); c.location = (x+s*gq,y,-.2); c.scale = (gq,gq,gq*1.3); c.rotation_euler[2] = rnd.uniform(0,6)
    [setattr(b,'location',(0,300,-50)) for b in BA]
    def palmblatt(o, a, l, kipp, m): v = []; c,s = cos(a),sin(a); n = 7; [v.extend([(o[0]+c*l*r-s*w,o[1]+s*l*r+c*w,o[2]+kipp*l*r-l*.75*r*r),(o[0]+c*l*r,o[1]+s*l*r,o[2]+kipp*l*r-l*.75*r*r+.06*l),(o[0]+c*l*r+s*w,o[1]+s*l*r-c*w,o[2]+kipp*l*r-l*.75*r*r)]) for r,w in [(i/n,.20*l*sin(pi*min(1,.08+i/n))) for i in range(n+1)]]; netz(v,[(3*i+j,3*i+j+1,3*i+j+4,3*i+j+3) for i in range(n) for j in (0,1)],m)
    for _ in range(46): s = rnd.choice((-1,1)); o = (s*rnd.uniform(3.0,5.6),rnd.uniform(-2.5,45),0); g = rnd.uniform(.9,1.8); [palmblatt(o,a+rnd.uniform(-.3,.3),g,rnd.uniform(.8,1.3),rnd.choice((Bt,Bh))) for a in [i*1.05 for i in range(6)]]
    ri = foto('rinde','bark_brown_02',.9,None,1,.9,.2); schlauch([(-6,1.2,3.0),(-2.5,.4,3.35),(.2,.2,3.30),(3.0,.8,3.7)],[.30,.22,.17,.10],ri); [schlauch([(x,y,8),(x+.2,y,4.5),(x-.1,y,3.0+.3*i)],.035,Bt) for i,(x,y) in enumerate(((-2.4,2.6),(2.7,4),(1.8,8),(-1.9,9)))]; fg,K,A = faultier(); fg.location = (-1.25,.25,3.30); D = DA['dschungel']; tv = .88; p = Paar((.60,.42,.26),50); yR = lauf_y(tv-.12,42); yS = lauf_y(tv+.14,42); k = Kam(27); r2 = random.Random(77); BL = [(netz([(-.10,0,0),(0,-.2,.02),(.10,0,0),(0,.2,.02)],[(0,1,2,3)],Bh),r2.uniform(-1,1),r2.uniform(.4,1.5),r2.uniform(-1,1)) for i in range(34)]; luftdunst(260,(.45,.62,.42),.7,18)
    def u(t):
        p(t,yR,yS,1.35,.10,42,gross=1.2); verschraenkt(p.S); d = max(0,t-tv); A.setze(armmix(((.26,-.05,-.62),(.55,-.20,-.72),(.50,-.30,-1.00)),((.26,-.05,-.62),(.62,-.28,-.60),(.98,-.42,-.52)),e(t,.1,D))); K.rotation_euler = (0,0,.35*e(t,.3,D+.4)); fg.rotation_euler = (0,.35*math.exp(-d*1.5)*sin(d*9)*(d > 0),0)
        for i,(o,a,b,c) in enumerate(BL): o.location = (.9+1.9*a-.8*d*a,1.5+4*c-8*d*b,.03+(3.4*d*b-2.2*d*d) if d else .02); o.rotation_euler = (7*d*b,5*d+i,9*d*a)
        k((.30,-5.0,1.95), (-.05,3,2.02), 27, -.03, .006+stoss(t,tv-.12,.09)+stoss(t,tv+.14,.09), t)
    return u
def pinguin():
    g = gelenk('Pinguin'); s_ = mat('ping_s',(.02,.025,.04),.35); w = farbe('weiss'); o = farbe('orange'); kugel((0,0,.46),(.27,.25,.45),s_,g); kugel((0,-.055,.42),(.215,.215,.38),w,g); K = gelenk('PK',g,(0,0,.96)); kugel((0,0,0),(.19,.19,.18),s_,K); [kugel((s*.075,-.125,-.005),(.075,.075,.085),w,K) for s in (-1,1)]; [kugel((s*.07,-.190,.02),.026,s_,K) for s in (-1,1)]; kugel((0,-.21,-.04),(.045,.10,.035),o,K); [kugel((s*.11,-.09,.03),(.09,.15,.035),o,g) for s in (-1,1)]; [kugel((s*.27,0,.52),(.05,.12,.26),s_,g) for s in (-1,1)]; return g
def eis():
    stadt.licht(); sn = mat('schnee_e',(.80,.87,.96),.5,'gras'); duene('Eis',sn,5,3.2); rnd = random.Random(8); ei = mat('eisberg',(.38,.66,.86),.15)
    for x,y,r in ((-22,60,13),(17,72,16),(-48,95,22),(44,110,24),(4,150,26),(-13,34,4),(12,36,3.6)): v = [(x+r*.75*cos(a)*q*rnd.uniform(.8,1.2),y+r*.7*sin(a)*q*rnd.uniform(.8,1.2),h*r*rnd.uniform(.85,1.15)-.4) for q,h in ((1,0),(.85,.45),(.45,.85)) for a in [2*pi*i/9 for i in range(9)]]+[(x,y,r*1.05)]; netz(v,[(j*9+i,j*9+(i+1)%9,(j+1)*9+(i+1)%9,(j+1)*9+i) for j in (0,1) for i in range(9)]+[(18+i,18+(i+1)%9,27) for i in range(9)],ei)
    P0 = pinguin(); PI = []
    for j in range(5):
        for i in range(3): c,_ = kopie(P0); PI.append((c,-3.1+.72*i+.36*(j%2)+rnd.uniform(-.06,.06),.2+1.05*j,rnd.uniform(-1,1)))
    P0.location = (0,300,-50); D = DA['eis']; tv = .85; p = Paar((.92,.96,1.0),90); yR = lauf_y(tv-.10,42); yS = lauf_y(tv+.30,42); k = Kam(27); luftdunst(500,(.72,.82,.94),.85,40)
    def u(t):
        p(t,yR,yS,1.35,.95,42,gross=1.6,breit=1.6); p.R.K.rotation_euler[2] = -.3
        for i,(c,x,y,r) in enumerate(PI): d = max(0,t-(tv-.10-y/42+.06+.02*(i%3))); f = min(d,.62); q = e(d,.0,.45); c.location = (x-1.1*f*(1+.4*r),y-2.4*f-(1.6*max(0,d-.62) if d > .62 else 0),max(.02,2.6*f-4.6*f*f)+.12*q); c.rotation_euler = (-1.5*q+.2*r*sin(d*9)*q,.5*r*q,.5*sin(i+t*2)*(1-q)+3.0*r*q)
        k((-.35,-5.6,1.05), mix((-.25,4,1.25),(-.75,2,1.0),e(t,tv,D)), 26, .04, .006+stoss(t,tv-.10,.10)+stoss(t,tv+.30,.08), t)
    return u
def meer_():
    """Übers Wasser, Rüdiger stellt die Pantoffeln auf und zieht eine Dampfwand hinter sich her."""
    stadt.licht(); w = wasser('meer',(.012,.20,.26),.75,.7); W = flaeche_(-220,1600,1500,-.10,w,.05); p = Paar((.93,.97,1.0),70,False,True,True); D = DA['meer']; tb = satz('meer')+.75; rn = random.Random(4); GI = [(kugel((0,0,0),1,mat('gischt',(.86,.93,.97),.55)),rn.random(),rn.uniform(-1,1),rn.uniform(.03,.11),i%3) for i in range(150)]; DA_ = [(kugel((0,0,0),1,dunst('dampf',(.96,.97,1.0),.6)),rn.random(),rn.uniform(-1,1),rn.uniform(.35,.8)) for _ in range(46)]; IN = [(ballen((x,y,z),s_,i),x,y) for i,(x,y,z,s_) in enumerate(((-90,420,60,16),(70,380,75,14),(10,600,90,22)))]; N = Netze(); N.k((-60,300,-2),(34,20,9),'laub1'); N.k((90,340,-3),(26,20,12),'laub2'); N.fertig(None,0); FI = [fisch(None,(0,0,-9),1.4) for _ in range(3)]; k = Kam(28); luftdunst(1100,(.62,.76,.90),.9,80)
    def u(t):
        p(t,lambda q: 0,lambda q: .9-1.2*e(q,tb,tb+.4)-16*rein(q,tb+.5,D+.4),.95,-1.05,40,gross=1.2); br = e(t,tb-.15,tb+.12); W.location = (0,(-38*t)%4.0*1.0,0); [setattr(b,'rotation_euler',(-1.35+.62*br+.06*sin(t*60)*br,0,0)) for b in p.R.beine]; p.C.rotation_euler = (-.20*br+.03*sin(t*30),.04*sin(t*5),.05*sin(t*3)); [a.setze(((a.s*.40,0,1.24),(a.s*.66,.10,1.02),(a.s*.46,.12,.72))) for a in p.R.arme]; p.R.K.rotation_euler = (.25*br,0,.35*(1-br)*sin(t*2)-.5*e(t,D-.8,D-.5))
        for o,pp,b,r,i in GI: q = (t/.55+pp)%1; X = (.95,-1.05,.95)[i]; o.location = (X+b*(.25+1.9*q),(-.5 if i == 2 else .5)+16*q,.02+3.4*q*(1-q)*(.4+abs(b))*(1+br*(i != 1))); o.scale = (r*(1-q*.5),)*3
        for o,pp,b,r in DA_: q = (t/.9+pp)%1; an = br if t-q*.9 > tb-.15 else 0; o.location = (.95+b*(.4+1.6*q),-.8+15*q,.2+2.6*q**.7); o.scale = (max(.001,r*(.4+2.2*q)*(1-q)**.5*an),)*3
        for i,o in enumerate(FI): q = (t*.75+i*.37)%1; o.location = ((-2.6,2.9,-3.3)[i],12-20*q,-.4+6.5*q*(1-q)); o.rotation_euler = (.1,-1.1+2.2*q,(.9,2.2,1.2)[i])
        z = e(t,tb-.35,tb+.1); k(mix((-1.6,-6.4,1.35),(2.7,-4.2,.95),z), mix((0,.4,1.2),(.75,.4,1.05),z), 28-2*z, .06*sin(t*2)+.04*z, .014+.02*br, t)
    return u
# ---------------------------------------------------------------- 3 Vor der Tür
def stopp():
    """Aus der anderen Richtung: Die Hausschuhe qualmen, einen Zentimeter vor der Tür steht der Stuhl."""
    L = strassenbaecker(); p = Paar(n=60,spur=False); p.W.rotation_euler[2] = pi; D = DA['stopp']; s0,s1 = satz('stopp'),satz('stopp',1); th = s0+.45; B_ = bpy.context.scene; p.g.location = (0,0,-50); k = Kam(26); rn = random.Random(5); QU = [(kugel((0,0,0),1,dunst('schuhrauch',(.42,.40,.40),.7)),rn.random(),rn.uniform(-1,1),rn.uniform(.10,.24)) for _ in range(34)]; GL = [kugel((0,0,0),1,glut('sohlenglut',(1,.25,.03),6)) for _ in range(2)]; SB = [quader((0,0,0),(.16,1,.008),mat('bremsspur',(.012,.012,.014),.9),None,0) for _ in range(2)]
    def u(t):
        q = raus(t,-.25,th); y = -46+45.35*q+.0; dr = e(t,th-.55,th-.05); w = math.exp(-max(0,t-th)*5)*sin(max(0,t-th)*18)*(t > th); p.W.location = (0,0,0); p.W.rotation_euler = (0,0,0); X = .4+5.30*e(t,th-.75,th); yy = y+1.55*e(t,th-.75,th)-.15; p.C.location = (X,yy,.02+.10*e(t,th-.55,th-.35)); p.C.rotation_euler = (-.22*(1-e(t,th-.1,th+.05))-.12*w,0,pi-(pi/2)*dr); p.g.location = (0,0,-50); vv = max(0,1-q)
        [o.__setattr__('scale',(.001,)*3) for o,*_ in p.D]; br = 1-e(t,th+.5,th+.9); [setattr(b,'rotation_euler',(-1.35+.62*br,0,0)) for b in p.R.beine]; [a.setze(((a.s*.40,0,1.24),(a.s*.64,-.05,.98),(a.s*.44,-.30,.76))) for a in p.R.arme]; p.R.K.rotation_euler = (.10*w-.05,0,.75*e(t,s1-.1,s1+.15)*(1-e(t,s1+.9,s1+1.1))-.35*e(t,s1+1.0,s1+1.25)); p.R.strähne.rotation_euler = (.9*(1-e(t,th,th+.2))+.4*w,0,0)
        for o,pp,b,r in QU:
            q_ = (t/1.1+pp)%1; t0 = t-q_*1.1; qq = raus(t0,-.25,th); X0 = .4+5.30*e(t0,th-.75,th); y0 = -46+45.35*qq+1.55*e(t0,th-.75,th)-.15; f_ = .75 if t0 > th-.3 else .3; o.location = (X0+f_*e(t0,th-.55,th-.05)+b*.25,y0+f_*(1-e(t0,th-.55,th-.05))+b*.2,.15+1.5*q_); o.scale = (max(.001,r*(.5+2.4*q_)*(1-q_)**.5),)*3
        for i,o in enumerate(GL): o.location = (X+.92*e(t,th-.55,th-.05)+(i-.5)*.0,yy+(i-.5)*.34,.20) if t > th-.1 else (0,0,-9); o.scale = (.10,.09,.04)
        for i,o in enumerate(SB): o.location = (.4+(i-.5)*.4,(y-46-.5)/2,.012); o.scale = (1,max(.01,y+46),1)
        z = e(t,s1-.35,s1+.15); zi = e(t,th-.9,th); k(mix((3.6,6.8,1.15),(5.0,5.7,1.45),e(t,th-.5,s1)), mix(mix((.6,-6,1.2),(5.35,.75,1.25),zi),(5.45,.75,1.45),z), 25+4*z, -.03, .02*(t < th)+stoss(t,th,.12), t)
    return u
def pointe():
    """Sultan kommt mit der Tüte aus der Bäckerei, auf der Brust klebt ein Schild: RÜDIGER."""
    L = strassenbaecker(); D = DA['pointe']; s1 = satz('pointe',1); T_ = quader((0,0,0),(.9,.9,2.5),mat('dunkelraum',(.10,.055,.03),.9),None,0); T_.location = (6.05,.47,1.42); T_.scale = (.10,1.18,1); C = gelenk('Stuhlfahrt'); f2.buerostuhl(C); R = ruediger(3,.5); R.w.parent = C; R.w.location = (0,-.02,.16); sitzen(R,-1.35); C.location = (3.45,1.95,.03); C.rotation_euler[2] = .63; S = sultan(1.06); BT = gelenk('Tuete'); quader((0,0,0),(.36,.24,.46),mat('tuete',(.62,.42,.22),.9),BT,.03); [kugel((x,0,.26),(.12,.11,.10),mat('broetchen',(.72,.40,.12),.7),BT) for x in (-.09,.09)]
    AK = gelenk('Namensschild',S.w,(-.02,-.405,1.28)); AK.rotation_euler = (-.16,.06,0); quader((0,0,0),(.52,.018,.32),farbe('weiss'),AK,.015); quader((0,-.010,.105),(.52,.012,.11),farbe('rot'),AK,.004); schrift('ICH BIN',(0,-.019,.105),.075,farbe('weiss'),AK); schrift('RÜDIGER',(0,-.012,-.045),.118,mat('dunkel',DUNKEL,.15),AK); B_,M = baeckermann(); k = Kam(28); fl = flaeche((1.5,-3.5,3.2),(5,1,1.5),160,2.2,(1,.92,.80))
    def u(t):
        g = e(t,.05,.75); S.ort(6.1-1.55*g,.55-.10*g,.12,-pi/2+.55*e(t,.5,.85)); geh(S,t,1.7) if g < 1 else [setattr(b,'rotation_euler',(0,0,0)) for b in S.beine]; S.K.rotation_euler = (-.14,0,-.30*e(t,1.2,1.5)+.0); ho = e(t,.8,1.1); wz = e(t,s1-.05,s1+.25); S.arme[0].setze(armmix(((-.36,0,1.46),(-.62,-.10,1.2),(-.52,-.30,.98)),((-.36,0,1.46),(-.70,-.22,1.40),(-.72,-.48,1.72)),ho)); S.arme[1].setze(armmix(((.36,0,1.46),(.60,-.05,1.2),(.42,-.22,1.0)),((.36,0,1.46),(.56,-.38,1.16),(.20,-.56,1.12+.02*sin(t*14)*(t > s1+.4))),wz)); bpy.context.view_layer.update(); BT.location = S.w.matrix_world@(Vector(S.arme[0].ende)+Vector((0,-.05,-.20))); BT.rotation_euler = (0,.05*sin(t*5),S.w.rotation_euler[2])
        B_.ort(6.0,2.05,.12,-pi/2+.2); B_.K.rotation_euler = (.10*max(0,sin(t*5))*(t < 2),0,.3); R.K.rotation_euler = (-.10+.35*e(t,s1+1.2,s1+1.5),0,.05); R.w.rotation_euler = (0,0,0); [a.setze(((a.s*.40,0,1.24),(a.s*.62,-.10,.98),(a.s*.42,-.42,.80))) for a in R.arme]; R.strähne.rotation_euler = (0,1.3*e(t,s1+1.1,s1+1.35),0)
        z = e(t,s1-.35,s1+.05); k(mix((.9,-5.4,1.65),(2.35,-2.25,1.80),z), mix((4.2,1.0,1.5),(4.25,.60,1.62),z), 27+3*z, .015, .003+stoss(t,s1+.1,.03), t)
    return u
ende2 = lambda: ende('GLÜHBIRNE','NOCH 4 MINUTEN',True)
BAU2 = {'tor':tor,'sultan':auftritt,'ampel':ampel,'knopf':nahe('knopf',(1.35,-10.9,0),.05,0,lambda: (strasse(),ampelmast(3.4,-10.6))),'moebel':moebel,'stuhl':stuhl,'wasch':wasch,'baecker':baecker,'ham2':ham2,'erde':erde_,'wueste':wueste,'mauer':mauer,'dschungel':dschungel,'eis':eis,'meer':meer_,'stopp':stopp,'pointe':pointe,'ende':ende2,'ham3':ham3}
SCHNITTE = [(n,a,b,BAU2[n]) for n,a,b in PLAN['schnitt'] if n in BAU2]
if __name__ == '__main__': werkzeug.haupt(SCHNITTE)
