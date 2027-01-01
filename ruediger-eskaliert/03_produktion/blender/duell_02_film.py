"""Duell 2: Wer ist zuerst auf Mallorca? Aufruf wie folge_01_film.py. Schnittplan: ton/plan_duell_02.json"""
import os; os.environ['RUEDI_PLAN'] = 'plan_duell_02.json'
from folge_01_film import *
from wagen import *
def sofa_(e, f=(.62,.16,.06)):
    m = mat('sofa_g',f,.8); quader((0,0,.28),(1.9,.80,.34),m,e,.08); quader((0,.34,.62),(1.9,.24,.62),m,e,.09); [quader((s*.86,0,.48),(.24,.80,.42),m,e,.09) for s in (-1,1)]
def zwerg(e, ort=(0,0,0), s=1):
    g = gelenk('Zwerg',e,ort); g.scale = (s,)*3; kugel((0,0,.22),(.16,.14,.22),farbe('blau'),g); kugel((0,0,.47),(.13,.12,.13),mat('haut_z',(.80,.48,.34),.5),g); kugel((0,-.06,.38),(.12,.10,.15),farbe('weiss'),g); v = [(.15*cos(a),.15*sin(a),.52) for a in [2*pi*i/12 for i in range(12)]]+[(0,.05,.95)]; netz(v,[(i,(i+1)%12,12) for i in range(12)],farbe('rot'),g); kugel((0,-.13,.47),(.04,.05,.04),mat('haut_z',(.80,.48,.34),.5),g); return g
def flamingo(e, ort=(0,0,0), s=1):
    g = gelenk('Flamingo',e,ort); g.scale = (s,)*3; p = mat('flamingo',(1,.22,.38),.25); ring((0,0,0),.55,.20,p,g,(0,0,0)); schlauch([(0,-.52,.1),(0,-.72,.55),(0,-.58,.95),(0,-.72,1.1)],[.13,.10,.09,.12],p,g); schlauch([(0,-.78,1.10),(0,-.95,1.05),(0,-1.0,.92)],[.07,.06,.02],mat('dunkel',DUNKEL,.15),g); return g
class Gepaeck:
    """Vier Meter Urlaub auf dem Dach. g(t, schwank) lässt den Turm schaukeln."""
    def __init__(s, c):
        s.L = []; z = 0; d = mat('chrom',(.5,.5,.52),.2); [quader((x,.48,2.17),(.05,1.5,.05),d,c.A,.01) for x in (-.62,.62)]; B_ = gelenk('GB',c.A,(0,.50,2.20)); s.B = B_
        def lage(h):
            nonlocal z; g = gelenk('GL',B_,(0,0,z)); s.L.append((g,z)); z += h; return g
        g = lage(.42); quader((0,0,.20),(1.7,1.0,.40),farbe('tuerkis'),g,.07); [quader((x,0,.20),(.08,1.03,.42),farbe('holz'),g,.01) for x in (-.5,.5)]; g = lage(.34); quader((-.1,0,.16),(1.4,.9,.32),farbe('orange'),g,.06); quader((.1,-.47,.16),(.24,.05,.07),d,g,.02); g = lage(.95); sofa_(g); g = lage(1.25); quader((-.42,0,.62),(.72,.70,1.24),farbe('weiss'),g,.05); quader((-.70,-.37,.75),(.05,.05,.40),d,g,.01); quader((-.42,-.355,.40),(.70,.01,.02),d,g,0); quader((.46,.05,.30),(.80,.62,.60),mat('koffer_l',(.30,.06,.22),.5),g,.08); quader((.46,.05,.80),(.60,.50,.36),farbe('gelb'),g,.06); zwerg(g,(.46,-.05,.98),.75)
        g = lage(.80); quader((0,0,.10),(1.6,.62,.20),farbe('holz'),g,.02); BU = busch((.95,.42,.04),5,260,.05); BU.parent = g; BU.location = (-.45,0,.42); BU.scale = (1.15,)*3; [(setattr(q,'location',(x,0,.42)),setattr(q,'scale',(1.15,)*3)) for x in (0,.45) for q,_ in (kopie(BU,g),)]; g = lage(.3); flamingo(g,(0,0,.20),.95); s.h = z
        s.S = [schlauch([(x,-.55,-.02),(x*1.02,-.52,1.2),(x,-.46,2.0)],.018,farbe('rot'),B_) for x in (-.4,.4)]
    def __call__(s, t, w=.03, n=0, tempo=3.0): [(setattr(g,'location',((w*(z/2)**1.6)*sin(t*tempo-.35*z),n*(z/2)**1.5,z)),setattr(g,'rotation_euler',(-n*.35*z/2,w*.9*(z/2)*sin(t*tempo-.35*z),.04*sin(t*tempo*.7+z)))) for g,z in s.L]
def badehose(e=None, s=1):
    g = gelenk('Badehose',e); g.scale = (s,)*3; m = mat('hose_b',(1,.28,.03),.6); quader((0,0,.10),(.44,.20,.16),m,g,.05); [quader((x*.12,0,-.05),(.21,.20,.22),m,g,.05,(0,x*-.15,0)) for x in (-1,1)]; quader((0,-.02,.17),(.45,.21,.04),farbe('weiss'),g,.01); [kugel((x,-.105,z),(.035,.01,.035),farbe('gelb'),g) for x,z in ((-.12,.07),(.10,.09),(-.10,-.07),(.13,-.06))]; return g
def packen():
    """Sultan wirft seine Badehose in den BMW. Fertig gepackt."""
    gasse(); b = Bmw(fahrer=False); S = sultan(1.06); H = badehose(); D = DA['packen']; s1 = satz('packen',1); tw = s1+.55; k = Kam(29)
    def u(t):
        q = max(0,min(1,(t-tw)/.55)); wi = .05*math.exp(-max(0,t-tw-.55)*6)*sin(max(0,t-tw-.55)*22)*(t > tw+.55); b(1.15,-5.4,t,0,.62,wi); S.ort(-1.35,-5.5,0,.25); S.steh() if hasattr(S,'steh') else 0; h = e(t,s1-.35,s1)*(1-e(t,tw+.1,tw+.35)); sw = e(t,tw-.18,tw+.05)
        S.arme[1].setze(armmix(((.36,0,1.46),(.60,-.05,1.2),(.42,-.22,1.0)),armmix(((.36,0,1.46),(.62,-.28,1.40),(.44,-.58,1.66)),((.36,0,1.46),(.70,-.20,1.55),(1.02,-.30,1.72)),sw),h)); S.arme[0].setze(((-.36,0,1.46),(-.64,-.04,1.2),(-.40,-.22,1.02))); S.K.rotation_euler = (-.14,0,.10-.35*e(t,s1-.1,s1+.2)+.75*e(t,tw,tw+.3)*(1-e(t,tw+.8,tw+1.1))); bpy.context.view_layer.update(); p = S.w.matrix_world@(Vector(S.arme[1].ende)+Vector((0,-.02,.16))); z = Vector((.68,-5.37,1.22)); H.location = p if t < tw else tuple(p.lerp(z,q)+Vector((0,0,4*.55*q*(1-q)))); H.rotation_euler = (7*q,.10*sin(t*6),5*q); H.scale = (max(.001,e(t,s1-.35,s1-.1))*1.1,)*3
        z_ = e(t,s1-.35,s1+.05); k(mix((-.6,-15.2,2.5),(-.5,-12.9,1.9),e(t,0,1.0)) if z_ <= 0 else mix((-.5,-12.9,1.9),(-.55,-11.3,1.7),z_), mix((.3,-4,1.5),(-.05,-5,1.5),z_), 29, .0, .003+stoss(t,tw+.55,.02), t)
    return u
