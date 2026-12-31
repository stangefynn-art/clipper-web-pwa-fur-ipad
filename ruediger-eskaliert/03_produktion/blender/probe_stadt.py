"""Probeszene: Rüdiger rast mit der Tonne durch die Innenstadt, 8,25 s, drei Einstellungen."""
from stadt import *
import werkzeug; werkzeug.NEU = True
V = 13.0   # Tempo in m/s
class Lauf:
    """Rüdiger schiebt die gekippte Tonne nach -y. Staub, Papier und Funken bleiben an der Straße stehen."""
    def __init__(s, x=1.3, antenne=.35):
        s.x = x; s.R = ruediger(2,antenne); s.R.knie_an(); s.A = gelenk('Achse'); B = tonne(); B.parent = s.A; B.location = (0,-.27,-.13); s.S = staub(46,(.66,.60,.54),7); [o[0].data.materials.__setitem__(0,dunst('staubwolke',(.80,.72,.62),.55)) for o in s.S]; random.seed(3); w = mat('papier',(.90,.88,.82),.9)
        s.P = [(quader((0,0,0),(.24,.32,.008),w,None,0),random.random(),random.uniform(-1,1),random.uniform(.6,1.5)) for _ in range(12)]; s.F = [(kugel((0,0,0),1,leucht('funke',(1,.55,.12),14)),random.random(),random.uniform(-1,1)) for _ in range(16)]
    def __call__(s, t, y):
        """y: Funktion Zeit -> Ort der Achse."""
        x, Y = s.x+.16*sin(t*2.1), y(t); hop = .05*abs(sin(t*17)); s.A.location = (x,Y,.13+hop); s.A.rotation_euler = (-.42+.05*sin(t*15),.05*sin(t*11),.05*sin(t*2.1+1.5)); s.R.ort(x,Y+1.13,0,0); s.R.renn(t,3.1,.26,griff=(-.60,1.0+hop)); s.R.strähne.rotation_euler = (.6+.2*sin(t*30),0,0)
        def spur(L, dauer, f):
            for i,q in enumerate(L):
                n = len(L); k = math.floor(t/dauer*1.0-q[1]); t0 = (k+q[1])*dauer; f(q,(t-t0)/dauer,t0,y(t0))
        def st(q,r,t0,Y0): g = q[3]*(.5+1.7*r)*(1-r)**.5*1.7; q[0].location = (x+q[2]*.35*(1+r),Y0+.7,.10+.55*r*q[3]*2); q[0].scale = (max(.001,g),)*3
        def pa(q,r,t0,Y0): d = r*1.1; q[0].location = (x+q[2]*(.2+1.6*r),Y0+.2-3.5*r*(1-r),1.35+q[3]*(2.6*d-2.3*d*d)); q[0].rotation_euler = (7*r*q[3]+q[2],5*r,9*r*q[2]); q[0].scale = (1,1,1) if q[0].location.z > .05 else (.001,)*3
        def fu(q,r,t0,Y0): q[0].location = (x+q[2]*(.3+.5*r),Y0-1.5*r,.06+1.6*r*(1-r)*abs(q[2])); q[0].scale = (max(.001,.032*(1-r)),)*3
        spur(s.S,.75,st); spur(s.P,1.1,pa); spur(s.F,.28,fu)
def passanten(L, stand):
    """stand: (Figur, x, y, Drehung, Lauf). Laufende gehen in Blickrichtung, alle drehen den Kopf nach Rüdiger."""
    F = [(klon(L[i]),x,y,d,v) for i,x,y,d,v in stand]; [g.w.__setattr__('location',(0,60,-9)) for g in L]
    def u(t, Yr):
        for i,(f,x,y,d,v) in enumerate(F):
            f.ort(x+sin(d)*v*t,y-cos(d)*v*t,.12,d); geh(f,t+i*.37,1.5) if v else None; w = math.atan2(1.3-x,-(Yr-f.w.location.y))-0; dw = (w-d+pi)%(2*pi)-pi; f.K.rotation_euler[2] = max(-1.25,min(1.25,dw)) if abs(Yr-f.w.location.y) < 11 else 0
    return u
def parker(A, L):
    for i,x,y,d in L: c,_ = kopie(A[i%6]); c.location = (x,y,0); c.rotation_euler[2] = d
