"""Duell 1: Wer ist schneller auf 100? Aufruf wie folge_01_film.py. Schnittplan: ton/plan_duell_01.json"""
import os; os.environ['RUEDI_PLAN'] = 'plan_duell_01.json'
from folge_01_film import *
from folge_02_film import erde_
from wagen import *
from szenen import gisela
def stadt_(frei=()):
    """Innenstadt zum Fahren, Richtung -y. frei: (Seite, von, bis) ohne geparkte Autos."""
    strasse(46,-165); A = autos(); L = [(j,3.35,30-j*7.0,0) for j in range(26)]+[(j+2,-3.35,33-j*6.4,pi) for j in range(28)]; parker(A,[q for q in L if not any(q[1]*s > 0 and a < q[2] < b for s,a,b in frei)]); weg(A); return passanten(leute(),GEHER)
def linie(y=-2.9):
    w,d = farbe('strich'),mat('dunkel',DUNKEL,.15); [quader((-2.25+.5*i,y-.25*j,.022),(.5,.25,.012),w if (i+j)%2 else d,None,0) for i in range(10) for j in range(2)]
def eieruhr(e, ort=(0,-.22,1.87), s=1):
    g = gelenk('Eieruhr',e,ort); g.scale = (s,)*3; w = farbe('weiss'); o = farbe('orange'); kugel((0,0,.15),(.15,.15,.17),o,g); D_ = gelenk('Oben',g,(0,0,.17)); kugel((0,0,0),(.158,.158,.175),w,D_); [quader((.158*sin(a),-.158*cos(a),.01),(.012,.012,.05),mat('dunkel',DUNKEL,.15),D_,0,(0,0,a)) for a in [2*pi*i/12 for i in range(12)]]; quader((0,-.165,-.02),(.03,.02,.07),farbe('rot'),g,0); return D_
def rollator(e):
    g = gelenk('Rollator',e,(0,-.62,0)); m = mat('chrom',(.5,.5,.52),.2); r = mat('reifen',(.02,.02,.024),.8); R = []
    for s in (-1,1): schlauch([(s*.30,.34,1.02),(s*.30,.20,1.04),(s*.30,-.22,.16)],.03,m,g); schlauch([(s*.30,.12,.85),(s*.30,.34,.16)],.03,m,g); R += [zylinder((s*.30,y,.12),.12,.06,r,g,(0,pi/2,0),.01) for y in (-.24,.36)]
    quader((0,.02,.62),(.56,.30,.04),farbe('rot'),g,.01); quader((0,-.14,.78),(.50,.22,.26),farbe('tuerkis'),g,.04); return R
def motor(e):
    """Rasenmähermotor auf der Haube und Messerkasten vor der Stoßstange."""
    g = gelenk('Motor',e,(0,-1.25,1.10)); r = farbe('rot'); m = mat('chrom',(.5,.5,.52),.2); quader((0,0,.20),(.72,.62,.34),r,g,.08); [quader((0,0,.42+.05*i),(.50,.46,.022),m,g,0) for i in range(5)]; zylinder((0,0,.72),.24,.10,r,g,bevel=.03); ZU = gelenk('Zug',g,(.18,0,.72)); kugel((0,0,0),(.07,.05,.05),farbe('orange'),ZU); schlauch([(-.30,.10,.45),(-.52,.14,.60),(-.60,.16,.95)],.065,m,g)
    K = gelenk('Messer',e,(0,-2.62,.34)); zylinder((0,0,0),.78,.26,r,K,bevel=.06); zylinder((0,0,.16),.30,.10,mat('dunkel',DUNKEL,.15),K); M = gelenk('Blatt',K,(0,0,-.17)); quader((0,0,0),(1.7,.14,.02),m,M,0); [quader((s*.35,.55,.06),(.08,.7,.08),m,K,.01) for s in (-1,1)]; return g,M,ZU
def brille_(e=None):
    g = gelenk('Brille',e); m = mat('brille_f',(.20,.02,.14),.2); [ring((s*.20,0,0),.15,.030,m,g,(pi/2,0,0)) for s in (-1,1)]; schlauch([(-.06,0,.04),(0,-.02,.07),(.06,0,.04)],.022,m,g); [schlauch([(s*.34,0,.02),(s*.37,.25,.03),(s*.36,.45,-.04)],.018,m,g) for s in (-1,1)]; return g