def auftritt():
    """Der Corsa kommt um die Ecke, der Gepäckturm schwankt. Standbild, Strahlen, Name: diesmal für Rüdiger."""
    gasse(); D = DA['auftritt']; s0 = satz('auftritt'); tf = s0-.10; b = Bmw(); c = Corsa(); G = Gepaeck(c); ST = ueberstrahl(None,11); sp = Spur(n=40,hinten=0); F = flaeche((-1.5,-13,5),(.8,-5,2.5),0,3.5,(1,.95,.9)); k = Kam(27); xc = lambda t: 1.35+16*(1-raus(t,.2,tf)); SD = sp
    def u(t):
        T_ = min(t,tf); q = raus(T_,.2,tf); x = xc(T_); rz = -pi/2+.58*e(T_,tf-.45,tf-.05); c(x,-5.3+.5*sin(pi*q),T_,16*(1-q),rz,0,-.10*sin(pi*q)); G(T_,.05+.10*(1-q)+.14*math.exp(-abs(T_-tf+.25)*5),.10*e(T_,tf-.5,tf-.25)*(1-e(T_,tf-.2,tf)),6); b(-3.0,-6.6,T_,0,.30); b.F.K.rotation_euler = (-.10,0,.2+.75*e(T_,.6,.9)); b.haltung(0)
        for o,p,d_,s_ in sp.D: r = max(0,min(1,(T_-.1-p*1.2)/.9)); o.location = (xc(.1+p*1.2)+1.9,-5.0+.5*d_,.15+.8*r*s_*3); o.scale = (max(.001,s_*(.6+2.4*r)*(1-r)**.5*1.5*(1-e(T_,tf-.25,tf))) if 0 < r < 1 else .001,)*3
        [setattr(o,'scale',(.001,)*3) for o,*_ in sp.F]; [setattr(o,'scale',(.001,)*3) for L in sp.G for o in L]; c.F.K.rotation_euler = (.02,0,.35+.65*e(T_,tf-.4,tf)); c.F.strähne.rotation_euler = (.3,1.1*(1-q),0)
        p = raus(t,tf,tf+.16); a = 1-e(t,D-.20,D-.05); ST.location = (1.25,-3.0,2.9); ST.rotation_euler = (0,.35*t,0); ST.scale = (max(.001,p*a),)*3; F.data.energy = 800*p*a
        k(mix(mix((-.4,-16.6,2.2),(-.3,-15.8,2.1),e(t,0,tf)),(.55,-14.6,1.7),raus(t,tf,tf+.14)+.15*e(t,tf+.14,D)), mix((.2,-5,2.5),(.75,-5,2.75),raus(t,tf,tf+.14)), 27+4*p, -.04*p*a, .06*math.exp(-(t-tf)*7) if t >= tf else .005, t)
    return u
def palme(ort, s=1, seed=0, e=None):
    g = gelenk('Palme',e,ort); g.scale = (s,)*3; r = random.Random(seed); b = r.uniform(-.8,.8); h = 5.0; schlauch([(0,0,-.1),(b*.3,0,1.7),(b*.7,0,3.4),(b,0,h)],[.20,.16,.13,.12],foto('palmstamm','bark_brown_02',.8,(1.3,1.0,.75),.8,1.2,.2),g); m = mat('palmblatt',(.07,.30,.06),.5); v,f = [],[]
    for i in range(13):
        a = 2*pi*i/13+r.uniform(-.15,.15); l = r.uniform(1.9,2.5); he = r.uniform(.5,1.0)
        for j in range(12):
            q = j/11; x = l*q; z = he*sin(q*2.2)-.9*q*q; w = .42*sin(pi*min(1,q*.9+.1))*(1-q*.4); n = len(v)
            for s_ in (-1,0,1): v.append((b+x*cos(a)-s_*w*sin(a),x*sin(a)+s_*w*cos(a),h+z-(.22*w if s_ else 0)))
            if j: f += [(n-3,n-2,n+1,n),(n-2,n-1,n+2,n+1)]
    netz(v,f,m,g); [kugel((b+.16*cos(a),.16*sin(a),h-.12),.11,farbe('holz'),g) for a in (0,2,4)]; return g
def liege_(e, ort, farbe_=None, dreh=0):
    g = gelenk('Liege',e,ort); g.rotation_euler[2] = dreh; w = farbe('weiss'); p = mat('polster',(.04,.38,.42),.7); [quader((s*.42,-.35,.34),(.07,1.7,.07),w,g,.02) for s in (-1,1)]; [quader((s*.42,y,.17),(.07,.07,.34),w,g,.02) for s in (-1,1) for y in (-1.05,.35)]; quader((0,-.35,.42),(.88,1.65,.12),p,g,.05); L = gelenk('Lehne',g,(0,.46,.42)); L.rotation_euler[0] = .62; quader((0,.42,.0),(.88,.95,.12),p,L,.05)
    if farbe_: quader((0,-.35,.495),(.70,1.5,.03),farbe(farbe_),g,.01); quader((0,.38,.075),(.70,.80,.03),farbe(farbe_),L,.01); [quader((0,y,.512),(.70,.10,.006),farbe('weiss'),g,0) for y in (-.95,-.75)]
    return g