def weg(A): [setattr(a,'location',(0,90,-9)) for a in A]
random.seed(21); GEHER = [(random.randrange(6),s*random.uniform(5.7,6.7),y+random.uniform(-1,1),random.choice((0,pi)),random.choice((0,.9,1.1))) for s in (-1,1) for y in range(-94,40,5)]
def vorn():
    """Kamera fährt rückwärts vor ihm her: Die ganze Straße liegt hinter ihm."""
    strasse(); A = autos(); parker(A,[(j,3.35,30-j*7.0,0) for j in range(12) if j not in (5,)]+[(j+2,-3.35,33-j*6.4,pi) for j in range(12)]); g,_ = kopie(A[4]); h,_ = kopie(A[1]); weg(A); P = passanten(leute(),GEHER); L = Lauf(.95); k = Kam(28); y = lambda t: 14-V*t
    def u(t):
        L(t,y); P(t,y(t)); g.location = (-1.55,-16+7.5*t,0); g.rotation_euler[2] = pi; h.location = (-1.5,34-1*t,0); h.rotation_euler[2] = pi; Y = y(t); z = 1.15+.9*e(t,0,2.9)
        k((.1-.9*e(t,0,2.9)+.12*sin(t*3),Y-5.0+.7*e(t,.2,2.6),z), (.72,Y+.8,1.52), 25, .045*sin(t*2.2), .014, t)
    return u
def seite():
    """Mitfahrt von der Seite, vorbei an Läden, bis der Blitzer auslöst."""
    strasse(); A = autos(); parker(A,[(j,3.35,14-j*7.4,0) for j in range(10) if j != 7]); weg(A); P = passanten(leute(),GEHER); L = Lauf(.7); k = Kam(28); y = lambda t: 4-V*t
    B = gelenk('Blitzer',None,(RAND-.35,-41.5,0)); zylinder((0,0,.8),.08,1.6,mat('mast',(.05,.055,.07),.4),B); quader((0,0,1.95),(.62,.62,.98),mat('blitzkasten',(.95,.30,.04),.35),B,.07); [kugel((-.10,.30,1.95+o),(.15,.06,.15),mat('linse',(.02,.05,.08),.05),B) for o in (.22,-.16)]; zylinder((RAND+.5,-33,1.5),.035,3.0,mat('mast',(.05,.055,.07),.4)); zylinder((RAND+.5,-32.95,2.8),.42,.03,mat('s_rot',(.62,.05,.04),.4),None,(pi/2,0,0)); zylinder((RAND+.5,-32.93,2.8),.33,.03,mat('s_weiss',(.86,.84,.80),.6),None,(pi/2,0,0)); schrift('30',(RAND+.5,-32.90,2.8),.40,mat('schwarz',(.01,.01,.012),.6),None,(pi/2,0,pi)); f = bpy.data.lights.new('Blitz','POINT'); f.shadow_soft_size = .4; F = bpy.data.objects.new('Blitz',f); bpy.context.scene.collection.objects.link(F); F.location = (RAND-.8,-41.0,2.0)
    def u(t):
        L(t,y); Y = y(t); P(t,Y); q = t-2.96; f.energy = 26000*max(0,1-abs(q)*9) if q > -.03 else 0; L.R.K.rotation_euler[2] += -.55*e(t,1.0,1.25)+.55*e(t,1.9,2.1)
        k((-4.5+1.1*e(t,.3,3.2),Y-.6-1.6*e(t,0,3.4),1.35+.35*sin(t*1.5)), (1.0,Y+.42,1.42), 24, .05*sin(t*2), .014, t)
    return u