def dachturbine(c): g,F,fl = turbine(c.A,(0,.62,3.28),1.08); [quader((s*.42,.1+.9*i,2.35),(.09,.09,.6),mat('chrom',(.5,.5,.52),.2),c.A,.01) for s in (-1,1) for i in (0,1)]; return g,F,fl
def test():
    """Corsa kriecht los. Innen: Rüdiger höchst konzentriert, draußen überholt Gisela mit dem Rollator."""
    P = stadt_(); linie(); D = DA['test']; c = Corsa(); U_ = eieruhr(c.A,(-.30,.10,2.20),.95); s1,s2 = satz('test',1),satz('test',2); G = gisela(True); RO = rollator(G.w); sp = Spur(n=12,funken=0); k = Kam(30); y = lambda t: -.045*max(0,t-.8)**2
    def u(t):
        Y = y(t); P(t,Y); c(-1.0,Y,t,.3*max(0,t-.8)); c.A.rotation_euler = (-.02*(t > .8)+.005*sin(t*37),.007*sin(t*29),0); sp(t,y,-1.0,0,.35,.4); [setattr(o,'scale',(.001,)*3) for L in sp.G for o in L]; U_.rotation_euler = (0,0,-2*t); inn = s1-.05 <= t < s2-.05; q = e(t,s1,s2-.2)
        gy = 5.6+1.0*(1-e(t,0,s1)) if t < s1 else mix((Y+4.4,0,0),(Y-1.1,0,0),(t-s1)/(s2-s1))[0]; gy = gy if t < s2 else Y-1.1-1.25*(t-s2); G.ort(1.25,gy,0,0); geh(G,t,2.1); [a.setze(((a.s*.42,0,1.16),(a.s*.52,-.14,1.05),(a.s*.34,-.36,1.14))) for a in G.arme]; G.K.rotation_euler = (0,0,-.9*e(t,s1+.5,s1+.9)*(1-e(t,s2-.1,s2+.3)))
        bl = e(t,s1+1.1,s1+1.4); c.F.K.rotation_euler = (.05,0,(.95*bl if inn else .30*(t < s1)+.55*(t >= s2)*(1-e(t,s2+.9,s2+1.2)))); z = c.innen(inn,(-.66,-1.06,-.28),(.22,.1,-.50))
        if inn: k(z[0],z[1],19-1*q,.02,.006,t)
        elif t < s1: k(mix((1.9,-9.4,2.0),(.9,-7.6,1.5),e(t,0,1.1)), mix((-.5,0,1.35),(-.6,0,1.4),e(t,0,1.1)), 29, .0, .004, t)
        else: k((.35,Y-6.2,1.35), (.1,Y,1.45), 27, .0, .004, t)
    return u
def auftritt():
    """Der BMW driftet quer neben Rüdiger, das Fenster ist unten. Standbild, Strahlen, Name."""
    P = stadt_(); linie(); D = DA['sultan']; s0 = satz('sultan'); tf = s0-.10; c = Corsa(); b = Bmw(); U_ = eieruhr(c.A,(-.30,.10,2.20),.95); ST = ueberstrahl(None,9.5); sp = Spur((.62,.45,.78),(.45,.10,1.0),44,24,2.4); F = flaeche((.2,-7.5,2.6),(-.9,-2.5,1.4),0,2.0,(1,.95,.9)); k = Kam(30); yb = lambda t: -3.3+34*(1-raus(t,.25,tf)); gl = [quader((0,0,0),(.03,.02,.5),leucht('blinkstern',(1,.93,.7),25),None,0) for _ in (0,1)]
    def u(t):
        T_ = min(t,tf); q = raus(T_,.25,tf); P(T_,yb(T_)); dr = .55*sin(pi*q); b(-1.0,yb(T_),T_,26*(1-q),-1.02*e(T_,tf-.60,tf-.02)-dr*.3,0,.06*sin(q*pi)); c(1.75,1.1,T_,0,.10); U_.rotation_euler = (0,0,-2*T_); sp(T_,yb,-1.0,20,1-q**4)
        c.F.K.rotation_euler = (0,0,-.1-.75*e(T_,tf-.5,tf-.2)); b.haltung(0); b.F.K.rotation_euler = (-.14*e(t,tf,tf+.2),0,.55*(1-e(T_,tf-.35,tf-.1))+1.05*e(T_,tf-.3,tf))
        p = raus(t,tf,tf+.16); a = 1-e(t,D-.20,D-.05); ST.location = (-.5,.4,1.6); ST.rotation_euler = (0,.35*t,0); ST.scale = (max(.001,p*a),)*3; F.data.energy = 260*p*a; b_ = math.exp(-((t-tf-.75)/.10)**2); bpy.context.view_layer.update(); kp = b.F.K.matrix_world@Vector((.16,-.52,.06)); [(setattr(o,'location',kp),setattr(o,'rotation_euler',(0,i*pi/2+.4+t*2,0)),setattr(o,'scale',(max(.001,b_),)*3)) for i,o in enumerate(gl)]
        z = raus(t,tf,tf+.14)+.15*e(t,tf+.14,D); k(mix(mix((-.3,-11.6,1.9),(-.2,-10.6,1.7),e(t,0,tf)),(-.15,-8.0,1.55),z), mix((.1,0,1.45),(-.45,-2.6,1.25),z), 29+3*z, -.05*p*a, .05*math.exp(-(t-tf)*7) if t >= tf else .006, t)
    return u