def sschirm(ort, f, s=1):
    g = gelenk('Sonnenschirm',None,ort); g.scale = (s,)*3; zylinder((0,0,1.3),.04,2.6,farbe('weiss'),g); n = 16; v = [(1.45*cos(2*pi*i/n),1.45*sin(2*pi*i/n),2.15) for i in range(n)]+[(0,0,2.72)]
    for k_,m in enumerate((farbe(f),farbe('weiss'))): netz(v,[(i,(i+1)%n,n) for i in range(n) if (i//2)%2 == k_],m,g)
    return g
def hotelpool(frei=True):
    """Hotelpool auf Mallorca: alle Liegen reserviert, nur eine ist frei."""
    stadt.licht(); quader((0,-30,-.1),(400,76.0,.2),foto('p_fl','rectangular_paving',3.0,(2.5,2.2,1.8),.5,1.4,.15),None,0); w = mat('poolwasser',(.02,.50,.62),.05); wa = wasser('poolw',(.02,.55,.68),1.6,.35); sa = foto('p_sand','white_rough_plaster',5.0,(1.25,.95,.62),.8,1.2,.15); quader((0,32,-.1),(400,30,.2),foto('p_fl','rectangular_paving',3.0,(2.5,2.2,1.8),.5,1.4,.15),None,0); [quader((s*107,12.5,-.1),(186,9.2,.2),foto('p_fl','rectangular_paving',3.0,(2.5,2.2,1.8),.5,1.4,.15),None,0) for s in (-1,1)]; quader((0,12.5,-.30),(28,9.2,.1),wa,None,0); [quader((0,12.5+s*4.75,.06),(28.6,.5,.16),farbe('weiss'),None,.03) for s in (-1,1)]
    N = Netze(); rn = random.Random(4)
    for hx,hb,et,f in ((-15,20,5,'creme'),(13,24,7,'putz1'),(40,20,5,'weiss'),(-42,22,6,'putz5')):
        N.q((hx,33,et*1.5),(hb,9,et*3.0),f); [(N.q((hx-hb/2+1.7+3.4*i,28.3,1.6+3*j),(2.0,.12,2.1),'zimmer'),N.q((hx-hb/2+1.7+3.4*i,27.6,.75+3*j),(2.9,1.5,.14),'weiss'),N.q((hx-hb/2+1.7+3.4*i,26.9,1.25+3*j),(2.9,.08,.9),rn.choice(('tuerkis','weiss','weiss','orange')))) for i in range(int(hb/3.4)) for j in range(et)]
    N.fertig(None,0); wi = foto('p_berg','leafy_grass',9.0,(.9,1.0,.5),.8,1.0,.4); [netz([(x+r*cos(a)*(1+.2*sin(a*3+x)),190+r*.4*sin(a),-1) for a in [2*pi*i/24 for i in range(24)]]+[(x+r*.45*cos(a+.2)*(1+.25*sin(a*2+x)),190+r*.2*sin(a),h*.7) for a in [2*pi*i/24 for i in range(24)]]+[(x+4,190,h)],[(i,(i+1)%24,24+(i+1)%24,24+i) for i in range(24)]+[(24+i,24+(i+1)%24,48) for i in range(24)],wi) for x,r,h in ((-110,95,38),(20,120,52),(140,100,34))]; quader((0,420,-.5),(2400,760,.2),wi,None,0)
    P = [palme((0,0,-90),1,i) for i in range(3)]; [(setattr(q,'location',(x,y,0)),setattr(q,'scale',(s_,)*3),setattr(q,'rotation_euler',(0,0,x))) for i,(x,y,s_) in enumerate(((-8.5,19.5,1.5),(-3,20.5,1.25),(4.5,19.8,1.6),(9.5,20.6,1.3),(16,19,1.5),(-15,20,1.4),(7.2,4.2,1.05),(-7.4,4.6,1.15))) for q,_ in (kopie(P[i%3]),)]
    FB = ('orange','lila','gelb','rot','blau','tuerkis','orange','gelb'); [liege_(None,(x,y,0),FB[(i*3+j)%8]) for j,y in enumerate((3.9,)) for i,x in enumerate((-5.1,-3.4,-1.7,0,1.7,3.4,5.1))]; [liege_(None,(x,.6,0),FB[(i*5+2)%8]) for i,x in enumerate((-4.9,-3.2,3.2,4.9))]; [sschirm((x,5.0,0),f) for x,f in ((-4.2,'orange'),(.9,'tuerkis'),(4.3,'orange'))]; L0 = liege_(None,(0,0,0)); luftdunst(900,(.60,.74,.92),.9,70); return L0
def wette():
    """Alle Liegen sind belegt, mit Handtüchern. Eine strahlt."""
    hotelpool(); D = DA['wette']; s0 = satz('wette'); G = [kugel((.8*sin(i*2.4),-.3+.9*cos(i*1.7),1),1,leucht('glitzer',(1,.85,.45),14),None) for i in range(12)]; SP = bpy.data.lights.new('Spot','SPOT'); SP.energy = 0; SP.spot_size = .42; SP.spot_blend = .5; SP.color = (1,.86,.55); so = bpy.data.objects.new('Spot',SP); bpy.context.scene.collection.objects.link(so); so.location = (0,-1.2,9); so.rotation_euler = (.12,0,0); k = Kam(28)
    def u(t):
        g = e(t,s0+.3,s0+.9); SP.energy = 9000*g
        for i,o in enumerate(G): r = (t*.6+i*.083)%1; o.location = (.75*sin(i*2.4),-.3+1.0*cos(i*1.7),.55+1.5*r); o.scale = (max(.001,.035*g*sin(pi*r)),)*3
        q = e(t,.1,D-.2); k(mix((-5.5,-8.5,4.6),(-.9,-5.2,2.1),q), mix((.5,5,.6),(0,0,.75),q), 28, .05*(1-q), .002, t)
    return u
def autobahn(y0=70, y1=-260):
    stadt.licht(); wi = foto('m_wiese','leafy_grass',5.0,(.75,1.15,.40),.8,1.1,.4); m = (y0+y1)/2; l = y0-y1; quader((0,m,-.12),(166,l,.2),wi,None,0); quader((0,m+10,-.005),(13.6,l+20,.03),foto('autob','worn_asphalt',3.0,(.95,.95,1.0),.5,1.25,.3),None,0); w = farbe('strich'); [quader((x,m,.016),(.20,l,.008),w,None,0) for x in (-5.7,5.7)]; [quader((0,y0-10*i,.016),(.18,5,.008),w,None,0) for i in range(int(l/10))]; N = Netze()
    for s in (-1,1): N.q((s*7.3,m,.72),(.08,l,.32),'grau'); [N.q((s*7.35,y0-4*i,.36),(.10,.14,.72),'grau') for i in range(int(l/4))]
    N.fertig(None,0); umland(70,False,8); BA = [baum(41),baum(44)]; rn = random.Random(3); [(setattr(q,'location',(s*rn.uniform(11,26),y0-9*i-rn.uniform(0,6),0)),setattr(q,'scale',(rn.uniform(1.1,1.8),)*3)) for i in range(int(l/9)) for s in (-1,1) for q,_ in (kopie(BA[rn.randrange(2)]),)]; [setattr(b,'location',(0,0,-90)) for b in BA]; luftdunst()
def autobahnschild(y, text, km):
    g = gelenk('ABS',None,(0,y,0)); m = farbe('grau'); [zylinder((s*7.7,0,3.4),.14,6.8,m,g) for s in (-1,1)]; quader((0,0,6.7),(15.6,.18,.18),m,g,0); quader((0,-.12,5.9),(8.4,.10,2.3),mat('schild_bl',(.01,.10,.42),.35),g,.06); schrift(text,(0,-.19,6.15),.95,farbe('weiss'),g); schrift(km,(0,-.19,5.15),.62,farbe('weiss'),g)
def stau():
    autobahn(70,-60); autobahnschild(17,'MALLORCA','1400 km'); A = autos(); Q = []
    for i in range(18):
        s = -1 if i%2 else 1; y = -4.4+5.3*(i//2)+(.8 if s < 0 else 0)
        if s > 0 and i//2 == 1: continue
        c_,_ = kopie(A[i%6]); Q.append((c_,s,y,.05*(i%3)))
    weg(A); c = Corsa(); G = Gepaeck(c); b = Bmw(); sp = Spur((.62,.45,.78),(.45,.10,1.0)); D = DA['stau']; s1,s2 = satz('stau',1),satz('stau',2); tb = s2-.25; yb = lambda t: 62-46*max(0,t-tb+.75) if t > tb-.75 else 62; yC = .9; k = Kam(27); tv = (62-yC)/46+tb-.75
    def u(t):
        for o,s,y,d in Q: a = s1+.15+d+.02*abs(y); q = e(t,a,a+.55); w = .10*math.exp(-abs(t-(62-y)/46-tb+.75)*5)*sin(t*40); o.location = (s*(1.75+2.05*q),y,0); o.rotation_euler = (0,w,s*.16*sin(pi*q)+(0 if s > 0 else 0))
        q = e(t,s1+.1,s1+.7); ws = math.exp(-abs(t-tv-.15)*3); c(1.75+2.05*q,yC,t,2*sin(pi*q),.16*sin(pi*q),0,.05*ws*sin(t*30)); G(t,.03+.10*ws+.03*sin(pi*q),0,3+5*ws); c.haltung(.9*e(t,s1+.1,s1+.35)*(1-e(t,tv,tv+.3))); c.F.K.rotation_euler = (.04,0,-.25-.30*e(t,s1,s1+.3)+.1*ws); c.F.strähne.rotation_euler = (0,1.0*ws,0)
        y = yb(t); b(0,y,t,46); b.haltung(0); b.F.arme[1].setze(((.36,0,1.46),(.98,-.20,1.42),(1.22,-.40,2.05))); b.F.K.rotation_euler = (-.1,0,-.5*e(t,tv-.4,tv)); sp(t,yb,0,46,.34 if t > tb-.7 else 0)
        z = e(t,s1-.2,s1+.5); k(mix((-.5,-12.5,3.4),(-1.45,-9.6,2.5),z), mix((.4,2,2.4),(.9,1.5,2.0),z), 27, 0, .003+.09*math.exp(-abs(t-(62+8)/46-tb+.75)*6), t)
    return u
def gipfel(x, y, r, h, seed):
    """Zackiger Berg, oben Schnee."""
    from werkzeug import mix as _m; n,m_ = 110,40; rn = random.Random(seed); ph = [rn.uniform(0,6) for _ in range(6)]; v = []
    for j in range(m_+1):
        q = j/m_
        for i in range(n): a = 2*pi*i/n; z = 1+.16*sin(3*a+ph[0])+.10*sin(7*a+ph[1]+q*3)+.07*sin(13*a+ph[2]+q*7)+.035*sin(29*a+ph[3]+q*17)+.03*sin(47*a+ph[4]-q*23); R_ = r*(1-q)**1.15*z+.9*(q > .99)*0+.75*q; v.append((x+R_*cos(a),y+R_*sin(a),h*q*(1+.05*sin(5*a+ph[3])*(1-q))-1.5))
    v.append((x,y,h-1.5)); F_ = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m_) for i in range(n)]; gr = lambda f: (f[0]//n)/m_ > .52+.10*sin((f[0]%n)/n*2*pi*6+ph[4])+.05*sin((f[0]%n)/n*2*pi*15)+.03*sin((f[0]%n)/n*2*pi*37); fe = foto('fels','granite_tile',9.0,(.62,.64,.72),1.2,1.1,.5); sn = mat('schneefeld',(.90,.94,1.0),.65); ma = foto('alm','leafy_grass',5.0,(.7,1.0,.4),.8,1.0,.4); T = {'s':[],'f':[],'m':[]}; [T['s' if gr(f) else 'm' if (f[0]//n)/m_ < .16+.05*sin((f[0]%n)/n*2*pi*7) else 'f'].append(f) for f in F_]; T['s'] += [(m_*n+i,m_*n+(i+1)%n,(m_+1)*n) for i in range(n)]; [netz(v,T[a],b) for a,b in (('s',sn),('f',fe),('m',ma)) if T[a]]
def alpen():
    """Der Corsa springt von Gipfel zu Gipfel, neben einem Wanderer her."""
    stadt.licht(); wi = foto('m_wiese','leafy_grass',5.0,(.75,1.15,.40),.8,1.1,.4); quader((0,-20,-1.6),(900,230,.2),wi,None,0); umland(90,False,8); G_ = [(-30,13.0),(-15,15.0),(0,17.0),(15,18.5),(30,20.0),(45,21.0),(60,22)]; [gipfel(x,0,8.5,h+1.5,i) for i,(x,h) in enumerate(G_)]; rn = random.Random(7); [gipfel(rn.uniform(-12,12)-95+22*i,rn.uniform(28,62),rn.uniform(15,22),rn.uniform(16,31),20+i) for i in range(10)]; luftdunst(700,(.56,.70,.92),1.1,50); W = statist((.75,.10,.05),(.25,.12,.05),dick=1.0); HU = zylinder((0,.02,.40),.34,.05,farbe('dunkelgruen'),W.K); zylinder((0,.02,.52),.22,.24,farbe('dunkelgruen'),W.K); KZ = Netze(); KZ.q((16.0,1.2,19.8),(.14,.14,3.0),'holz'); KZ.q((16.0,1.2,20.5),(1.2,.14,.14),'holz'); KZ.fertig(None,0)
    c = Corsa(); G = Gepaeck(c); D = DA['alpen']; n = 5; t0 = .25; dt = (D-t0-.05)/n; k = Kam(28); SN = [(kugel((0,0,0),1,mat('schneestaub',(.93,.96,1.0),.9)),rn.uniform(0,2*pi),rn.uniform(.4,1.3),rn.uniform(.5,1.4),i%(n+1)) for i in range(150)]
    def ort(t):
        q = (t-t0)/dt; i = max(0,min(n-1,int(math.floor(q)))); f = max(0,min(1,q-i)); (x0,h0),(x1,h1) = G_[i],G_[i+1]; return x0+(x1-x0)*f,h0+(h1-h0)*f+5.2*4*f*(1-f),f,q
    def u(t):
        x,z,f,q = ort(t); st = math.exp(-min(f,1)*9)*(q >= 1)+math.exp(-(1-f)*14)*0; c(x,-.1,t,14,pi/2,(.62*(1-2*f)*-1)*min(1,q*4+.1) if q > 0 else 0,0,z-.05); c.A.scale = (1+.06*st,1+.04*st,1-.14*st); G(t,.08,-.05*(1-2*f),7); c.F.K.rotation_euler = (.0,0,-1.05); c.F.strähne.rotation_euler = (.5*(1-2*f),0,0); W.ort(13.6,-.5,17.0-.1,.2); W.K.rotation_euler = (-.25,0,max(-1.2,min(1.2,(x-13.6)*.25)))
        for o,a,w,s_,i in SN:
            d = t-(t0+dt*i); gx,gh = G_[i]; r = d/.9
            if 0 < r < 1: o.location = (gx+cos(a)*(1+3.4*r)*w,-.1+sin(a)*(1+2.6*r)*w-.8,gh+.1+w*(4.2*r-5*r*r)); o.scale = (.20*s_*(1-r),)*3
            else: o.location = (0,0,-50); o.scale = (.001,)*3
        cx = -24+ (x+30)*1.0 if False else x; k((cx-1.2+2.5*e(t,0,D),-17.5,z*.55+9.5), (cx+.9,0,z*.72+5.2), 27, .03*sin(t*1.3), .004+.05*st, t)
    return u
def cocktail(e, ort=(0,0,0)):
    g = gelenk('Cocktail',e,ort); zylinder((0,0,0),.075,.22,leucht('saft_o',(1,.45,.06),.9),g,bevel=.01); schlauch([(.02,0,.05),(.05,0,.20),(.12,0,.25)],.012,farbe('rot'),g); v = [(.11*cos(a)-.04,.11*sin(a),.17) for a in [2*pi*i/8 for i in range(8)]]+[(-.04,0,.24)]; netz(v,[(i,(i+1)%8,8) for i in range(8)],farbe('tuerkis'),g); return g
def laster():
    """Sultan liegt entspannt im BMW auf dem Autotransporter, Rüdiger überholt mit dem Turm."""
    autobahn(70,-280); T = transporter(); b = Bmw(); D = DA['laster']; c = Corsa(); G = Gepaeck(c); co = cocktail(b.F.w,(.47,-.66,1.42)); A = autos(); VK = [(kopie(A[i%6])[0],s,y) for i,(s,y) in enumerate(((-3.2,24),(-3.2,34),(-3.2,47),(-3.2,-44),(3.4,-52)))]; weg(A); k = Kam(28); w = math.atan2(3.3,9); v = 24
    def u(t):
        Y = 20-v*t; T.location = (-2.9,Y,.0+.01*sin(t*33)); b(-2.9,Y-4.1,t,0,0,-w,0,1.60+.02*sin(t*33)); b.glut_.scale = (.9,1,1); b.F.arme[1].setze(((.36,0,1.46),(.62,-.22,1.30),(.40,-.56,1.42))); b.F.arme[0].setze(((-.36,0,1.46),(-.74,.10,1.62),(-.42,.30,1.92))); s1 = satz('laster',1); inn = t >= s1-.10; b.F.K.rotation_euler = (-.12,0,-.40*e(t,.6,1.0) if not inn else -.35+1.1*e(t,s1+.25,s1+.5)*(1-e(t,s1+1.0,s1+1.3))); yC = Y+13-7*e(t,.0,s1) if not inn else Y+6.5-5.5*(t-s1); c(2.6,yC,t,v,0); G(t,.07,0,5); c.F.K.rotation_euler = (-.06,0,-.75*e(t,.9,1.3)); c.F.strähne.rotation_euler = (.7+.2*sin(t*47),0,0); [setattr(o,'location',(x,y-v*t*.9,0)) for o,x,y in VK]
        q = e(t,0,D); z = b.innen(inn,(-.60,-1.0,-.26),(.14,.05,-.46))
        if inn: k(z[0],z[1],19,.03,.006,t)
        else: k(mix((3.6,Y-15.2,5.9),(1.2,Y-13.2,5.4),q), mix((-.2,Y-3,2.7),(-.9,Y-3.5,2.8),q), 27, .0, .012, t)
    return u
def faehre():
    """Fähre, Bug bei -y. Heck offen mit Autodeck, oben Reling."""
    g = gelenk('Faehre'); w = mat('fl_w',(.86,.87,.90),.25); bl = mat('schiff_bl',(.01,.10,.30),.35); karosse([(-19,.6,-1.5,4.2),(-17,2.4,-1.8,4.0),(-12,5.2,-2,3.8),(-4,6.2,-2,3.6),(8,6.2,-2,3.6),(15,6.1,-2,3.6),(15.4,5.9,-1.6,3.4)],w,g,7); quader((0,0,.5),(12.52,25,.9),bl,g,.1) if False else None; [quader((s*6.18,2,1.2),(.12,24,1.0),bl,g,0) for s in (-1,1)]; quader((0,0,4.9),(9.6,20,2.6),w,g,.25); quader((0,-2,7.2),(8.0,13,2.2),w,g,.25); quader((0,-8.4,7.5),(7.4,.3,1.1),mat('fl_glas',(.03,.05,.08),.08),g,.05); [quader((s*4.84,-7.5+1.9*i,5.2),(.06,1.1,.9),mat('fl_glas',(.03,.05,.08),.08),g,.05) for s in (-1,1) for i in range(9)]; zylinder((0,2.0,9.6),1.2,3.0,farbe('orange'),g,bevel=.1); zylinder((0,2.0,10.5),1.22,.5,bl,g)
    m = farbe('weiss'); [quader((0,15.1,3.8+.45*i),(11.4,.07,.07),m,g,0) for i in (1,2)]; [quader((-5.6+1.4*i,15.1,4.1),(.07,.07,1.2),m,g,0) for i in range(9)]; quader((0,12.6,3.62),(11.6,5.2,.10),foto('deck','oak_wood_planks',1.6,(.9,.7,.5),.4,1.2,.3),g,0); q = gelenk('Heck',g,(0,15.52,1.5)); q.rotation_euler[2] = pi; quader((0,0,0),(9.4,.10,2.4),bl,q,.06); schrift('MALLORCA',(0,-.07,-.28),1.35,farbe('weiss'),q); return g
def hafenkulisse():
    stadt.licht(); W = flaeche_(2.5,1500,1400,-1.3,wasser('hafenw',(.012,.19,.25),.75,.6),.05); pf = foto('kai','concrete_pavers',3.0,(.95,.92,.88),.7,1.25,.3); quader((0,-58,-.4),(500,120,.8),pf,None,0); quader((0,2.0,.06),(500,.6,.16),farbe('gelb'),None,.02); [zylinder((x,1.3,.35),.22,.7,mat('poller',(.05,.055,.07),.5),None,bevel=.06) for x in (-9,-4.2,4.6,9.5)]; N = Netze(); rn = random.Random(3)
    for i in range(16): x = 16+rn.uniform(0,30); N.q((x,-3-rn.uniform(0,8),1.3+2.6*(i%3)),(6,2.4,2.5),rn.choice(('orange','tuerkis','rot','blau','gelb')))
    for i in range(16): x = -16-rn.uniform(0,30); N.q((x,-3-rn.uniform(0,8),1.3+2.6*(i%3)),(6,2.4,2.5),rn.choice(('orange','tuerkis','rot','blau','gelb')))
    for x,y,r in ((-260,620,120),(210,760,160),(60,980,200)): N.k((x,y,-4),(r,r*.4,r*.28),'laub2')
    N.fertig(None,.02); luftdunst(900,(.60,.74,.92),.9,70); return W
def hafen():
    """Die Fähre legt ab. Sultan winkt mit Rüdigers Ticket."""
    hafenkulisse(); FA = faehre(); FA.rotation_euler[2] = pi; b = Bmw(fahrer=False); S = sultan(1.06); c = Corsa(); G = Gepaeck(c); D = DA['hafen']; s1 = satz('hafen',1); TI = gelenk('Ticket'); quader((0,0,0),(.84,.02,.42),farbe('gelb'),TI,.01); quader((-.33,-.013,0),(.10,.006,.42),farbe('orange'),TI,0); schrift('TICKET',(.06,-.016,.06),.17,mat('dunkel',DUNKEL,.15),TI); schrift('RÜDIGER',(.06,-.016,-.13),.15,farbe('rot'),TI); k = Kam(28); tb = .75; GI = [(kugel((0,0,0),1,mat('gischt',(.86,.93,.97),.55)),random.Random(i).random(),random.Random(i+50).uniform(-1,1)) for i in range(60)]; yF = lambda t: 23.0+1.9*t
    def u(t):
        y = yF(t); FA.location = (2.2,y,-.6+.05*sin(t*1.5)); q = raus(t,0,tb); c(-2.6,-3.4-9*(1-q),t,10*(1-q),pi-.62,.10*math.exp(-max(0,t-tb)*5)*cos(max(0,t-tb)*12)*(t > tb-.25)); G(t,.04+.12*math.exp(-abs(t-tb)*2.5),-.16*math.exp(-((t-tb)/.18)**2),6); c.F.K.rotation_euler = (-.10,0,.35-.75*e(t,1.0,1.4)); c.F.strähne.rotation_euler = (0,1.2*e(t,s1,s1+.4),0)
        b(4.9,y-12.6,t,0,.25,0,0,3.05); S.ort(2.1,y-14.0,3.05,-.05); S.arme[0].setze(((-.36,0,1.46),(-.64,-.04,1.2),(-.40,-.22,1.02))); wi = .18*sin(t*9); S.arme[1].setze(((.36,0,1.46),(.70,-.14,1.62),(.66+wi,-.30,2.10))); S.K.rotation_euler = (-.12,0,-.12); bpy.context.view_layer.update(); TI.location = S.w.matrix_world@Vector((.66+wi,-.38,2.42)); TI.rotation_euler = (-.05,-.25*sin(t*9),0)
        for o,p,d_ in GI: r = (t*.8+p)%1; o.location = (2.2+5.5*d_,y-15.6-5*r,-1.1+1.0*r*(1-r)); o.scale = (.5*(1-r)+.05,.5*(1-r)+.05,.18*(1-r)+.01)
        z = e(t,s1-.35,s1+.15); k(mix((-.6,-15.5,3.3),(.9,-3.9,3.9),z), mix((-.2,0,2.7),(2.35,y-14,4.95),z), 27+27*z, .0, .003+stoss(t,tb,.02), t)
    return u
def hafen_innen():
    W = hafenkulisse(); FA = faehre(); FA.rotation_euler[2] = pi; c = Corsa(); G = Gepaeck(c); zwerg(c.A,(-.22,1.30,1.20),.85); [setattr(o,'hide_render',True) for o in c.BS]; return c,lambda t: (setattr(FA,'location',(6.5,46+3*t,-.6)),c(-1.0,-3.6,t,0,.10),G(t,.03))
def meer():
    """Mit Winterreifen übers Meer, an der Fähre vorbei."""
    stadt.licht(); w = wasser('meer',(.012,.20,.26),.75,.7); W = flaeche_(-220,1600,1500,-.10,w,.05); c = Corsa(); G = Gepaeck(c); D = DA['meer']; s1 = satz('meer',1); FA = faehre(); S = sultan(1.06); S.w.parent = FA; S.w.location = (5.2,9.5,3.65); S.w.rotation_euler = (0,0,.9); rn = random.Random(4); GI = [(kugel((0,0,0),1,mat('gischt',(.86,.93,.97),.55)),rn.random(),rn.uniform(-1,1),rn.uniform(.04,.15),i%4) for i in range(230)]; N = Netze(); N.k((-60,420,-2),(44,20,12),'laub1'); N.k((120,460,-3),(36,20,15),'laub2'); N.fertig(None,0); [ballen((x,y,z),s_,i) for i,(x,y,z,s_) in enumerate(((-90,420,60,16),(70,380,75,14),(10,600,90,22)))]; k = Kam(28); luftdunst(1100,(.62,.76,.90),.9,80)
    SP_ = [ring((0,0,0),.37,.028,mat('chrom',(.5,.5,.52),.2),r,(0,pi/2,0)) for r in ()]; NO = [quader((k_*.0,.36*sin(a),.36*cos(a)),(.27,.05,.05),mat('reifen',(.02,.02,.024),.8),r,0,(-a,0,0)) for r in c.R for k_ in (1,) for a in [2*pi*i/16 for i in range(16)]]; SF = [schneeflocke(r) for r in c.R[:0]]
    def u(t):
        W.location = (0,(-32*t)%4.0,0); h = .07*sin(t*7)+.05*sin(t*11.3); c(1.1,0,t,32,.03*sin(t*2),.05*sin(t*7+1)-.05,.04*sin(t*5),.06+h); G(t,.07,.02*sin(t*7),5); c.F.K.rotation_euler = (.04,0,-.10+.95*(e(t,.5,.8)-e(t,1.5,1.8))); c.F.strähne.rotation_euler = (.8+.2*sin(t*47),0,0); fy = -15+13.5*t; FA.location = (-12.5,fy,-.6+.15*sin(t*1.4)); S.K.rotation_euler = (-.05,0,.5-.9*e(t,.5,1.6)); [a.setze(z) for a,z in zip(S.arme,(((-.36,0,1.46),(-.62,-.24,1.14),(.24,-.50,1.24)),((.36,0,1.46),(.62,-.24,1.14),(-.24,-.44,1.15))))] if t < .9 else [a.setze(((a.s*.36,0,1.46),(a.s*.56,-.10,1.18),(a.s*.52,-.20,.94))) for a in S.arme]
        for o,p,b,r,i in GI: q = (t/.55+p)%1; X = 1.1+(-.95,.95,-.95,.95)[i]; o.location = (X+(1 if i%2 else -1)*(.1+2.1*q*abs(b))+.2*b,(-1.3 if i < 2 else 1.4)+13*q,.02+4.4*q*(1-q)*(.35+abs(b))); o.scale = (r*(1-q*.5),)*3
        z = e(t,s1-.25,s1+.2); z2 = e(t,D-.9,D-.3)*0; k(mix(mix((-2.6,-11.8,2.4),(-1.9,-11.0,2.1),e(t,0,s1)),(-1.9,-4.3,.55),z), mix((-.1,2,2.75),(.6,-.8,1.0),z), 27, .05*sin(t*2), .012, t)
    return u
def schneeflocke(r): return None
def insel():
    """Blick aus großer Höhe: Der Corsa rammt Mallorca und schiebt es bis kurz vor Afrika."""
    welt((.10,.16,.30),.5,(.01,.03,.08)); sterne(900,900,4,.7); ort = erdkugel(); LO = 2.6; c = Corsa(); G = Gepaeck(c); D = DA['insel']; s0,s1 = satz('insel'),satz('insel',1); th = s0+1.15; I = gelenk('Insel'); sa = foto('i_sand','white_rough_plaster',.8,(1.25,.95,.62),.8,1.2,.15); gr = foto('i_gras','leafy_grass',.9,(.8,1.2,.42),.8,1.1,.3); n = 40; rf = lambda a: 1+.16*sin(2*a+.7)+.10*sin(3*a+2)+.06*sin(7*a)
    def scheibe(r, z0, z1, m, k2=.94): v = [(r*q*rf(a)*1.3*cos(a),r*q*rf(a)*sin(a),z) for q,z in ((1.0,z0),(1.0,(z0+z1)/2),(k2,z1)) for a in [2*pi*i/n for i in range(n)]]; netz(v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in (0,1) for i in range(n)]+[tuple(2*n+i for i in range(n))],m,I)
    scheibe(1.75,-.5,.10,sa); scheibe(1.45,.05,.22,gr); [netz([(x+r*cos(a),y+r*sin(a),.2) for a in [2*pi*i/10 for i in range(10)]]+[(x,y,h)],[(i,(i+1)%10,10) for i in range(10)],foto('fels','granite_tile',9.0,(.62,.64,.72),1.2,1.1,.5),I) for x,y,r,h in ((-1.0,.55,.42,.95),(-.45,.75,.38,.80),(-1.35,.15,.30,.62))]; [palme((x,y,.18),s_,i,I) for i,(x,y,s_) in enumerate(((1.25,.50,.24),(1.65,.15,.20),(-1.7,-.25,.22),(-1.45,-.45,.18),(.2,.85,.24)))]; N = Netze(); [(N.q((x,y,.2+h/2),(.34,.26,h),f),[N.q((x,y-.135,.30+.14*j),(.26,.02,.05),'zimmer') for j in range(int(h/.15))]) for x,y,h,f in ((.35,.05,.75,'weiss'),(.80,.10,.55,'creme'),(-.10,-.15,.60,'putz1'))]; N.fertig(I,0); TF = gelenk('Tafel',I,(.25,-1.15,.2)); TF.rotation_euler = (-.55,0,0); quader((0,0,.42),(2.3,.05,.52),farbe('weiss'),TF,.03); schrift('MALLORCA',(0,-.035,.34),.36,farbe('rot'),TF); [quader((s*.8,.02,.1),(.06,.05,.4),farbe('holz'),TF,0) for s in (-1,1)]
    so = sonne((0,0,0),4.6,(1,.95,.88),.01); z = ort(LO,39); nn = z.normalized(); ea = Vector((0,0,1)).cross(nn).normalized(); no = nn.cross(ea).normalized(); so.rotation_euler = (-(nn+ea*.45+no*-.35)).to_track_quat('-Z','Y').to_euler()
    from mathutils import Matrix
    def setze(o, lat, h=0, dl=0): p = ort(LO+dl,lat,h); N_ = p.normalized(); E = Vector((0,0,1)).cross(N_).normalized(); O = N_.cross(E); o.location = p; o.rotation_euler = Matrix((E,O,N_)).transposed().to_euler()
    TR = gelenk('Traeger'); c.g.parent = TR; TR.scale = (.42,)*3; GI = [(kugel((0,0,0),1,mat('gischt',(.86,.93,.97),.55),I),random.Random(i).random(),random.Random(i+50).uniform(-1,1)) for i in range(90)]; HE = [(kugel((0,0,0),1,mat('gischt',(.86,.93,.97),.55),TR),random.Random(i+9).random(),random.Random(i+70).uniform(-1,1)) for i in range(50)]; k = Kam(34); la = lambda t: 42.3-(42.3-41.25)*rein(t,0,th) if t < th else 41.25-(41.25-39.45)*e(t,th,s1+1.5)
    def u(t):
        L = la(t); setze(TR,L,.02); c(0,0,t,20 if t < s1+1.5 else 0,0,.03*sin(t*9)); st = math.exp(-max(0,t-th)*4)*(t > th); G(t,.07+.10*st,-.14*st,6); c.F.K.rotation_euler = (.0,0,.1*sin(t*3)); mv = e(t,th,th+.1)*(1-e(t,s1+1.3,s1+1.55)); setze(I,39.45 if t < th else L-1.80,.05); I.rotation_euler.rotate_axis('X',.16*st*sin(t*26)); I.rotation_euler.rotate_axis('Y',.10*st*sin(t*21))
        for o,p,b in GI: r = (t*1.3+p)%1; s_ = 1 if p > .5 else -1; o.location = (s_*(2.35+1.3*r)+.2*b,-.9+2.9*r+.5*b,.05+.9*r*(1-r)); o.scale = (max(.001,mv*(.12-.09*r)),)*3
        for o,p,b in HE: r = (t*1.9+p)%1; o.location = (b*1.3*(1+r),2.2+5*r,.1+1.6*r*(1-r)); o.scale = (.30*(1-r)+.02,)*3
        q = e(t,0,D); zi = ort(LO,mix((40.5,0,0),(38.5,0,0),e(t,th-.3,s1+1.4))[0],1.1); k(zi+nn*mix((7.8,0,0),(8.8,0,0),q)[0]-no*7.4+ea*mix((3.2,0,0),(1.4,0,0),q)[0], zi, 30, 0, .004+.10*st, t)
    return u
def badetuch():
    g = gelenk('Badetuch'); n = 30; st = [farbe('orange'),farbe('weiss'),farbe('tuerkis')]; O = []
    for k_ in range(7): v = [(-.42+.12*(k_+i),-.85+1.7*q/n,0) for q in range(n+1) for i in (0,1)]; o = netz(v,[(2*q,2*q+1,2*q+3,2*q+2) for q in range(n)],st[(0,1,2,1)[k_%4]],g); o.modifiers.new('d','SOLIDIFY').thickness = .02; O.append(o)
    schrift('RÜDIGER',(0,-.15,.016),.18,mat('dunkel',DUNKEL,.15),g,(0,0,0),.001); return g,O
def corsa_im_pool():
    c = Corsa(fahrer=False); G = Gepaeck(c); c(-5.0,12.5,0,0,.5,-.55,.12,-.55); G(0,.05); return c,G
def liege():
    """Rüdiger schreitet zur Liege und breitet feierlich sein Handtuch aus. Der Corsa steckt im Pool."""
    hotelpool(); c,G = corsa_im_pool(); R = ruediger(4,.3); D = DA['liege']; s1 = satz('liege',1); T,O = badetuch(); RO = zylinder((0,0,0),.14,.80,farbe('orange'),None,(0,pi/2,0),.03); ta = s1-.15; k = Kam(29)
    def u(t):
        q = e(t,0,ta-.25); R.ort(-4.2+3.15*q,-1.1+.9*q,0,pi/2*(1-e(t,ta-.45,ta-.1))+.85*e(t,ta-.45,ta-.1)); geh_r(R,t,q < 1); c.A.location.z = .04*sin(t*2); h = e(t,ta,ta+.25); a = e(t,ta+.25,ta+1.3); [x.setze(armmix(((x.s*.40,0,1.24),(x.s*.62,-.30,1.02),(x.s*.36,-.66,1.02)),((x.s*.40,0,1.24),(x.s*.60,-.48,1.05),(x.s*.34,-.90,.95)),h*(1-e(t,ta+1.2,ta+1.5)))) for x in R.arme]; bpy.context.view_layer.update(); p = R.w.matrix_world@Vector((0,-.80,1.12)); RO.location = p if h < 1 else tuple(Vector((0,-1.15+.0*a,.60))); RO.location = tuple(p.lerp(Vector((0,.45,.62)),h)) if a <= 0 else (0,.45-1.62*a,.60); RO.rotation_euler = (0,pi/2,(1-h)*(R.w.rotation_euler[2])); RO.scale = (max(.001,1-.85*a),max(.001,1-.85*a),1) if a < 1 else (.001,)*3; T.location = (0,.45-.85*a,.515); T.scale = (1,max(.001,a),1); R.K.rotation_euler = (.30*h*(1-e(t,ta+1.4,ta+1.7)),0,0); R.strähne.rotation_euler = (.1*sin(t*6),0,0)
        z = e(t,ta-.5,ta+.2); k(mix((-.4,-9.6,2.7),(1.5,-5.9,2.35),z), mix((-1.4,1,1.45),(-.45,0,1.05),z), 28, .0, .002, t)
    return u
def geh_r(R, t, an):
    if an: R.ort(R.w.location[0],R.w.location[1],0,R.w.rotation_euler[2]); [setattr(b,'rotation_euler',(.55*sin(t*9+(0 if i else pi)),0,0)) for i,b in enumerate(R.beine)]; R.w.location.z = .04*abs(sin(t*9))
    else: [setattr(b,'rotation_euler',(0,0,0)) for b in R.beine]; R.w.location.z = 0
def pointe():
    """Das Handtuch bewegt sich. Darunter liegt Sultan, mit Cocktail."""
    hotelpool(); c,G = corsa_im_pool(); R = ruediger(4,.3); S = sultan(1.0); D = DA['pointe']; s0 = satz('pointe'); tw = s0+.55; T,O = badetuch(); co = cocktail(S.w,(.42,-.72,1.36)); S.w.location = (0,-1.05,.62); S.w.rotation_euler = (-1.05,0,0); [setattr(b,'rotation_euler',(.10,0,(i*2-1)*.05)) for i,b in enumerate(S.beine)]; k = Kam(30); GL = [[tuple(v.co) for v in o.data.vertices] for o in O]; GR = None
    def u(t):
        f = max(0,t-tw); auf = raus(t,tw-.02,tw+.14); B_ = e(t,.15,.5)*(.10+.07*sin(t*17))+.9*e(t,tw-.18,tw+.02)
        for o,L in zip(O,GL): [setattr(v,'co',(x,y,B_*math.exp(-(x/.30)**2-((y-.15-.35*sin(t*8)*(t < tw-.2))/.45)**2)+.10*sin(x*9+y*7+t*20)*min(1,f*3))) for v,(x,y,_) in zip(o.data.vertices,L)]; o.data.update()
        T.location = (0-1.6*f-1.2*f*f,-.40-.2*f,.515+5.4*f-4.6*f*f) if f else (0,-.40,.515); T.rotation_euler = (-2.0*f,3.2*f,1.2*f); S.w.scale = (max(.001,auf),)*3; S.arme[1].setze(((.36,0,1.46),(.60,-.26,1.20),(.42,-.62,1.28))); S.arme[0].setze(((-.36,0,1.46),(-.76,.05,1.70),(-.40,.30,2.02))); S.K.rotation_euler = (.80,0,-.05-.45*e(t,tw+.9,tw+1.2)*(1-e(t,tw+1.5,tw+1.8))); c.A.location.z = .04*sin(t*2)
        R.ort(-1.35,-.05,0,.75); R.steh(); R.K.rotation_euler = (.35*e(t,.2,.5),0,.15*sin(t*13)*e(t,.3,.5)*(1-e(t,tw-.2,tw))*0+.0); R.strähne.rotation_euler = (0,1.5*raus(t,tw,tw+.15)*(1-.2*sin(t*20)*math.exp(-f*3)),0)
        z = e(t,tw-.15,tw+.25); k(mix((1.7,-5.8,2.4),(.55,-5.9,2.0),z), mix((-.35,0,1.0),(-.40,-.1,1.05),z), 29+4*z, .0, .002+stoss(t,tw,.05), t)
    return u
BAU = {'packen':packen,'auftritt':auftritt,'wette':wette,'knopf':nahe('knopf',(.9,-7.4,0),.05,0,lambda: (gasse(),(lambda c: (Gepaeck(c)(0,.02),c(-1.5,-4.6,0,0,.3)))(Corsa(fahrer=False)))),'stau':stau,'alpen':alpen,'laster':laster,'hafen':hafen,'ham2':ham_innen(lambda: satz('ham2'),hafen_innen),'meer':meer,'insel':insel,'liege':liege,'pointe':pointe,'ham3':nahe('ham3',(0,-2.6,0),.0,4,lambda: (hotelpool(),corsa_im_pool()),True)}
SCHNITTE = [(n,a,b,BAU[n]) for n,a,b in PLAN['schnitt']]
if __name__ == '__main__': werkzeug.haupt(SCHNITTE)
