"""Gemeinsames für alle Folgen ab 2: Auftragszettel, Catchphrase-Zoom, Schluss, Figuren und Kulissen."""
from werkzeug import *
TAKT = .47263
OCKER, GRUEN = (.85,.62,.20), (.12,.30,.045)
def plan(L):
    """[(Name, Takte, Baufunktion)] -> Schnittliste in Sekunden."""
    b, o = 0, []
    for n, d, f in L: o.append((n, T(b), T(b+d), f)); b += d
    return o
def boden(farbe=GRUEN, name='rasen', gross=300, z=0): bpy.ops.mesh.primitive_plane_add(size=gross, location=(0,0,z)); return fertig(bpy.context.object, mat(name, farbe, .95, 'gras'))
def tag(): welt((.85,.90,.95),1.1,(.06,.34,.85)); sonne((.8,-.2,-.6))
def nacht(staerke=.55): welt((.10,.13,.26),staerke,(.01,.02,.07)); sonne((.7,.35,.6),.9,(.55,.70,1)); sterne(700,120)
def hand(e, x=-.70, z=-.34):
    h = mat('haut_g',(.88,.56,.42),.42,sss=.1); kugel((x,-.03,z), (.17,.15,.17), h, e); kugel((x+.2,-.06,z+.12), (.13,.06,.06), h, e); schlauch([(x-.1,.02,z-.08),(x-.7,.2,z-.88),(x-1.0,.3,z-1.8)], .2, mat('kittel',AUBERGINE,.8), e)
def auftrag(text, groesse=.27, extra=None, kulisse=None, takte=6):
    """Zettel knallt in die Kamera, danach trabt Rüdiger los."""
    weg = takte*TAKT-.78
    def bau():
        kulisse() if kulisse else (vorgarten(), licht_tag(), taube((1.55,.95,.91),-.5)); R = ruediger(0,.1); Z = zettel(text, groesse); hand(Z); k = Kam(38,2.0); x = extra() if extra else None
        def u(t):
            q = raus(t,.0,.28); w = rein(t,weg-.3,weg+.05); Z.location = mix(mix((.4,-2.4,-1.2),(.03,-2.55,1.46),q),(-1.6,-2.5,-.6),w); Z.rotation_euler = (0,.5*(1-q)-.05+.035*sin(t*9)*math.exp(-t)-.8*w,0)
            if t < weg: R.ort(0,.1,.04,0); R.steh(); R.K.rotation_euler = (.15*e(t,.3,.6),0,.15*sin(t*3))
            else: f = t-weg; R.ort(.3*f+2.6*f*f,.1-.4*f,.04,1.1); R.trab(f,4.6,.22)
            if x: x(t)
            k((0,-5.75+.5*e(t,.3,2),1.45), (.06,0,1.42), 38, .03*sin(t*2), stoss(t,.26,.09), t, (0,-2.6+2.6*e(t,weg-.25,weg+.05),1.5))
        return u
    return bau
def zoom(knoepfe, kulisse=None):
    """Signature-Satz: Zoom in drei Rucken auf Rüdigers Gesicht."""
    def bau():
        if kulisse: kulisse()
        else: vorgarten(); licht_tag()
        R = ruediger(knoepfe,.2+knoepfe*.12,brauen=.1); flaeche((1.6,-3,2.6),(0,0,1.8),45,1.2,(1,.86,.7)); k = Kam(44,1.6)
        def u(t):
            q = raus(t,.10,.20)*.33+raus(t,.42,.52)*.30+raus(t,.78,.90)*.9; R.K.rotation_euler = (-.04+.10*raus(t,.78,.9),.05*sin(t*5),.03); R.strähne.rotation_euler = (0,.35*sin(t*30)*math.exp(-abs(t-.85)*6),0); k((-.10*q,-2.7+.50*q,1.76+.06*q), (0,0,1.86+.05*q), 42+7*q, .04*(-1)**int(t/.35)*(1-q*.4), stoss(t,.80,.03), t, (0,-.45,1.9))
        return u
    return bau