def halmfeld(x0, x1, y0, y1, n, h, seed, m):
    r = random.Random(seed); v,f = [],[]
    for _ in range(n):
        x,y = r.uniform(x0,x1),r.uniform(y0,y1); w = r.uniform(0,6.3); H = h*r.uniform(.6,1.2); c_,s_ = cos(w),sin(w); b = .3*H; i = len(v)
        for q,br in ((0,1),(.5,.8)): v += [(x+c_*b*q*q-s_*.022*br,y+s_*b*q*q+c_*.022*br,H*q),(x+c_*b*q*q+s_*.022*br,y+s_*b*q*q-c_*.022*br,H*q)]
        v.append((x+c_*b,y+s_*b,H)); f += [(i,i+1,i+3,i+2),(i+2,i+3,i+4)]
    return netz(v,f,m)
def maeher():
    """Rüdiger zieht den Motor an, der Corsa fräst eine Bahn durch die hohe Wiese."""
    stadt.licht(); wi = foto('m_wiese','leafy_grass',5.0,(.75,1.15,.40),.8,1.1,.4); quader((0,-60,-.1),(166,330,.2),wi,None,0); umland(70,False,8); luftdunst(); hm = material_halm(); N = Netze(); [N.q((-9+.9*i,-64,.55),(.14,.06,1.1),'creme') for i in range(0)]; N.fertig(None,0)
    y0 = -3.6; SG = [halmfeld(-1.05,1.05,y0-.8*(i+1),y0-.8*i,300,.85,i,hm) for i in range(46)]; [halmfeld(a,b,y0-38,y0+13,n,.85,90+j,hm) for j,(a,b,n) in enumerate(((1.15,7,11000),(-7,-1.15,11000),(7,16,7000),(-16,-7,7000)))]; quader((0,y0-12,.012),(2.2,62,.02),foto('m_bahn','leafy_grass',3.0,(1.5,1.9,.6),.4,1.3,.2),None,0); BL = busch((.95,.42,.04),5,120,.06); [(setattr(q,'location',(x,y,.2)),setattr(q,'scale',(1.1,)*3)) for x,y in ((-4,-9),(5,-14),(-6,-20),(4,-24),(7,-6)) for q,_ in (kopie(BL),)]; BL.location = (0,0,-50)
    c = Corsa(); g,M,ZU = motor(c.A); D = DA['maeher']; s1 = satz('maeher',1); ta = s1-.35; y = lambda t: -11.5*max(0,t-ta)**1.25; rn = random.Random(3); SC = [(quader((0,0,0),(.05,.012,.20),hm,None,0),rn.random(),rn.uniform(-1,1),rn.uniform(.5,1.3)) for _ in range(110)]; RA = [(kugel((0,0,0),1,dunst('abgas',(.30,.29,.28),.22)),i/12) for i in range(12)]; k = Kam(28)
    def u(t):
        Y = y(t); an = e(t,.95,1.1); fa = e(t,ta,ta+.3); c(0,Y,t,11*fa); z = e(t,.45,.65)-e(t,.70,1.0); w = an*.016; c.A.location.z += w*sin(t*75); c.A.rotation_euler = (.02*an*sin(t*61)-.03*fa,.02*an*sin(t*83),0); g.rotation_euler = (0,.05*an*sin(t*90),0); ZU.location = mix((.18,0,.72),(.34,.75,1.10),z); M.rotation_euler = (0,0,t*47*an); c.F.K.rotation_euler = (.22*(1-fa),0,.35*(1-fa)*sin(t*1.5))
        for i,o in enumerate(SG): o.scale = (1,1,1) if y0-.8*(i+.5) < Y-3.0 else (1,1,.07)
        for o,p,b,s_ in SC: r = (t/.75+p)%1; s = fa; o.location = (b*(.6+3.2*r),Y-2.7+6*r,.3+s_*(7.0*r-6.5*r*r)); o.rotation_euler = (9*r+p*6,7*r*b,p*9); o.scale = (max(.001,s*(1 if o.location.z > .05 else 0)),)*3
        for o,p in RA: r = (t/.7+p)%1; o.location = (-.60-.3*r,Y-1.1+2.2*r*fa,2.05+1.2*r); o.scale = (max(.001,an*(.10+.34*r)*(1-r)**.5),)*3
        q = e(t,ta-.2,ta+.5); k(mix((-2.2,-7.9,1.9),(-3.6,Y-7.6,4.9),q), mix((0,-.8,1.55),(.2,Y+1.2,1.15),q), 28, .03*sin(t*2)*q, .004+.016*fa, t)
    return u