def cafe():
    """Stehende Kamera am Café: Er schießt hinter zwei Gästen vorbei, der Windstoß nimmt alles mit."""
    strasse(); [o.location.__setattr__('z',-60) for o in list(bpy.context.scene.objects) if not o.parent and 4.2 < o.location.x < 5.0 and abs(o.location.y) < 2.6]   # Laterne vor dem Tisch weg
    A = autos(); parker(A,[(j,3.35,20-j*7,0) for j in (0,1,4,5,6,7)]); weg(A); P0 = leute(); D = statist((.45,.10,.30),(.80,.78,.74),haarform='bob',dick=1.05); H = statist((.10,.24,.42),(.30,.16,.08),dick=1.1); P = passanten(P0,[g for g in GEHER if not (g[1] > 0 and -4 < g[2] < 4)]); X = 5.15
    holz_, me = farbe('holz'), farbe('metall'); zylinder((X,0,.86),.46,.05,farbe('weiss'),None,(0,0,0),.02); zylinder((X,0,.48),.04,.74,me); zylinder((X,0,.14),.26,.04,me); T_ = [zylinder((X+dx,dy,.94),.07,.11,farbe('orange'),None,(0,0,0),.02) for dx,dy in ((-.16,.18),(-.14,-.2))]; quader((X-.05,.0,.90),(.2,.2,.02),farbe('creme'),None,.008)
    for y in (1.0,-1.0): zylinder((X,y,.56),.27,.05,holz_); [zylinder((X+a*.18,y+b*.18,.33),.02,.44,me) for a in (-1,1) for b in (-1,1)]
    D.ort(X,1.0,.10,0); H.ort(X,-1.0,.10,pi); sitzen(D,-1.35); sitzen(H,-1.35); Z = gelenk('Zeitung'); [quader((o*.21,0,0),(.42,.012,.56),farbe('weiss'),Z,0,(0,0,-o*.16)) for o in (-1,1)]; [quader((o*.21,-.0,.16-.08*j),(.32,.03,.025),farbe('grau'),Z,0,(0,0,-o*.16)) for o in (-1,1) for j in range(5)]
    HU = gelenk('Hut'); zylinder((0,0,0),.52,.04,farbe('gelb'),HU,(0,0,0),.015); zylinder((0,0,.17),.33,.32,farbe('gelb'),HU,(0,0,0),.08); zylinder((0,0,.07),.345,.08,farbe('rot'),HU); SV = [quader((0,0,0),(.24,.24,.006),farbe('creme'),None,0) for _ in range(7)]; TA = [taube((X-1.9-.35*i,-1.4+.6*i,.0),.4*i) for i in range(4)]; L = Lauf(1.7); k = Kam(32,None); y = lambda t: 10.4-14*t
    [a.setze(((a.s*.36,0,1.16),(a.s*.50,-.22,.95),(a.s*.36,-.50,1.10))) for a in H.arme]; D.arme[0].setze(((-.38,0,1.16),(-.52,-.15,.92),(-.34,-.46,.82)))
    def u(t):
        L(t,y); P(t,y(t)); w = max(0,t-.74); i = e(t,.72,.95); s_ = e((t)%9,.1,.4)-e(t,.62,.75); D.arme[1].setze(mix_arm(((.38,0,1.16),(.54,-.16,.92),(.30,-.48,.90)),((.38,0,1.16),(.52,-.26,1.10),(.12,-.46,1.42)),s_ if t < .8 else e(t,1.35,1.6)))
        T_[0].location = (X-.0,1.0-.55-.02,.94) if False else (X+(-.16),.18,.94)
        Z.location = (X+.0+1.0*w*w,-.42-7.5*w-3*w*w,1.32+2.2*w-1.2*w*w); Z.rotation_euler = (2*w,7*w,pi+3*w); HU.location = (X+.5*w,1.0-6.5*w,2.22+4.2*w-1.6*w*w) ; HU.rotation_euler = (9*w,2*w,4*w)
        for j,q in enumerate(SV): r = max(0,w-.02*j); q.location = (X+.06*j-.15+(.6-.25*j)*r,-.05*j-(3.4+.8*j)*r,.90+(1.6+.35*j)*r-1.5*r*r+(.0 if r else -.0)); q.rotation_euler = (8*r+j,5*r*j*.4,6*r)
        for j,q in enumerate(TA): r = max(0,t-.42-.05*j); q.location = (X-2.0-.45*j+(.6-.5*j)*r,-1.6+.7*j-2.4*r,.0+(3.4+.4*j)*r*r+1.3*r); q.rotation_euler = (-.5*min(1,r*4),.3*sin(t*40+j),.4*j)
        for f_,v in ((D,-1),(H,1)): b = sin(max(0,w)*20)*math.exp(-5*w) if w else 0; f_.w.rotation_euler[0] = -.0+.10*b; f_.K.rotation_euler = (.10*b,0,v*(1.0*e(t,.95,1.12)-1.0*e(t,1.5,1.75)))
        k((-3.6+.15*t,-1.9+.2*t,1.40), (4.6,.25-.35*e(t,.6,1.1),1.62), 33, .012, .05*math.exp(-6*w) if w else 0, t)
    return u
def mix_arm(a, b, q): return armmix(a, b, q)
SCHNITTE = [('vorn',0,2.9,vorn),('seite',2.9,6.25,seite),('cafe',6.25,8.25,cafe)]
if __name__ == '__main__': haupt(SCHNITTE)