def schluss(text, groesse=.27, takte=11):
    """Neuer Zettel fällt herunter, Rüdiger schaut hoch und trabt auf die Kamera zu."""
    a = takte*TAKT-2.0
    def bau():
        vorgarten(); licht_tag(); R = ruediger(0,.2); taube((1.15,.95,.91),-.5); Z = zettel(text, groesse); k = Kam(36,2.2)
        def u(t):
            q = e(t,0,1.3); w = 1-q; Z.location = (.9*sin(t*4.6)*w+.02,-.8-2.45*q,4.6-3.15*q); Z.rotation_euler = (.35*w*sin(t*5),.45*sin(t*4.6+1)*w-.04,.25*w); R.ort(-.2,.2,.04,.1); R.steh(); R.K.rotation_euler = (-.55*w+.05,0,.1*sin(t*4))
            if t > a:
                f = rein(t,a,a+.3); Z.location = (.02+1.2*f,-3.25,1.45-4.2*f); Z.rotation_euler = (0,-1.2*f,0); g = max(0,t-a-.2); R.ort(-.2+.1*g,.2-1.0*g-1.9*g*g,.04,0); R.trab(t,5,.26)
            k((0,-5.7,1.6), (.03,0,1.5+.5*w), 36, 0, stoss(t,1.3,.05)+.01*(t>a+.2), t, (0,-3.2+3*(t<.5)+3*(t>a+.2),1.5))
        return u
    return bau
def gisela(brille=False):
    G = statist(AUBERGINE,(.62,.62,.66),haarform='bob',dick=1.28,groesse=.88,laecheln=0); hr = mat('hr'+str((.62,.62,.66)),(.62,.62,.66),.7); kugel((0,.18,.50),(.21,.20,.18),hr,G.K); zylinder((.0,.16,.56),.018,.62,mat('knopf',ORANGE,.22),G.K,(0,1.15,0))
    if brille:
        d = mat('sonnenbrille',(.01,.01,.012),.06); [quader((s*.16,-.425,.07),(.25,.05,.17),d,G.K,.03) for s in (-1,1)]; quader((0,-.43,.10),(.12,.03,.03),d,G.K,.01)
    return G
def sitzen(F, w=-1.25):
    for b in F.beine: b.rotation_euler[0] = w
def baeume(L, e=None):
    for i,(x,y,s) in enumerate(L):
        zylinder((x,y,.7*s),.13*s,1.5*s,mat('stamm',(.13,.055,.03),.9),e); [kugel((x+dx*s,y,(1.9+dz)*s),(.75*s,.75*s,.7*s),mat('laub%d'%(i%2),((.10,.26,.05),(.16,.34,.05))[i%2],.9),e) for dx,dz in ((-.35,0),(.35,.05),(0,.5))]
def staub(n=26, farbe=(.62,.55,.47), seed=2):
    random.seed(seed); m = mat('staub'+str(farbe),farbe,1); return [(kugel((0,0,0),(1,1,1),m),random.random(),random.uniform(-1,1),random.uniform(.12,.4)) for _ in range(n)]
def buerste(e, n, m, r=.62, h=3.2):
    """Viele Borsten als ein einziges Netz (einzelne Objekte machen den Aufbau sehr langsam)."""
    v, f = [], []
    for _ in range(n):
        w, z = random.uniform(0,2*pi), random.uniform(.15,h); c, s, d, k = cos(w), sin(w), .05, len(v)
        for q, dz in ((.08,0),(r,-.18)): v += [(c*q-s*a, s*q+c*a, z+dz+b) for a, b in ((-d,-d),(d,-d),(d,d),(-d,d))]
        f += [(k+i,k+(i+1)%4,k+4+(i+1)%4,k+4+i) for i in range(4)]+[(k+4,k+5,k+6,k+7)]
    return netz(v, f, m, e)