def material_halm():
    from material import blattmat; return blattmat('halm_h',(.20,.38,.05))
def dosen(e=None, ort=(0,0,0)):
    g = gelenk('Dose',e,ort); zylinder((0,0,0),.085,.30,mat('dose_f',(.10,.85,.35),.18),g,bevel=.015); [zylinder((0,0,z),.075,.015,mat('chrom',(.5,.5,.52),.2),g) for z in (-.155,.155)]; netz([(-.045,-.088,.02),(.015,-.090,.11),(.0,-.090,.025),(.05,-.088,.025),(-.015,-.090,-.10),(.0,-.090,-.005)],[(0,1,2),(3,4,5),(0,2,5),(2,3,5)],mat('dunkel',DUNKEL,.15),g); return g
def dose():
    """Sultan kippt Dosen in den Tank, der BMW bekommt Herzklopfen und hüpft."""
    P = stadt_(((1,-12,10),(-1,-12,10))); b = Bmw('RÜD 56',False); D = DA['dose']; s1 = satz('dose',1); S = sultan(1.06); dz = dosen(); rn = random.Random(5); DL = [dosen() for _ in range(9)]; [(setattr(o,'location',(-rn.uniform(1.3,3.2),-rn.uniform(1.5,4.0),.09 if i%3 else .16)),setattr(o,'rotation_euler',(pi/2 if i%3 else 0,0,rn.uniform(0,6)))) for i,o in enumerate(DL)]; TR = [(kugel((0,0,0),(.022,.022,.05),leucht('saft',(.25,1,.35),2.5)),i/9) for i in range(9)]; kl = quader((1.10,1.62,.84),(.03,.26,.24),mat('dunkel',DUNKEL,.15),b.A,.03); dk = quader((1.20,1.42,.84),(.22,.03,.24),mat('lack_bmw',(.012,.008,.022),.10),b.A,.02); H_ = leucht('herz',(1,.03,.08),2.4)
    def herz(): g = gelenk('Herz'); [kugel((x*.11,0,.06),(.15,.10,.15),H_,g) for x in (-1,1)]; netz([(-.245,0,.02),(.245,0,.02),(0,0,-.30),(0,-.09,0),(0,.09,0)],[(0,2,3),(3,2,1),(0,4,2),(4,1,2)],H_,g); return g
    HE = [(herz(),i) for i in range(6)]; k = Kam(30)
    def u(t):
        P(t,0); f = max(0,t-s1+.1); an = e(t,s1-.15,s1+.25); ph = 2*pi*(2.2*f+1.1*f*f); puls = max(0,sin(ph))**3; hu = .34*an*abs(sin(ph/2)) if t > s1 else 0; b(0,0,t,0,pi,.05*an*sin(ph/2+1),.07*an*sin(ph/2),hu); b.A.scale = (1+.07*puls*an,1+.03*puls*an,1+.10*puls*an); b.glut_.scale = (1,1,1)
        S.ort(-2.35,-1.05,0,-.95); S.steh() if hasattr(S,'steh') else 0; ho = 1-e(t,s1-.35,s1-.1); S.arme[0].setze(armmix(((-.36,0,1.46),(-.62,-.24,1.14),(.24,-.50,1.24)),((-.36,0,1.46),(-.50,-.42,1.42),(-.20,-.78,1.36)),ho)); S.arme[1].setze(armmix(((.36,0,1.46),(.62,-.24,1.14),(-.24,-.44,1.15)),((.36,0,1.46),(.60,-.10,1.2),(.46,-.20,.98)),ho)); S.K.rotation_euler = (.14*ho-.14*(1-ho),0,.55*(1-ho)); bpy.context.view_layer.update(); p = S.w.matrix_world@Vector((-.16,-.86,1.42)); fl = e(t,s1-.35,s1-.05); dz.location = p if fl <= 0 else (p.x-1.2*fl,p.y-1.0*fl,p.z+.6*fl-1.7*fl*fl); dz.rotation_euler = (0,2.05*ho,.3+6*fl)
        for o,r0 in TR: r = (t*2.2+r0)%1; o.location = (p.x+.16+.42*r,p.y-.06-.12*r,p.z-.02-.52*r*r-.05*r); o.scale = (.03,.03,.07) if ho > .9 and t > .2 else (.001,)*3
        for o,i in HE: r = ((t-s1)*.9+i/6)%1; o.location = (-.9+1.8*((i*37)%6)/5,-.3+.3*i%2,1.3+1.9*r); v = an*min(1,r*6)*(1-r)**.3; o.scale = (max(.001,v*(1.5+.8*puls)),)*3; o.rotation_euler = (0,.25*sin(t*6+i),0)
        q = e(t,s1-.3,s1+.15); k(mix((-3.9,-6.3,1.75),(-3.3,-8.3,1.9),q), mix((-1.15,-1.0,1.25),(-.55,-.4,1.35),q), 29, .0, .004+.02*puls*an, t)
    return u
def rollfeld(luecke=True):
    """Flughafen: Flugzeug von vorn, rechts fehlt das Triebwerk."""
    stadt.licht(); quader((0,-20,-.1),(166,230,.2),foto('rollf','concrete_pavers',5.0,(.95,.93,.90),.4,1.25,.3),None,0); umland(70,False,8); luftdunst(); [quader((x,-20,.01),(.35,200,.01),farbe('gelb'),None,0) for x in (-4.5,)]; G = flieger(); G.location = (2.5,27,4.05); m = farbe('metall'); r = mat('reifen',(.02,.02,.024),.8)
    for x,y in ((0,-11),(-2.6,2),(2.6,2)): zylinder((x,y,-2.6),.16,1.9,m,G); [zylinder((x+s*.32,y,-3.55),.50,.30,r,G,(0,pi/2,0),.08) for s in (-1,1)]
    if luecke:
        for o in list(G.children):
            if abs(o.location.x-5.6) < .01: bpy.data.objects.remove(o)
        quader((5.6,-.6,-.75),(.16,1.6,.5),m,G,.03); [schlauch([(5.6+.15*i,-1.0,-.9),(5.5+.3*i,-1.2,-1.5),(5.35+.5*i,-1.1,-2.0-.2*i)],.05,farbe(f),G) for i,f in enumerate(('rot','gelb','blau'))]
    return G
def turbine_():
    G = rollfeld(); c = Corsa(); tg,F,fl = dachturbine(c); D = DA['turbine']; s1 = satz('turbine',1); k = Kam(28); FU = [(kugel((0,0,0),1,leucht('funke',(1,.55,.12),14)),i/16,random.Random(i).uniform(-1,1)) for i in range(16)]; AU_ = statist((1,.25,.02),(.42,.38,.34),dick=1.1,hose=(.80,.20,.02))
    def u(t):
        q = raus(t,0,.75); c(-.6,7.5*(1-q),t,9*(1-q),.10); F.rotation_euler = (0,3*t*t*6,0); fl(t,.0 if t < s1 else .35*e(t,s1,s1+.5)); c.F.K.rotation_euler = (-.05,0,-.15+.75*(e(t,s1-.3,s1)-e(t,s1+1.1,s1+1.4))); c.F.strähne.rotation_euler = (-.3*min(1,t/2)+.15*sin(t*30),0,0); AU_.ort(7.3,23.8,0,-.15); AU_.K.rotation_euler = (-.45,0,.25*sin(t*3)); [a.setze(((a.s*.42,0,1.16),(a.s*.72,-.10,1.50),(a.s*.30,-.10,2.0))) for a in AU_.arme]
        for o,p,b in FU: r = (t*1.7+p)%1; o.location = (8.1+.6*b*r,25.5-.3*r,2.6-2.4*r*r); o.scale = (.05*(1-r),)*3
        z = e(t,s1-.30,s1+.25); k(mix((-3.4,-9.4,1.7),(3.0,-3.0,1.9),z), mix((-.5,0,2.6),(7.5,24.5,3.0),z), 27+33*z, .0, .006, t)
    return u
def feuerkulisse():
    strasse(46,-165); A = autos(); parker(A,[(j,3.35,30-j*7.0,0) for j in range(7)]+[(j+2,-3.35,33-j*6.4,pi) for j in range(7)]); weg(A); c = Corsa(); g,F,fl = dachturbine(c); return c,lambda t: (c(-.2,-5.6,t,0),setattr(c.A,'rotation_euler',(.008*sin(t*71),.008*sin(t*83),0)),F.__setattr__('rotation_euler',(0,t*30,0)),fl(t,.5,2.4))
def los():
    """Start. Brille und Klorolle bleiben in der Luft stehen und kommen später nach."""
    P = stadt_(((1,-13,2),)); linie(); c = Corsa(); tg,F,fl = dachturbine(c); b = Bmw('RÜD 56'); D = DA['los']; s0,s1 = satz('los'),satz('los',1); tk = s0-.12; tz = s1+1.0; BR = brille_(); KR = gelenk('Rolle2'); zylinder((0,0,0),.13,.20,mat('haekel',(1,.35,.55),.9),KR); kugel((0,0,.12),(.12,.12,.10),mat('haekel',(1,.35,.55),.9),KR); GS = [quader((0,0,0),(.34,1,.02),glut('strasse_gl',(1,.25,.03),5),None,0) for _ in range(2)]; DR = [welle_ring() for _ in range(2)]; sp = Spur(n=60,hinten=2.0); rn = random.Random(2); PA = [(quader((0,0,0),(.22,.30,.008),mat('papier',(.90,.88,.82),.9),None,0),rn.uniform(-3,3),rn.uniform(-3,5),rn.uniform(.5,1.5)) for _ in range(18)]; k = Kam(27); yc = lambda t: 0 if t < tk else -60*(t-tk)-260*(t-tk)**2
    def u(t):
        Y = max(-400,yc(t)); P(min(t,tk),0); d = t-tk; an = e(t,.1,tk); c(1.15,Y,t,0 if d < 0 else 60); c.A.location.z += .02*an*sin(t*80)*(d < 0); c.A.rotation_euler = (.05*an if d < 0 else -.06,.012*sin(t*70)*an,0); F.rotation_euler = (0,9*t*t,0); fl(t,.15+.5*an if d < 0 else 1.6,2.4 if d < 0 else 5); c.F.K.rotation_euler = (0,0,-.35*(1-e(t,tk-.5,tk-.2))); b(-1.15,0,t,0); b.F.K.rotation_euler = (-.10,0,.30-.75*e(t,tk+.10,tk+.30)+.6*e(t,tz,tz+.2))
        sp(t,lambda q: max(-60,yc(q)) if q > tk-.9 else 300,1.15,40,1 if 0 < d < 1.1 else .0); L = min(160,max(.01,-yc(t))) if d > 0 else .01; [(setattr(o,'location',(1.15+x*.93,1.4-L/2,.03)),setattr(o,'scale',(max(.001,1-.55*e(d,.6,1.8)) if d > 0 else .001,L,1))) for o,x in zip(GS,(-1,1))]; [druck(o,t,tk+.05*i,(1.15,.5-1.0*i,1.4),3.6,.4,(pi/2,0,0)) for i,o in enumerate(DR)]
        for o,x,y,h in PA: r = max(0,min(1,d/1.9)); o.location = (x,y-3.0*r,.04+h*(7*r-6.6*r*r)) if 0 < r < 1 else (0,0,-9); o.rotation_euler = (8*r*h,5*r,x*r*3)
        z = max(0,t-tz); zy = -40*z*z-90*z**3; ze = e(t,tk+.02,tk+.10); w = .05*sin((t-tk)*3); BR.location = (1.52,.0+zy,1.92+w) if d > 0 else (0,0,-9); BR.rotation_euler = (.10*sin(t*4),.06*sin(t*3),.0); KR.location = (.80,1.5+zy*.9,1.5+.05*sin(t*3.6)) if d > 0 else (0,0,-9); BR.scale = (1.0,)*3; KR.scale = (1.3,)*3
        q = e(t,tk+.25,tk+.9); k(mix((3.7,-7.9,1.6),(2.45,-3.9,1.75),q), mix((.25,0,2.0),(.35,.3,1.65),q), 26+4*q, .0, .004+.012*an*(d < 0)+(.11*math.exp(-d*5) if d >= 0 else 0), t)
    return u
def rennen():
    """Kopf an Kopf, hinter beiden rollt sich die Straße samt Mittelstreifen auf."""
    P = stadt_(); c = Corsa(); tg,F,fl = dachturbine(c); b = Bmw('RÜD 56'); D = DA['rennen']; v = 38; y = lambda t: 30-v*t; yb = lambda t: y(t)+1.0-2.2*e(t,.9,1.8)+2.6*e(t,2.4,3.2); s1,s2 = Spur(),Spur((.62,.45,.78),(.45,.10,1.0)); W = gelenk('Walze'); W.rotation_mode = 'XYZ'; as_ = foto('walze_as','worn_asphalt',3.0,(.9,.9,.95),.6,1.0,.3); R_ = 3.1; zylinder((0,0,0),R_,11.0,as_,W,(0,pi/2,0),.0); [quader((0,(R_+.02)*cos(a),(R_+.02)*sin(a)),(.18,.06,1.3),farbe('strich'),W,0,(a,0,0)) for a in [2*pi*i/6 for i in range(6)]]; sg = mat('dunkel',DUNKEL,.15)
    for s in (-1,1): [ring((s*5.52,0,0),r,.10,sg if i%2 else farbe('strich'),W,(0,pi/2,0)) for i,r in enumerate((.5,1.0,1.5,2.0,2.5,3.0))]
    er = quader((0,0,0),(11.0,160,.03),mat('erdreich',(.16,.08,.035),.95),None,0); rn = random.Random(6); BR_ = [(quader((0,0,0),(rn.uniform(.2,.6),rn.uniform(.2,.5),.12),as_,None,.01),rn.random(),rn.uniform(-1,1),rn.uniform(.5,1.2)) for _ in range(34)]; ST = Spur((.50,.38,.28),n=50,funken=0,hinten=0); k = Kam(25)
    def u(t):
        Y = y(t); P(t,Y); c(1.20,Y,t,v,.02*sin(t*5)); b(-1.20,yb(t),t,v,.02*sin(t*6+1)); F.rotation_euler = (0,t*60,0); fl(t,1,4.2); s1(t,y,1.2,v); s2(t,yb,-1.2,v); w = Y+14.5-2.5*e(t,0,D); W.location = (0,w,R_*.96); W.rotation_euler = (v*t/R_,0,0); er.location = (0,w+80,.03); ST(t,lambda q: y(q)+13.0,0,v,1,4.5); [setattr(o,'scale',(.001,)*3) for L in ST.G for o in L]
        for o,p,x,h in BR_: r = (t/.9+p)%1; o.location = (5.0*x,w-2.5+5*r,1.0+h*(9*r-8.5*r*r)); o.rotation_euler = (9*r+p*5,6*r,4*r)
        c.F.K.rotation_euler = (.06,0,-.3); b.F.K.rotation_euler = (-.1,0,.45*(e(t,1.2,1.5)-e(t,2.2,2.5))); c.F.strähne.rotation_euler = (.4+.2*sin(t*47),0,0); ti = 1.40; [setattr(o,'hide_render',t < ti) for o in c.BS]; z = c.innen(t < ti,(-.50,-1.05,-.30),(-.27,1.0,-.42))
        if t < ti: c.F.K.rotation_euler = (-.05,0,-.35-.25*e(t,.7,.9)); k(z[0],z[1],18,.03*sin(t*3),.016,t)
        else: k((.35*sin(t*1.7),Y-9.0,2.15), (.0,Y+3,2.25), 23, .05*sin(t*2.3), .022, t)
    return u
def gestern():
    """Zwei Rüdigers an derselben Ampel der Zeit: der rußige von heute und der ahnungslose von gestern."""
    P = stadt_(); linie(); c = Corsa(); tg,F,fl = dachturbine(c); a = Corsa(); U_ = eieruhr(a.A,(-.40,-.05,1.86),.95); D = DA['gestern']; s1 = satz('gestern',1); sp = Spur(); ru = mat('russ',(.02,.018,.016),.95); [kugel(p,r,ru,c.F.K) for p,r in (((-.20,-.33,-.14),(.10,.04,.07)),((.26,-.31,.16),(.09,.05,.06)),((.05,-.38,.24),(.10,.03,.05)))]; [quader(p,g,ru,c.A,.03) for p,g in (((.4,-1.6,1.06),(.5,.6,.03)),((-.5,-1.2,1.12),(.4,.5,.03)))]; RA = [(kugel((0,0,0),1,dunst('rauch_d',(.20,.19,.19),.5)),i/14,random.Random(i).uniform(-1,1)) for i in range(14)]; tb = .55; y = lambda t: 24*(1-raus(t,0,tb)); k = Kam(28)
    def u(t):
        q = raus(t,0,tb); P(t,y(t)); c(1.25,y(t),t,40*(1-q),0,-.10*math.exp(-max(0,t-tb)*6)*cos(max(0,t-tb)*16)*(t > tb-.2)); sp(t,y,1.25,30,1-e(t,tb-.1,tb+.3)); fl(t,.9*(1-e(t,tb-.2,tb))); F.rotation_euler = (0,20*q+4*t,0); a(-1.25,-.10-.02*t*t,t,.1); U_.rotation_euler = (0,0,-2*t)
        bl = e(t,tb+.25,tb+.55); nk = e(t,s1+.2,s1+.5); c.F.K.rotation_euler = (.05,.10*sin(t*9)*nk*(t < s1+1.5),-.85*bl+.75*e(t,s1+1.3,s1+1.6)); a.F.K.rotation_euler = (0,0,.85*e(t,tb+.05,tb+.3)); c.F.strähne.rotation_euler = (-.2,.8,0)
        for o,p,x in RA: r = (t*.7+p)%1; o.location = (1.25+x*.4,1.2+.5*r,3.0+2.0*r); o.scale = (.15+.55*r*(1-r)*2,)*3
        k(mix((0,-9.2,2.1),(0,-6.9,1.95),e(t,.3,D)), (0,0,1.55), 27, .0, .004+stoss(t,tb-.1,.05), t)
    return u
def pointe():
    """Der Blitzer spuckt den Strafzettel aus, Schwenk auf Sultans Kennzeichen."""
    P = stadt_(((1,-9,6),(-1,-9,6))); c = Corsa(); tg,F,fl = dachturbine(c); b = Bmw('RÜD 56'); D = DA['pointe']; s0,s1 = satz('pointe'),satz('pointe',1); B_ = gelenk('Blitzer',None,(-3.1,-.6,0)); zylinder((0,0,1.0),.08,2.0,mat('mast',(.05,.055,.07),.4),B_); K = gelenk('BK',B_,(0,0,2.45)); quader((0,0,0),(.70,.60,1.05),mat('blitzkasten',(.95,.30,.04),.35),K,.07); [kugel((0,-.30,o),(.17,.06,.17),mat('linse',(.02,.05,.08),.05) if o < 0 else leucht('blitzlicht',(1,.97,.9),30),K) for o in (.24,-.16)]; quader((.35,0,-.38),(.05,.44,.06),mat('dunkel',DUNKEL,.15),K,0)
    ZT = [gelenk('Zettel%d'%i) for i in range(16)]; w = mat('papier',(.90,.88,.82),.9); [(quader((0,0,0),(.24,.40,.012),w,g,0),quader((-.02,0,.010),(.05,.28,.004),farbe('rot' if i%4 == 0 else 'grau'),g,0)) for i,g in enumerate(ZT)]; te = .45; tx = quader((0,0,0),(1.25,.02,.34),w,None,.01); tt = schrift('BUSSGELD 9.800 €',(0,-.014,-.04),.135,farbe('rot'),tx); LI_ = flaeche((-2.4,-5,3.0),(-1.3,0,2),0,1,(1,.98,.92)); k = Kam(28)
    weg_ = lambda s: mix(mix((-2.70,-.6,2.07),(-1.95,-.35,2.35),min(1,s*2.2)),(-1.30,-.75-1.6*max(0,s-.45),2.10-1.15*max(0,s-.45)*1.3),max(0,min(1,(s-.3)*1.4)))
    def u(t):
        P(t,0); c(-1.25,0,t,0,.05); b(1.30,-.5,t,0,-.12); fl(t,0); b.haltung(e(t,.3,.6)); b.F.K.rotation_euler = (-.16,0,-.15+.45*e(t,s0+.4,s0+.8)-.35*e(t,s1,s1+.3)); LI_.data.energy = 2600*math.exp(-((t-.18)/.05)**2); K.rotation_euler = (.12*math.exp(-max(0,t-te)*2)*sin(t*40)*(t > te),0,.35)
        q = e(t,te,s0+1.2)
        for i,g in enumerate(ZT): s = q*1.08-.062*i; p = weg_(max(0,s)); p2 = weg_(max(0,s)+.03); d = Vector(p2)-Vector(p); g.location = Vector(p)+Vector((0,0,.03*sin(i*1.7+t*5))); g.rotation_euler = d.to_track_quat('Y','Z').to_euler() if d.length > 1e-6 else (0,0,0); g.scale = (1,1,1) if s > 0 else (.001,)*3
        h = raus(t,s0+.7,s0+.95); tx.location = mix((-1.3,-1.9,1.5),(-1.25,-2.45,1.42),h); tx.scale = (max(.001,h),)*3; tx.rotation_euler = (-.15,.04*sin(t*6),.05); c.F.K.rotation_euler = (.45*e(t,s0+.6,s0+.9)*(1-e(t,s1+.5,s1+.8)),0,-.3*(1-e(t,s0+.4,s0+.7))+.85*e(t,s1+.5,s1+.8))
        z = e(t,s1-.30,s1+.20); k(mix((-.5,-9.4,1.95),(1.15,-7.1,.95),z), mix((-.35,0,1.75),(1.35,-1.6,1.05),z), 27+3*z, .03*z, .003+stoss(t,.18,.03)+stoss(t,s1+.2,.02), t)
    return u
BAU = {'test':test,'sultan':auftritt,'knopf':nahe('knopf',(1.0,-4.6,0),.05,0,lambda: (stadt_(((-1,-8,6),)),linie(),Corsa(fahrer=False)(-1.3,.2,0,0,.25))),'maeher':maeher,'dose':dose,'turbine':turbine_,'ham2':ham_innen(lambda: satz('ham2'),feuerkulisse),'los':los,'rennen':rennen,'erde':erde_,'gestern':gestern,'pointe':pointe,'ham3':ham3}
SCHNITTE = [(n,a,b,BAU[n]) for n,a,b in PLAN['schnitt']]
if __name__ == '__main__': werkzeug.haupt(SCHNITTE)
