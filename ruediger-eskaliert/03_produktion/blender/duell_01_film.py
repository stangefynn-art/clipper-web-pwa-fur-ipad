"""Duell 1: Wer ist schneller auf 100? Aufruf wie folge_01_film.py. Schnittplan: ton/plan_duell_01.json"""
import os; os.environ['RUEDI_PLAN'] = 'plan_duell_01.json'
from folge_01_film import *
from folge_02_film import erde_
from wagen import *
from szenen import gisela, sitzen
from corsa_e import CorsaE, M4, abtrennen
Corsa,Bmw = CorsaE,M4
def abendhimmel(st=1.15):
    """Sonnenuntergang aus Farbverläufen: Glut am Horizont hinter den Wagen (+y), oben violett, dazu leuchtende Wolkenstreifen."""
    w = bpy.data.worlds.new('Abend'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N,V = nt.nodes,nt.links.new; bg = next(n for n in N if n.type == 'BACKGROUND'); bg.inputs[1].default_value = st; co = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); V(co.outputs['Generated'],sp.inputs[0])
    def ramp(st_):
        n = N.new('ShaderNodeValToRGB'); c = n.color_ramp
        while len(c.elements) < len(st_): c.elements.new(.5)
        for el,(q,f) in zip(c.elements,st_): el.position = q; el.color = (*f,1)
        V(sp.outputs[2],n.inputs[0]); return n
    a = ramp(((0,(1.0,.46,.14)),(.10,(1.0,.34,.13)),(.26,(.72,.24,.24)),(.50,(.27,.16,.34)),(1,(.07,.08,.24)))); b = ramp(((0,(.66,.40,.36)),(.12,(.50,.32,.38)),(.35,(.25,.22,.42)),(.65,(.12,.13,.32)),(1,(.06,.08,.24))))
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.6; mr.inputs['From Max'].default_value = .7; V(sp.outputs[1],mr.inputs[0]); mi = N.new('ShaderNodeMixRGB'); V(mr.outputs[0],mi.inputs[0]); V(b.outputs[0],mi.inputs[1]); V(a.outputs[0],mi.inputs[2])
    ma = N.new('ShaderNodeMapping'); ma.inputs['Scale'].default_value = (1.3,1.3,9); V(co.outputs['Generated'],ma.inputs[0]); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.2; no.inputs['Detail'].default_value = 6; V(ma.outputs[0],no.inputs['Vector']); wr = N.new('ShaderNodeMapRange'); wr.inputs['From Min'].default_value = .52; wr.inputs['From Max'].default_value = .70; wr.inputs['To Max'].default_value = .75; V(no.outputs[0],wr.inputs[0]); wo = N.new('ShaderNodeMixRGB'); V(wr.outputs[0],wo.inputs[0]); V(mi.outputs[0],wo.inputs[1]); wo.inputs[2].default_value = (1.0,.52,.34,1); V(wo.outputs[0],bg.inputs[0])
def abend(nacht=False):
    """Tiefe Abendsonne die Straße entlang, nasser Asphalt mit Pfützen."""
    abendhimmel(); LI = sonne((0,0,0),8.5,(1,.62,.32),.02); LI.rotation_euler = Vector((.05,.90,-.34)).to_track_quat('-Z','Y').to_euler()
    m = foto('m_asphalt','asphalt_02',4.0,(.62,.62,.66),.30,1.0,.45,0,False,1.0); nt = m.node_tree; N,V = nt.nodes,nt.links.new; ro = principled(m).inputs['Roughness']; alt = ro.links[0].from_socket; co = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .38; n.inputs['Detail'].default_value = 4; V(co.outputs['Object'],n.inputs['Vector']); k = N.new('ShaderNodeMapRange'); k.inputs['From Min'].default_value = .42; k.inputs['From Max'].default_value = .62; k.inputs['To Min'].default_value = .10; k.inputs['To Max'].default_value = .62; V(n.outputs[0],k.inputs[0]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; V(alt,mu.inputs[0]); V(k.outputs[0],mu.inputs[1]); V(mu.outputs[0],ro)
TAGLICHT = stadt.licht; stadt.licht = abend
def tags(f):
    """Baut eine Szene bei Tageslicht. Das Duell selbst spielt abends."""
    stadt.licht = TAGLICHT; f(); stadt.licht = abend
def stadt_(frei=()):
    """Innenstadt zum Fahren, Richtung -y. frei: (Seite, von, bis) ohne geparkte Autos."""
    strasse(46,-165); A = autos(); L = [(j,3.35,30-j*7.0,0) for j in range(26)]+[(j+2,-3.35,33-j*6.4,pi) for j in range(28)]; parker(A,[q for q in L if not any(q[1]*s > 0 and a < q[2] < b for s,a,b in frei)]); weg(A); return passanten(leute(),GEHER)
def rollator(e):
    g = gelenk('Rollator',e,(0,-.62,0)); m = mat('chrom',(.5,.5,.52),.2); r = mat('reifen',(.02,.02,.024),.8); R = []
    for s in (-1,1): schlauch([(s*.30,.34,1.02),(s*.30,.20,1.04),(s*.30,-.22,.16)],.03,m,g); schlauch([(s*.30,.12,.85),(s*.30,.34,.16)],.03,m,g); R += [zylinder((s*.30,y,.12),.12,.06,r,g,(0,pi/2,0),.01) for y in (-.24,.36)]
    quader((0,.02,.62),(.56,.30,.04),farbe('rot'),g,.01); quader((0,-.14,.78),(.50,.22,.26),farbe('tuerkis'),g,.04); return R
def motor(e):
    """Rasenmähermotor auf der Haube und Messerkasten vor der Stoßstange."""
    g = gelenk('Motor',e,(0,-1.50,1.22)); r = farbe('rot'); m = mat('chrom',(.5,.5,.52),.2); quader((0,0,.20),(.72,.62,.34),r,g,.08); [quader((0,0,.42+.05*i),(.50,.46,.022),m,g,0) for i in range(5)]; zylinder((0,0,.72),.24,.10,r,g,bevel=.03); ZU = gelenk('Zug',g,(.18,0,.72)); kugel((0,0,0),(.07,.05,.05),farbe('orange'),ZU); schlauch([(-.30,.10,.45),(-.52,.14,.60),(-.60,.16,.95)],.065,m,g)
    K = gelenk('Messer',e,(0,-2.95,.34)); zylinder((0,0,0),.78,.26,r,K,bevel=.06); zylinder((0,0,.16),.30,.10,mat('dunkel',DUNKEL,.15),K); M = gelenk('Blatt',K,(0,0,-.17)); quader((0,0,0),(1.7,.14,.02),m,M,0); [quader((s*.35,.55,.06),(.08,.7,.08),m,K,.01) for s in (-1,1)]; return g,M,ZU
def dachturbine(c): g,F,fl = turbine(c.A,(0,.62,2.78),1.0); [quader((s*.42,.15+.8*i,2.00),(.09,.09,.5),mat('chrom',(.5,.5,.52),.2),c.A,.01) for s in (-1,1) for i in (0,1)]; return g,F,fl
def feuerkulisse():
    strasse(46,-165); A = autos(); parker(A,[(j,3.35,30-j*7.0,0) for j in range(7)]+[(j+2,-3.35,33-j*6.4,pi) for j in range(7)]); weg(A); c = Corsa(); g,F,fl = dachturbine(c); return c,lambda t: (c(-.2,-5.6,t,0),setattr(c.A,'rotation_euler',(.008*sin(t*71),.008*sin(t*83),0)),F.__setattr__('rotation_euler',(0,t*30,0)),fl(t,.5,2.4))
class Fahrt:
    """Kopf an Kopf durch die Stadt. f(t, dc, db): dc/db = Vorsprung(t) von Corsa und BMW (negativ = weiter vorn). f.Y(t) = Mitte des Rennens."""
    def __init__(s, v=42, y0=36, xc=1.25, xb=-1.25):
        s.v,s.y0,s.xc,s.xb = v,y0,xc,xb; s.P = stadt_(((1,-200,60),(-1,-200,60))); s.c = Corsa(); s.tg,s.TF,s.fl = dachturbine(s.c); s.b = Bmw(); s.AU = auspuff(s.b); s.s1,s.s2 = Spur(),Spur((.66,.62,.70),(.45,.10,1.0)); s.FL = flaeche((0,0,-50),(0,1,-50),0,1.6,(1,.82,.66))
    def Y(s, t): return s.y0-s.v*t
    def __call__(s, t, dc=lambda t: 0, db=lambda t: 0, flamme=3.4, an=1):
        Y = s.Y(t); s.yc,s.yb = Y+dc(t),Y+db(t); s.P(t,Y); s.c(s.xc,s.yc,t,s.v,.012*sin(t*5)); s.b(s.xb,s.yb,t,s.v,.012*sin(t*6+1)); s.c.A.rotation_euler = (-.012,.010*sin(t*9),0); s.b.A.rotation_euler = (-.010,.008*sin(t*8+2),0); s.TF.rotation_euler = (0,t*60,0); s.fl(t,1,flamme); s.AU(t,.55+.15*sin(t*31)); s.s1(t,lambda q: s.Y(q)+dc(q),s.xc,s.v,an); s.s2(t,lambda q: s.Y(q)+db(q),s.xb,s.v,an); s.c.F.strähne.rotation_euler = (.4+.2*sin(t*47),0,0); s.aufheller((.3,Y-6.5,4.6),(0,Y,.9),190); return Y
    def aufheller(s, ort, ziel, energie=240):
        """Weiches Licht, das mit der Kamera mitfährt, damit der schwarze Wagen Form bekommt."""
        s.FL.location = ort; s.FL.rotation_euler = (Vector(ziel)-Vector(ort)).to_track_quat('-Z','Y').to_euler(); s.FL.data.energy = energie
    def innen(s, wer, an, *a): (s.c if wer == 'c' else s.b).innen(False) if not an else None; return (s.c if wer == 'c' else s.b).innen(an,*a) if an else None
def schnitt_(t, *zeiten):
    """Nummer der laufenden Einstellung innerhalb einer Szene."""
    Kam.nr = sum(t >= z for z in zeiten); return Kam.nr
def greif(W, q, punkt, zz=None):
    """Rechte Hand vom Lenkrad zum Punkt im Wagen. q = 0..1"""
    F = W.F.w; f = F.scale[0]; punkt = (punkt[0],punkt[1]+.075,punkt[2]-.015); h = tuple((punkt[i]-F.location[i])/f for i in range(3)); a = W.F.arme[0]; lk = ((-.38,-.02,1.26),(-.62,-.40,1.12),(-.27,-.80,1.40)); a.setze(armmix(lk,((-.38,-.02,1.26),(-.66,-.26,1.42),h),q))
def hebelblick(k, W, t, w=.010, zoom=0, dx=0):
    if not hasattr(W,'LH'): W.LH = flaeche((.45,.15,1.42),(.02,-.30,.80),32,.35,(1,.80,.62)); W.LH.parent = W.A
    p,z = W.blick('hebel'); z = (z[0]-.06,z[1],z[2]+.03); k(mix(p,z,.06+zoom),z,20,.03*sin(t*3)+dx,w,t)
def rad_nah(k, x, y, seite, t, vorn=True, dist=1.75, w=.02):
    """Ganz tief neben dem Rad, Fahrbahn rast durch."""
    yr = y+(-1.45 if vorn else 1.55); k((x+seite*dist,yr-2.3,.36),(x+seite*.8,yr+.10,.66),21,.05*seite,w,t)

def sofa_(e, f=(.62,.16,.06)):
    m = mat('sofa_g',f,.8); quader((0,0,.28),(1.9,.80,.34),m,e,.08); quader((0,.34,.62),(1.9,.24,.62),m,e,.09); [quader((s*.86,0,.48),(.24,.80,.42),m,e,.09) for s in (-1,1)]
_Spur = Spur
class Spur(_Spur):
    """Wie in wagen.py, aber der Rauch besteht aus vielen großen, fast durchsichtigen Schwaden statt aus Kugeln."""
    def __init__(s, farbe_=(.70,.66,.64), glutf=(1,.30,.04), n=34, funken=22, hinten=2.3):
        super().__init__(farbe_,glutf,n*2,funken,hinten); m = dunst('schwaden%.2f'%farbe_[0],farbe_,.17); [o.data.materials.__setitem__(0,m) for o,*_ in s.D]; s.D = [(o,p,b,c*1.75) for o,p,b,c in s.D]
def jet(e, ort, r=.07):
    """Flamme nach +y: viele gestreckte Körper ineinander. f(t, an, Länge)"""
    g = gelenk('Jet',e,ort); L = [(kugel((0,0,0),1,glut('jetfl%d'%(i//3),((1,.62,.20),(1,.38,.06),(1,.20,.02),(1,.09,.01))[min(3,i//3)],(2.6,2.3,2.2,2.0)[min(3,i//3)]),g),i/11) for i in range(12)]; ph = ort[0]*40
    def f(t, an=1, l=1.2):
        for o,q in L: w = r*.5*q; k = max(.001,r*(1.15*(1-q)**.7+.10)*min(1,an*2)*(1+.12*sin(t*61+q*19+ph))); o.location = (w*sin(t*43+q*6+ph),l*q*an,w*sin(t*51+q*7)); o.scale = (k,max(.001,(.12+.16*l)*an),k)
    return f
def auspuff(b):
    J = [jet(b.A,(x,2.60,.36),.10) for x in (-.62,-.46,.46,.62)]; return lambda t, an=1, l=1.5: [j(t+.1*i,max(0,an)*(1+.15*sin(t*37+i*2)),l) for i,j in enumerate(J)]
def lacht(F, t, an=1, tief=-.16):
    """Arrogantes Lachen: Kopf im Nacken, Schultern wippen."""
    h = abs(sin(t*9.5)); F.mund((.30+.65*h)*an,.95*an,.25*(1-an)+.5*(1-an)); F.K.rotation_euler[0] = tief*an+.05*h*an; F.K.location.z = 2.02+.025*h*an
class Ding:
    """Kurzer Lichtstern auf Sultans Brille."""
    def __init__(s): s.o = [quader((0,0,0),(.03,.02,.5),leucht('blinkstern',(1,.93,.7),25),None,0) for _ in (0,1)]
    def __call__(s, F, t, t0, dreh=0, gr=1):
        b = math.exp(-((t-t0)/.10)**2); bpy.context.view_layer.update(); p = F.K.matrix_world@Vector((.16,-.52,.10)); [(setattr(o,'location',p),setattr(o,'rotation_euler',(0,i*pi/2+.4+t*2,dreh)),setattr(o,'scale',(max(.001,b*gr),)*3)) for i,o in enumerate(s.o)]
def licht_an(L, ort, ziel, en): L.location = ort; L.rotation_euler = (Vector(ziel)-Vector(ort)).to_track_quat('-Z','Y').to_euler(); L.data.energy = en
FX,FY = .6,7.70
def erker():
    """Rüdigers Fenster im ersten Stock mit Kissen, Blumenkasten und Rollladen. Gibt (Rüdiger, Rollladen) zurück."""
    g = gelenk('Erker',None,(FX,FY,2.55)); cr = farbe('creme'); quader((0,-.04,1.68),(1.75,.06,1.75),farbe('zimmer'),g,0); [quader((s*.95,-.45,1.62),(.15,.92,2.0),cr,g,.02) for s in (-1,1)]; quader((0,-.46,2.66),(2.25,1.05,.20),cr,g,.03); quader((0,-.44,.72),(2.10,1.02,.20),cr,g,.03); quader((0,-.30,.36),(1.6,.60,.55),cr,g,.05); quader((0,-.52,2.84),(2.45,1.25,.10),farbe('ziegel'),g,.02)
    quader((0,-1.10,.62),(1.90,.28,.28),mat('kasten',(.42,.18,.06),.7),g,.02); [(setattr(q,'parent',g),setattr(q,'location',(-.75+.3*i,-1.12,.80)),setattr(q,'scale',(.60,)*3)) for i in range(6) for q in (busch(((.85,.07,.05),(.95,.42,.04),(.90,.86,.80))[i%3],8+i,110,.05),)]
    k_ = mat('kissen',(.72,.10,.08),.9); kugel((0,-.66,.92),(.72,.30,.13),k_,g); [ring((x,-.66,.92),.215,.012,cr,g,(0,pi/2,0),(.62,1.38,1)) for x in (-.34,0,.34)]
    R = ruediger(0,.35); R.w.scale = (.80,)*3; R.ort(FX,FY-.43,2.78,0); [a.setze(((a.s*.40,0,1.24),(a.s*.66,-.34,1.02),(a.s*.16,-.74,1.02))) for a in R.arme]
    ro = gelenk('Rollo',g,(0,-.97,2.56)); [quader((0,0,-.05-.105*i),(1.78,.05,.095),mat('rollo',(.66,.62,.52),.6),ro,.012) for i in range(18)]; ro.scale = (1,1,.001); return R,ro
def strasse_b(rz=pi/2): return rz
def fenster():
    """Ruhiger Anfang: Haus, Corsa, dann ran ans Fenster."""
    tags(lambda: gasse(False)); R,ro = erker(); D = DA['fenster']; s1 = satz('fenster',1); c = Corsa(fahrer=False); c(3.6,-5.1,0,0,pi/2); V = taube((FX+.72,FY-.86,3.38),-.3); k = Kam(28); F = flaeche((FX-1.6,FY-5,5.2),(FX,FY-.4,4.3),170,1.8,(1,.90,.80))
    def u(t):
        ro.hide_render = True; z = e(t,.75,1.35); R.K.rotation_euler = (.16+.03*sin(t*1.3),0,.28*(e(t,1.5,1.8)-e(t,2.3,2.6))); V.rotation_euler[2] = -.3+.7*(t > s1+.35)-.5*(t > s1+.8); k(mix(mix((-2.6,-10.3,1.9),(-2.2,-9.6,1.9),t),(FX-.35,FY-4.5+.35*e(t,1.3,D),4.20),z), mix((1.5,0,2.0),(FX+.02,FY-.5,4.10),z), 25+15*z, 0, .003, t)
    return u
def auftritt():
    """Der BMW driftet vors Haus. Standbild, Strahlen, Name, Ding. Dann Fahrt um den Wagen, dann das Lachen nach oben."""
    tags(lambda: gasse(False)); D = DA['sultan']; s0,s1,s2 = (satz('sultan',i) for i in range(3)); tf = s0-.10; z1 = s1-.08; z2 = s2-.08; b = Bmw(); co = Corsa(fahrer=False); co(6.6,-5.1,0,0,pi/2); R,ro = erker(); AU = auspuff(b); ST = ueberstrahl(None,9.5); sp = Spur((.66,.62,.70),(.45,.10,1.0),44,24,2.2); F = flaeche((0,0,0),(0,1,0),0,1.6,(1,.95,.9)); F.visible_glossy = False; di = Ding(); k = Kam(30); xb = lambda t: -2.6-34*(1-raus(t,.15,tf)); dr_ = lambda t: .85*sin(pi*min(1,raus(t,.15,tf)**2.2))
    def u(t):
        n = schnitt_(t,z1,z2); T_ = min(t,tf); q = raus(T_,.15,tf); b(xb(T_),-5.5-.9*dr_(T_),T_,26*(1-q),pi/2+dr_(T_),0,-.06*sin(q*pi)); AU(t,.0); F_ = b.F
        for o,p,d_,s_ in sp.D: r = max(0,min(1,(T_-.1-p*1.1)/.8)); o.location = (xb(.1+p*1.1)-2.0,-5.9+.7*d_,.15+.8*r*s_*3); o.scale = (max(.001,s_*(.6+2.4*r)*(1-r)**.5*1.5) if 0 < r < 1 else .001,)*3
        [setattr(o,'scale',(.001,)*3) for o,*_ in sp.F]; [setattr(o,'scale',(.001,)*3) for L in sp.G for o in L]
        b.WS.hide_render = t > tf-.4; b.haltung(e(t,tf-.15,tf+.12)); la = e(t,s2-.05,s2+.2); F_.K.rotation_euler = (-.10*e(t,tf,tf+.2),0,.3+.95*e(T_,tf-.3,tf)); lacht(F_,t,la,-.30); R.K.rotation_euler = (.30,0,-.35)
        p = raus(t,tf,tf+.16); a = 1-e(t,z1-.18,z1-.02); ST.location = (-2.6,-7.4,1.7); ST.rotation_euler = (0,.35*t,0); ST.scale = (max(.001,p*a),)*3; di(F_,t,tf+.62 if n == 0 else s2+1.05,0,1); bpy.context.view_layer.update(); kw = b.F.K.matrix_world.translation; licht_an(F,(kw.x-.8,kw.y+2.4,kw.z+.9),kw,110*(p*a if n == 0 else .7)); z = raus(t,tf,tf+.14)
        if n == 0: na = (kw.x-.30,kw.y+2.25-.25*e(t,tf+.14,z1),kw.z+.02); k(mix(mix((2.6,-2.3,1.5),(1.9,-2.0,1.4),e(t,0,tf)),na,z), mix((xb(T_)*.55-1,-5.6,1.0),(kw.x-.02,kw.y,kw.z-.14),z), 27+8*z, .05*p*a, .05*math.exp(-(t-tf)*7) if t >= tf else .008, t)
        elif n == 1: q = e(t,z1-.2,z2+.2); k(mix((2.6,-2.9,.55),(.5,-2.25,.75),q), mix((-1.2,-5.3,.75),(-2.0,-5.3,.80),q), 27, -.05, .003, t)
        else: q = e(t,z2,D); k((kw.x+1.0-.25*q,kw.y+2.0-.45*q,kw.z-.06), (kw.x-.05,kw.y,kw.z-.10), 36, -.06, .004, t)
    return u
def plan_():
    """Rüdiger schaut vom BMW zum Corsa, verzieht keine Miene und lässt den Rollladen runter."""
    tags(lambda: gasse(False)); R,ro = erker(); b = Bmw(); b(-2.6,-5.5,0,0,pi/2); b.WS.hide_render = True; b.haltung(1); auspuff(b)(0,0); c = Corsa(fahrer=False); c(3.6,-5.1,0,0,pi/2); D = DA['plan']; s0 = satz('plan'); z1 = s0+.75; z2 = s0+2.15; tr = D-.42; k = Kam(40); F = flaeche((FX-1.6,FY-5,5.2),(FX,FY-.4,4.3),170,1.8,(1,.90,.80)); b.F.K.rotation_euler = (-.2,0,1.2)
    def u(t):
        n = schnitt_(t,z1,z2); lacht(b.F,t,1,-.3); R.K.rotation_euler = (.24,0,-.45*(1-e(t,z2+.1,z2+.4))+.40*e(t,z2+.1,z2+.4)*(1-e(t,tr-.3,tr-.1))); r = rein(t,tr,tr+.16); ro.scale = (1,1,max(.001,r)); [setattr(o,'hide_render',r <= 0) for o in ro.children]
        if n == 1: q = e(t,z1+.55,z1+1.0); k((FX,FY-1.55,5.0), mix((-2.0,-5.3,.6),(2.9,-5.1,.6),q), 27, 0, .004, t)
        else: k((FX-.25,FY-3.9+.5*e(t,0,D),4.15), (FX,FY-.5,4.13), 42, 0, .002+stoss(t,tr+.15,.05), t)
    return u
def test():
    """Corsa kriecht durch die Stadt. Innen: höchst konzentriert, draußen überholt Gisela mit dem Rollator."""
    P = stadt_(); D = DA['test']; c = Corsa(); s1,s2 = satz('test',1),satz('test',2); G = gisela(True); RO = rollator(G.w); k = Kam(30); y = lambda t: -.10*max(0,t)**1.9
    def u(t):
        Y = y(t); n = schnitt_(t,s1-.05,s2-.05); P(t,Y); c(-1.0,Y,t,.38*t); c.A.rotation_euler = (-.015+.006*sin(t*37),.008*sin(t*29),0); inn = n == 1; q = e(t,s1,s2-.2)
        gy = 7.5 if t < s1 else mix((y(s1)+4.4,0,0),(y(s2)-1.1,0,0),(t-s1)/(s2-s1))[0]; gy = gy if t < s2 else y(s2)-1.1-2.3*(t-s2); G.ort(1.25,gy,0,0); geh(G,t,2.1); [a.setze(((a.s*.42,0,1.16),(a.s*.52,-.14,1.05),(a.s*.34,-.36,1.14))) for a in G.arme]; G.K.rotation_euler = (0,0,-.9*e(t,s1+1.1,s1+1.5)*(1-e(t,s2+.5,s2+.9)))
        bl = e(t,s1+1.5,s1+1.8); c.haltung(0); c.F.K.rotation_euler = (.05,0,(.95*bl if inn else .55*(t >= s2)*(1-e(t,s2+1.2,s2+1.5)))); z = c.innen(inn,(-.66,-1.06,-.28),(.22,.1,-.50))
        if inn: k(z[0],z[1],19-1*q,.02,.006,t)
        elif n == 0: k(mix((2.0,-7.6,.85),(1.5,-7.3,.75),e(t,0,s1)), (-.75,Y-.5,1.0), 25, -.04, .004, t)
        else: k((.35,Y-6.6,1.20), (.15,Y,1.25), 26, .0, .004, t)
    return u
def vier():
    """Der BMW schießt zwischen Corsa und Gisela durch."""
    P = stadt_(((-1,-32,6),)); D = DA['vier']; c = Corsa(); G = gisela(True); rollator(G.w); b = Bmw(); AU = auspuff(b); sp = Spur((.66,.62,.70),(.45,.10,1.0)); k = Kam(25); s0 = satz('vier'); tv = s0+.30; yb = lambda t: -58*(t-tv); y = lambda t: -14-.9*t
    def u(t):
        Y = y(t); d = t-tv; P(t,Y); w = math.exp(-max(0,d)*3.2)*(d > 0); c(-2.35,Y,t,2,0,0,.16*w*sin(d*19)); G.ort(2.55,Y-1.0,0,.9*w*sin(d*13)); geh(G,t,2.1); [a.setze(((a.s*.42,0,1.16),(a.s*.52,-.14,1.05),(a.s*.34,-.36,1.14))) for a in G.arme]; G.K.rotation_euler = (-.15*w,0,0); YB = Y-58*d; b(-.05,max(-150,YB),t,58); AU(t,.0); sp(t,lambda q: max(-150,y(q)-58*(q-tv)),-.05,58,1.2); c.F.K.rotation_euler = (.03,0,.15+.25*e(d,.25,.5)); c.F.strähne.rotation_euler = (.3+1.1*w,0,0); b.F.K.rotation_euler = (-.14,0,0)
        k((1.42,Y-6.2,.55), (.05,Y,1.05), 21, .05*w, .004+.10*w, t)
    return u
def garage(nacht=False):
    """Rüdigers Garage: Backstein, Werkzeugwand, Regale. Hinten (+y) ist das Tor. Gibt (Tor, Lampen) zurück."""
    stadt.licht(); zi = foto('g_ziegel','red_brick_03',2.0,(.95,.80,.70),.7,1.15,.3); be = foto('m_beton','granite_tile',5.0,(.80,.78,.74),.3,1.6,.12,0,False,.6); quader((0,-2.5,-.05),(8,12,.1),be,None,0); [quader((s*3.8,-2.5,1.8),(.2,12,3.6),zi,None,0) for s in (-1,1)]; quader((0,-2.5,3.65),(8,12,.1),mat('g_decke',(.42,.40,.38),.9),None,0); [quader((s*3.3,3.4,1.8),(1.0,.2,3.6),zi,None,0) for s in (-1,1)]; quader((0,3.4,3.35),(8,.2,.6),zi,None,0)
    T = gelenk('Tor',None,(0,3.36,1.52)); [quader((0,0,-1.27+.51*i),(5.6,.09,.49),farbe('tuerkis'),T,.025) for i in range(6)]; quader((0,-.07,-.9),(.5,.05,.06),farbe('metall'),T,.01); N = Netze(); rn = random.Random(4)
    for s in (-1,1):
        N.q((s*3.66,-1.2,2.05),(.06,4.6,1.5),'holz')
        for i in range(9): y = -3.1+.48*i; f = ('rot','orange','metall','gelb','tuerkis')[i%5]; N.q((s*3.58,y,2.25),(.05,.07,.55),f); N.q((s*3.58,y,1.92 if i%2 else 2.55),(.06,.24 if i%3 else .14,.12),'metall')
        for z in (.55,1.10): N.q((s*3.42,1.5,z),(.55,2.0,.06),'holz'); [N.z((s*3.40,.75+.30*i,z+.19),.11,.30,('rot','gelb','blau','creme','orange')[(i+int(z*3))%5],14) for i in range(6)]
        [N.q((s*3.42,y,.60),(.50,.06,1.2),'holz') for y in (.5,2.5)]
    [N.z((-3.15,-4.6,.12+.24*i),.36,.22,'schiefer',20) for i in range(4)]; N.fertig(None,.008); LA = [flaeche((x,y,3.5),(x*.7,y,0),150,1.2,(1,.90,.74)) for x,y in ((-1.3,-3.0),(1.3,.6))]; [quader((x,y,3.56),(.16,1.3,.06),leucht('roehre',(1,.94,.82),7),None,.01) for x,y in ((-1.3,-3.0),(1.3,.6))]; return T,LA
def maeher():
    """Rüdiger zieht am Seil, der Motor läuft, dann mäht der Corsa Werkbank und Farbeimer."""
    garage(); c = Corsa(); g,M,ZU = motor(c.A); D = DA['maeher']; s1 = satz('maeher',1); z1 = s1-.10; ta = s1+.05; an0 = z1-.75; R = ruediger(1,.35); k = Kam(25); rn = random.Random(3); hz = farbe('holz'); SEIL = quader((0,0,0),(.016,1,.016),farbe('creme'),None,0)
    BK = gelenk('Bank',None,(.55,-5.0,0)); [quader((x,y,.40),(.10,.10,.80),hz,BK,.01) for x in (-.85,.85) for y in (-.25,.25)]; PL_ = quader((0,0,.84),(2.1,.75,.09),hz,BK,.02); EI = [(zylinder((0,0,0),.13,.28,farbe(f),None,bevel=.02),x,i) for i,(x,f) in enumerate(((-.75,'rot'),(-.35,'gelb'),(.05,'blau'),(.45,'orange'),(.82,'tuerkis')))]; SP = [(quader((0,0,0),(rn.uniform(.03,.10),rn.uniform(.10,.34),.03),hz,None,0),rn.uniform(-1,1),rn.uniform(.4,1.4),rn.random()) for _ in range(70)]; KL = [(kugel((0,0,0),1,farbe(f)),rn.uniform(-1,1),rn.uniform(.5,1.3),rn.random()) for f in ('rot','gelb','blau','orange','tuerkis') for _ in range(7)]; RA = [(kugel((0,0,0),1,dunst('abgas',(.30,.29,.28),.22)),i/12) for i in range(12)]
    yc = lambda t: -2.2*raus(t,ta,ta+1.5); tc = ta+.25
    def u(t):
        n = schnitt_(t,z1); an = e(t,an0,an0+.12); Y = yc(t); w = an*.014; c(0,Y,t,3*(t > ta)); c.A.location.z += w*sin(t*75); c.A.rotation_euler = (.014*an*sin(t*61),.014*an*sin(t*83),0); g.rotation_euler = (0,.05*an*sin(t*90),0); M.rotation_euler = (0,0,t*47*an); c.F.zeige(n == 1); c.haltung(0); c.F.K.rotation_euler = (.04,.03*sin(t*50)*an,-.1); R.zeige(n == 0); z = e(t,an0-.45,an0-.15)-e(t,an0+.05,an0+.5); ZU.location = mix((.18,0,.72),(.80,-.10,1.05),z); ZU.scale = (1.6,)*3
        R.ort(1.42,-2.0,0,-1.15+.15*z); R.steh(); R.w.rotation_euler[1] = 0; bpy.context.view_layer.update(); h = R.w.matrix_world.inverted()@ZU.matrix_world.translation; h = Vector(h); s_ = Vector((.40,0,1.24)); q_ = h-s_; h = s_+q_*min(1,1.05/max(.01,q_.length)); R.arme[1].setze((tuple(s_),tuple((s_+h)/2+Vector((.10,0,-.14))),tuple(h))); R.arme[0].setze(STEH_L); R.K.rotation_euler = (.25,0,-.15); p0 = c.A.matrix_world@Vector((.18,-1.5,1.94)); p1 = ZU.matrix_world.translation; d = p1-p0; SEIL.location = (p0+p1)/2; SEIL.rotation_euler = d.to_track_quat('Y','Z').to_euler() if d.length > .02 else (0,0,0); SEIL.scale = (1,max(.01,d.length),1); SEIL.hide_render = n == 1
        r = max(0,t-tc); PL_.location = (.2*r,-1.2*r,.84+3.2*r-3.6*r*r if r < 1.1 else .2); PL_.rotation_euler = (3.5*r,.9*r,.5*r)
        for o,x,i in EI: q = max(0,t-tc-.06*i); o.location = (.55+x*(1+1.3*q),-5.0-1.6*q*(1 if i%2 else .5),1.03+3.6*q-4.4*q*q); o.rotation_euler = (7*q,5*q*x,0); o.scale = (1 if o.location.z > .1 else .001,)*3
        for o,a,h_,p in SP: q = (t-tc)*1.25-p*1.1; q = q%.9 if 0 < q < 2.6 else 0; o.location = (.3+a*(.5+2.4*q),-3.1+Y*.9-2.6*q*h_,.5+4.2*h_*q-5.0*q*q); o.rotation_euler = (9*q+p*6,7*q*a,p*9); o.scale = (1 if q > 0 and o.location.z > .03 else .001,)*3
        for o,a,h_,p in KL: q = max(0,t-tc-.10-.3*p); o.location = (.4+a*(.4+2.6*q),-4.8-2.1*q*h_,1.0+3.4*h_*q-4.6*q*q); o.scale = ((.05,.05,.09) if q > 0 and o.location.z > .03 else (.001,)*3)
        for o,p in RA: r = (t/.7+p)%1; o.location = (-.60-.2*r,Y-1.3+.6*r,2.15+1.0*r); o.scale = (max(.001,an*(.08+.26*r)*(1-r)**.5),)*3
        if n == 0: k(mix((-1.9,-6.2,1.75),(-1.3,-5.6,1.65),e(t,0,z1)), (.55,-1.4,1.45), 24, 0, .003+.008*an, t)
        else: k(mix((-1.7,-7.7,1.15),(-1.5,-7.2,1.35),e(t,z1,D)), mix((.25,-3.2,1.05),(.2,-3.4,1.2),e(t,z1,D)), 23, .03*sin(t*9), .018, t)
    return u
def rbdose():
    """Dose: 3D-Modell von martin_dalm (CC BY, siehe quellen.md), Höhe 0,34, Mitte im Ursprung, Öffnung oben."""
    from m4 import MODELLE
    vor = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(MODELLE/'dose.glb')); neu_ = [o for o in bpy.data.objects if o not in vor]; bpy.context.view_layer.update(); O = [o for o in neu_ if o.type == 'MESH']
    for o in O: M = o.matrix_world.copy(); o.parent = None; o.data.transform(M); o.matrix_world.identity()
    [bpy.data.objects.remove(o) for o in neu_ if o not in O]; V = [v.co for o in O for v in o.data.vertices]; lo = [min(v[i] for v in V) for i in range(3)]; hi = [max(v[i] for v in V) for i in range(3)]; a = max(range(3),key=lambda i: hi[i]-lo[i]); f = .36/(hi[a]-lo[a]); mi = Vector([(lo[i]+hi[i])/2 for i in range(3)]); g = gelenk('RB')
    for o in O:
        for v in o.data.vertices: q = (v.co-mi)*f; v.co = q if a == 2 else Vector((q.x,-q.z,q.y)) if a == 1 else Vector((-q.z,q.y,q.x))
        o.parent = g
    return g
def dose():
    """Sultan gießt durch den Trichter direkt in den Tank. Danach kommt Feuer aus allen vier Rohren."""
    P = stadt_(((1,-14,10),(-1,-14,10))); b = Bmw(fahrer=False); AU = auspuff(b); D = DA['dose']; s1 = satz('dose',1); z1 = s1-.10; S = sultan(1.0); dz = rbdose(); DL = []
    for x,y,l in ((-2.25,-2.55,0),(-2.5,-2.35,0),(-2.05,-2.75,1)):
        g = gelenk('Leer',None,(x,y,.18 if not l else .07)); [(lambda c: (bpy.context.scene.collection.objects.link(c),setattr(c,'parent',g)))(o.copy()) for o in dz.children]; g.rotation_euler = (pi/2 if l else 0,0,x*7); DL.append(g)
    TX,TY,TZ = -1.12,-1.52,1.06; tr = mat('trichter',(.95,.42,.04),.35); n = 28; TR = gelenk('Trichter',None,(TX-.02,TY,TZ)); netz([(r*cos(2*pi*i/n),r*sin(2*pi*i/n),z) for r,z in ((.17,.13),(.035,0),(.030,-.14)) for i in range(n)],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in (0,1) for i in range(n)],tr,TR); TR.rotation_euler = (0,-.35,0); quader((-1.085,TY,.96),(.03,.24,.24),mat('dunkel',DUNKEL,.15),None,.03); quader((-1.19,TY+.16,.96),(.22,.03,.24),mat('lack_dk',(.006,.006,.008),.15),None,.02)
    sa = leucht('saft_rb',(1,.62,.06),1.6); ST_ = [(kugel((0,0,0),1,sa),i/10) for i in range(11)]; k = Kam(30); F = flaeche((-3.4,-4.6,2.6),(-1.3,-1.5,1.2),140,1.5,(1,.92,.84)); G2 = [(kugel((0,0,0),1,dunst('hitze',(.35,.30,.34),.12)),i/14) for i in range(14)]
    def u(t):
        n_ = schnitt_(t,z1); P(t,0); an = e(t,s1-.05,s1+.10); pf = .5+.5*abs(sin(t*13)); b(0,0,t,0,pi,0,0); b.A.location.z += .012*an*sin(t*80); AU(t,an*(.75+.45*pf),2.1); ho = e(t,.10,.38)
        ang = mix((.5,0,0),(2.18,0,0),ho)[0]; mu_ = Vector((TX+.02,TY-.01,TZ+.30)); ax = Vector((sin(ang),0,cos(ang))); dz.location = mu_-ax*.18+Vector((-.25*(1-ho),0,.10*(1-ho))); dz.rotation_euler = (0,ang,0); dz.scale = (1.15,)*3
        S.ort(-2.02,-1.02,0,1.0); S.steh() if hasattr(S,'steh') else 0; bpy.context.view_layer.update(); I = S.w.matrix_world.inverted(); ha = I@(Vector(dz.location)+Vector((-.06,.11,-.01))); S.arme[0].setze(((-.36,0,1.46),(-.55,-.35,1.25),tuple(ha))); S.arme[1].setze(((.36,0,1.46),(.66,-.06,1.16),(.40,-.20,.96))); S.K.rotation_euler = (.16*(t < z1),0,-.55+.25*sin(t)); S.mund(0,0,.9)
        for i,(o,q) in enumerate(ST_): v = e(t,.30,.45)*(n_ == 0); o.location = (mu_.x+.03*q,mu_.y,mu_.z-.02-.26*q*q-.02*q); o.scale = (max(.001,(.022-.006*q+.003*sin(t*40+i*2))*v),)*2+(max(.001,.034*v),)
        for o,p in G2: r = (t*1.3+p)%1; o.location = (-.5+1.0*(p*7%1),-3.6-2.2*r,.4+.9*r); o.scale = (max(.001,an*(.12+.45*r)*(1-r)**.5),)*3
        if n_ == 0: q = e(t,0,z1); k(mix((-2.9,-4.5,1.75),(-2.15,-3.35,1.45),q), mix((-1.55,-1.35,1.45),(-1.28,-1.50,1.27),q), 31+6*q, 0, .003, t)
        else: q = raus(t,z1,z1+.5); k(mix((2.6,-6.0,.70),(3.3,-6.7,.85),q), (-.05,-2.9,.80), 24, -.04, .008+.02*pf*an, t)
    return u
def turbine_():
    """Probelauf: die Turbine pustet das Garagentor weg. Es landet beim Nachbarn."""
    T,LA = garage(); D = DA['turbine']; s1 = satz('turbine',1); tb = s1-.55; z1 = s1+.05; c = Corsa(fahrer=False); tg,F,fl = dachturbine(c); c(0,-.9,0,0); R = ruediger(1,.3); k = Kam(24); wi = foto('m_wiese','leafy_grass',5.0,(.75,1.15,.40),.8,1.1,.4); quader((0,64,-.12),(166,120,.2),wi,None,0); umland(70,False,8); [landhaus(x,26+(i%2)*2,'putz%d'%(i%6),0) for i,x in enumerate((-24,-12,0,12,24))]; luftdunst()
    NX,NY = 0,17.5; NA = statist((.10,.30,.50),(.35,.22,.10),dick=1.15); m = farbe('weiss'); zylinder((NX+.95,NY-.35,.70),.52,.05,m,None); zylinder((NX+.95,NY-.35,.35),.05,.70,m,None); TA = gelenk('Tasse'); zylinder((0,0,0),.07,.12,farbe('orange'),TA,bevel=.01); quader((NX,NY+.10,.34),(.75,.65,.10),farbe('holz'),None,.02); [quader((NX+a*.3,NY+.1+b*.25,.15),(.07,.07,.34),farbe('holz'),None,0) for a in (-1,1) for b in (-1,1)]; quader((NX,NY+.42,.75),(.75,.08,.85),farbe('holz'),None,.02); BR = [(quader((0,0,0),(.24,.11,.09),foto('g_ziegel','red_brick_03',2.0),None,.01),random.Random(i).uniform(-1,1),random.Random(i+40).uniform(.3,1.2)) for i in range(26)]; WI = [(kugel((0,0,0),1,dunst('staub_g',(.72,.64,.54),.20)),i/18,random.Random(i).uniform(-1,1)) for i in range(18)]; tl = z1+.42; SCH = flaeche((NX-2.5,NY-4.5,3.5),(NX,NY,1.2),90,2,(1,.94,.86))
    def u(t):
        n = schnitt_(t,z1); a = .12*e(t,.2,1.2)+(1-.12)*raus(t,tb,tb+.12); F.rotation_euler = (0,4*t*t+40*max(0,t-tb),0); fl(t,0 if t < tb-.5 else .22 if t < tb else 1,2.6 if t > tb else 1.0); c(0,-.9,t,0); c.A.location.z += .012*a*sin(t*77); w = max(0,t-tb-.06)
        if n == 0: T.location = (0,3.36+34*w,1.52+3.0*w); T.rotation_euler = (1.4*w,.3*w,.2*w)
        else: q = rein(t,z1,tl); r = max(0,t-tl); T.location = mix((-3.4,NY-9,6.5),(NX-1.75,NY+2.0,1.45),q); T.rotation_euler = (2.6*(1-q)+.10+.10*math.exp(-r*5)*sin(r*30),.16,1.8*(1-q)-.12)
        R.ort(-1.95,-2.6,0,.95); R.steh(); wr = 1-e(t,tb-.5,tb-.3); R.arme[1].setze(((.40,0,1.24),(.64,-.34,1.35),(.50+.05*sin(t*9)*wr,-.62,1.72+.08*cos(t*9)*wr))); R.arme[0].setze(STEH_L); R.K.rotation_euler = (-.32*wr,0,.10+.8*(1-wr)); R.strähne.rotation_euler = (-1.0*(t > tb)+.15*sin(t*40)*(t > tb),0,0)
        for o,a_,h in BR: q = w*(n == 0); o.location = (2.6*a_,3.4+9*q*h,.4+2.6*h+2*q-5*q*q); o.rotation_euler = (9*q,7*q*a_,0); o.scale = (1 if q > 0 else .001,)*3
        for o,p,a_ in WI:
            if n == 0: r = (w*1.5-p*.5); o.location = (2.3*a_,3.2+3*max(0,r),.5+1.6*max(0,r)); o.scale = (max(.001,(.25+.9*r)*(1-r)**.6) if 0 < r < 1 else .001,)*3
            else: r = (t-tl)/.8-p*.15; o.location = (NX-1.75+a_*(1.6+.8*max(0,r)),NY+1.7,.15+.5*max(0,r)); o.scale = (max(.001,(.12+.5*r)*(1-r)**.6) if 0 < r < 1 else .001,)*3
        NA.ort(NX,NY,-.02,-.05); sitzen(NA); tr_ = e(t,tl+.45,tl+.75); h_ = mix((.42,-.62,.92),(.16,-.52,1.45),tr_); NA.arme[1].setze(((.42,0,1.16),(.60,-.34,1.0),h_)); NA.arme[0].setze(((-.42,0,1.16),(-.58,-.20,.90),(-.30,-.48,.76))); NA.K.rotation_euler = (-.08*tr_,0,-.35*e(t,tl+.10,tl+.25)*(1-e(t,tl+.35,tl+.45))); bpy.context.view_layer.update(); TA.location = NA.w.matrix_world@Vector((h_[0],h_[1]-.10,h_[2]+.06))
        if n == 0: k(mix((-2.6,-8.0,1.6),(-2.1,-7.3,1.75),e(t,0,tb)), (.0,-.6,1.95), 22, .0, .003+.010*a+stoss(t,tb,.16), t)
        else: k(mix((NX+.5,NY-7.2,1.55),(NX+.3,NY-6.5,1.50),e(t,z1,D)), (NX-.45,NY+.5,1.35), 29, 0, .003+stoss(t,tl,.10), t)
    return u
def schaltbild(W, sechs=True):
    """Ganz normale Schaltkulisse: flache Blende rund um den Hebel, die Gangzahlen sind weiß aufgedruckt. Nichts leuchtet, nichts schwebt."""
    c_,z_,nei = ((.045,-.365),.822,.10) if hasattr(W,'D') else ((.012,-.225),.792,.10); g = gelenk('Kulisse',W.A,(c_[0],c_[1],z_)); g.rotation_euler = (nei,0,pi); bl = mat('blende',(.014,.014,.017),.28); quader((0,0,-.012),(.200,.190,.024),bl,g,.016); quader((0,0,-.026),(.210,.200,.042),mat('blenderand',(.60,.60,.64),.25),g,.018); we = mat('aufdruck',(.92,.92,.94),.5); sl = mat('schlitz',(.0015,.0015,.002),.9); X = (-.060,0,.060)
    [quader((x,0,.0005),(.014,.090,.003),sl,g,0) for x in X]; quader((0,0,.0005),(.134,.014,.003),sl,g,0)
    for i,tx in enumerate(('1','2','3','4','5','6' if sechs else 'R')): schrift(tx,(X[i//2],.070 if i%2 == 0 else -.070,.002),.050,we,g,(0,0,-.45),.0012)
    return g
def kulblick(k, W, t, zoom=0, w=.005, ziel=(0,-.29,.845)):
    """Von schräg oben auf Hebel und Gangzahlen, etwa aus Sicht des Fahrers."""
    hebelblick(k,W,t); bpy.context.view_layer.update(); M = W.A.matrix_world; p = Vector((-.43,.06,1.25)); z = Vector(ziel)+Vector((0,.045,0))*(not hasattr(W,'D'))-Vector((0,.06,0))*hasattr(W,'D'); k(tuple(M@(p+(z-p)*zoom)),tuple(M@z),34,.015*sin(t*3),w,t)
class Hebel:
    """Schalthebel beider Wagen: bewegt Knauf und rechte Hand zusammen."""
    def __init__(s, W, bmw):
        s.W,s.bmw = W,bmw; s.o = [abtrennen(W.D['Plastic'][0],(-.02,-.42,.788),(.12,-.26,.95))] if bmw else [o for o in W.SHO if 'material.006' not in o.name]; s.p = (.045,-.345,.965) if bmw else (.0,-.265,.945)
        if bmw:   # Automatik-Wählhebel des Modells in die Konsole versenken
            import numpy as np
            bpy.context.view_layer.update(); I = W.A.matrix_world.inverted(); fi = set(W.F.w.children_recursive)
            for o in W.A.children_recursive:
                if o.type != 'MESH' or o in fi or o.name.startswith('Knueppel'): continue
                M = np.array(I@o.matrix_world); n = len(o.data.vertices); v = np.empty(n*3,np.float32); o.data.vertices.foreach_get('co',v); v = v.reshape(-1,3); q = v@M[:3,:3].T+M[:3,3]; w = (q[:,0] > -.03)&(q[:,0] < .12)&(q[:,1] > -.43)&(q[:,1] < -.25)&(q[:,2] > .785)&(q[:,2] < .97)
                if w.any(): q[w,2] = .74; R_ = np.linalg.inv(M[:3,:3]); v[w] = (q[w]-M[:3,3])@R_.T; o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
        x,y = (.045,-.365) if bmw else (.012,-.225); g = gelenk('Knueppel',W.A); al = mat('hebelchrom',(.80,.80,.84),.12); zylinder((x,y,.875),.011,.17,al,g); kugel((x,y,.795),(.027,.027,.020),mat('manschette',(.010,.010,.012),.6),g); kugel((x,y,.968),(.033,.033,.036),leucht('knauf',(.40,.10,1),1.3) if bmw else mat('knauf_r',(.95,.42,.04),.3),g)
        for o in s.o+([] if bmw else list(W.SHO)): o.location = (0,0,-9)   # Original-Hebel des Modells verschwindet unter der Straße
        s.o = [g]; s.p = (x,y+.022,.980)
    def __call__(s, greift, d=(0,0,0)): [setattr(o,'location',d) for o in s.o]; s.W.haltung(0); greif(s.W,greift,tuple(a+b for a,b in zip(s.p,d)))
def los():
    """Rote Ampel. Blickduell. Grün, und beide sind weg."""
    from folge_02_film import ampelmast
    P = stadt_(((1,-30,14),(-1,-30,14))); D = DA['los']; s0 = satz('los'); z1 = s0-.10; z2 = z1+.85; z3 = z2+.80; tk = z3+.42; c = Corsa(); tg,F,fl = dachturbine(c); b = Bmw(); AU = auspuff(b); k = Kam(27); A = ampelmast(0,-7.2,pi); gr = [kugel((0,-.27,2.72),(.18,.07,.18),leucht('ampelgruen',(.05,1,.22),9),a) for a in (A,)]; rt_ = [o for a in (A,) for o in a.children if o.data.materials and o.data.materials[0].name.startswith('ampelrot')]; [quader((0,-4.0,.022),(7.2,.35,.012),farbe('strich'),None,0)]; di = Ding(); y = lambda t: 0 if t < tk else -9*(t-tk)-60*(t-tk)**2; s1_,s2_ = Spur(),Spur((.66,.62,.70),(.45,.10,1.0)); GS = [(quader((0,0,0),(.30,1,.02),glut('strasse_gl' if i < 2 else 'strasse_li',(1,.25,.03) if i < 2 else (.45,.10,1),5),None,0),x) for i,x in enumerate((.70,2.50,-2.50,-.70))]; FL = flaeche((0,0,-50),(0,1,-50),0,1.6,(1,.82,.66))
    def u(t):
        n = schnitt_(t,z1,z2,z3); Y = y(t); d = t-tk; go = d > 0; P(min(t,tk),0); an = e(t,z3-.1,tk); c(1.6,Y,t,60*go,0,.05*an if not go else -.05); b(-1.6,Y*1.03,t,60*go,0,.04*an if not go else -.05); c.A.location.z += .012*sin(t*80)*(.4+an)*(not go); b.A.location.z += .008*sin(t*70)*(.4+an)*(not go); F.rotation_euler = (0,8*t*t,0); fl(t,.22+.3*an if not go else 1.2,1.4 if not go else 4.5); AU(t,(.25+.3*an) if not go else 1.2,1.0 if not go else 2.6); [setattr(o,'hide_render',not t > tk-.10) for o in gr]; [setattr(o,'hide_render',t > tk-.10) for o in rt_]
        b.haltung(1-e(t,z3-.1,z3+.1)); b.F.mund(0,0,1); b.F.K.rotation_euler = (-.16,0,(.05-1.0*0)+1.0*e(t,z1+.05,z1+.45)*(1-e(t,z3-.1,z3+.1))); c.haltung(0); c.F.K.rotation_euler = (.02,0,-.95*e(t,z2+.05,z2+.35)*(1-e(t,z3-.1,z3+.1))); c.innen(n == 2); b.innen(n == 1); di(b.F,t,z1+.62 if n == 1 else -9,0,.45); licht_an(FL,(.3,Y-5.5,4.2),(0,Y,.9),170)
        for s_,x in ((s1_,1.6),(s2_,-1.6)): s_(t,lambda q: y(q) if q > tk-.5 else 300,x,40,1.2 if 0 < d < 1.5 else 0)
        L = min(140,max(.01,-Y)); [(setattr(o,'location',(x,1.5-L/2,.03)),setattr(o,'scale',(1 if go else .001,L,1))) for o,x in GS]
        if n == 0: k(mix((-.1,8.4,.95),(.0,7.8,1.0),e(t,0,z1)), (.0,-4,1.95), 27, 0, .005, t)
        elif n == 1: p,z = b.innen(True,(-.55,-.98,-.35),(-.02,0,-.50)); k(mix(p,z,.10*e(t,z1,z2)),z,20,.02,.004,t)
        elif n == 2: p,z = c.innen(True,(-.50,-.96,-.35),(-.02,0,-.50)); k(mix(p,z,.10*e(t,z2,z3)),z,20,-.02,.006,t)
        else: q = e(t,tk,tk+.5); k((.05,-14.5,.50), (.0,mix((-3,0,0),(8,0,0),e(t,tk+.30,tk+.5))[0],1.15), 24, .05*q, .008+stoss(t,tk+.05,.12), t)
    return u
def schalten(name, bmw, n0, n1, dz, v, y0, dc, db, aussen, tk_=1.02):
    """Ein Gangwechsel: erst der Hebel mit der leuchtenden Zahl, dann der Wagen von außen."""
    def f_():
        f = Fahrt(v,y0); W = f.b if bmw else f.c; D = DA[name]; s0 = satz(name); tg = s0+tk_; z1 = tg+.34; H = Hebel(W,bmw); SB = schaltbild(W,sechs=bmw); k = Kam(28); k.z1,k.D = z1,D; d1 = lambda q: dc(q,z1,D); d2 = lambda q: db(q,z1,D); di = Ding(); a0,a1 = dz
        def u(t):
            g = e(t,tg-.10,tg+.03); m = sin(pi*e(t,tg-.10,tg+.05)); d = tuple(mix(a0,a1,g)); fa = 1+1.1*e(t,z1,z1+.25); n = schnitt_(t,z1); Y = f(t,d1,d2,3.4*(fa if not bmw else 1)); f.AU(t,(.45 if not bmw else .6*fa)+.15*sin(t*31),1.2*(fa if bmw else 1)); H(e(t,s0+.02,s0+.55),d); f.c.F.K.rotation_euler = (.05,0,-.1); f.b.F.K.rotation_euler = (-.16,0,.1); f.b.F.mund(0,0,1); W.innen(n == 0)
            if n == 0: kulblick(k,W,t,.10*e(t,0,tg),.004+stoss(t,tg,.02))
            else: aussen(f,k,t,Y,e(t,z1,D),di)
        return u
    return f_
def a2(f,k,t,Y,q,di): k((3.5,f.yc-3.2+2.0*q,.62),(.35,f.yc+.7,1.25),21,-.06,.022+stoss(t,k.z1,.06),t)
def a3(f,k,t,Y,q,di): f.FL.visible_glossy = False; f.aufheller((-4.0,f.yb-2.5,3.0),(-1.25,f.yb,.8),55); k((-3.9,f.yb+4.4-1.2*q,.55),(-.9,f.yb+.6,.85),20,.06,.024+stoss(t,k.z1,.06),t)
def a4(f,k,t,Y,q,di): k((.25*sin(t*2),min(f.yc,f.yb)-5.4,.50),(.15,Y+.5,1.25),20,.06*sin(t*3),.022+stoss(t,k.z1,.06),t)
def a5(f,k,t,Y,q,di): b = f.b; b.haltung(.0); b.F.K.rotation_euler = (-.1,0,.75); lacht(b.F,t,1,-.2); di(b.F,t,k.z1+.55,0,.7); f.aufheller((-.2,f.yb-4.5,2.6),(-1.0,f.yb,1.0),170); k((.55,f.yb-4.1-.9*q,.95),(-.75,f.yb+.9,1.10),25,-.05,.018+stoss(t,k.z1,.05),t)
V_,H_V,H_H = None,-.030,.024   # Hebel nach vorn und nach hinten
gang2 = schalten('gang2',False,1,2,((.05,H_V,0),(.05,H_H,0)),30,34,lambda q,z,D: .8-3.6*e(q,z-.1,D),lambda q,z,D: -.6,a2)
gang3 = schalten('gang3',True,2,3,((.05,H_H,0),(0,H_V,0)),34,8,lambda q,z,D: -2.2,lambda q,z,D: .8-5.6*e(q,z-.1,D),a3)
gang4 = schalten('gang4',False,3,4,((0,H_V,0),(0,H_H,0)),36,-14,lambda q,z,D: 1.8-4.6*e(q,z-.1,D),lambda q,z,D: -2.4,a4)
gang5 = schalten('gang5',True,4,5,((0,H_H,0),(-.05,H_V,0)),36,-36,lambda q,z,D: 1.2+2.0*e(q,z,D),lambda q,z,D: 1.4-5.0*e(q,z-.1,D),a5)
def gang6():
    """Die Hand schwebt über dem Hebel. Dann ganz nah auf die Tafel: 1 bis 5, mehr gibt es nicht."""
    f = Fahrt(34,20); D = DA['gang6']; s0,s1 = satz('gang6'),satz('gang6',1); z1 = s0+1.55; H = Hebel(f.c,False); SB = schaltbild(f.c,sechs=False); k = Kam(28)
    def u(t):
        Y = f(t,lambda q: 2.0,lambda q: -2.6); n = schnitt_(t,z1); f.c.innen(True); su = e(t,s0+.55,s0+.8)*(1-e(t,z1+.1,z1+.3)); H(e(t,s0,s0+.5)*(1-e(t,z1-.25,z1+.05)),(-.02*su*sin(t*9),H_H+.02*su*cos(t*11),0)); M = f.c.A.matrix_world; bpy.context.view_layer.update(); g = SB.matrix_world
        if n == 0: kulblick(k,f.c,t,.10*e(t,0,z1))
        else: kulblick(k,f.c,t,.22+.12*e(t,z1,D),.0015)
    return u
def wucht():
    """Er drückt den Hebel durch das Plastik dahin, wo kein Gang ist. Funken, Risse, daneben glüht eine 6."""
    f = Fahrt(34,20); D = DA['wucht']; H = Hebel(f.c,False); SB = schaltbild(f.c,False); k = Kam(28); A = f.c.A; rn = random.Random(7); tb = .62; KN = (-.108,-.262,.802); FU = [(quader((0,0,0),(.006,.030,.006),leucht('funke',(1,.55,.12),14),A,0),rn.uniform(-1,1),rn.uniform(-1,1),rn.uniform(.3,1)) for _ in range(60)]; PS = [(quader((0,0,0),(rn.uniform(.01,.035),rn.uniform(.01,.04),.006),mat('klavierlack',(.008,.008,.010),.10),A,0),rn.uniform(-1,1),rn.uniform(-1,1),rn.uniform(.3,1)) for _ in range(30)]; RI = [schlauch([(KN[0]+.02,KN[1],KN[2]),(KN[0]-.05*cos(a),KN[1]-.05*sin(a),KN[2]),(KN[0]-.10*cos(a+.3),KN[1]-.10*sin(a+.3),KN[2])],.003,leucht('gang_an',(1,.42,.03),9),A) for a in (-.9,-.3,.3,.9)]
    def u(t):
        Y = f(t,lambda q: 2.0,lambda q: -2.6); Kam.nr = 0; f.c.innen(True); dr = e(t,.05,.35); br = raus(t,tb,tb+.10); zi = .007*sin(t*85)*dr*(1-br); H(1,(-.052*dr-.066*br+zi,H_H*(1-dr)+H_V*br,-.006*dr+zi)); [setattr(o,'hide_render',t < tb) for o in RI]
        for o,a,b,h in FU: p = (abs(a)*7)%1; r = t-tb-.5*p; s_ = t-.12-p*.5; r = r if r > 0 else s_*.6 if 0 < s_ < tb-.1 else 0; o.location = (KN[0]+a*.55*r,KN[1]+b*.45*r+.1*r,KN[2]+.03+.9*h*r-1.9*r*r); o.rotation_euler = (a*3+9*r,0,b*3); o.scale = (1 if 0 < r < .55 else .001,)*3
        for o,a,b,h in PS: r = max(0,t-tb); o.location = (KN[0]+a*.45*r,KN[1]+b*.4*r,KN[2]+.02+.8*h*r-1.8*r*r); o.rotation_euler = (9*r,7*r*a,b*4); o.scale = (1 if 0 < r < .6 else .001,)*3
        kulblick(k,f.c,t,.10+.14*e(t,tb+.1,D),.0015+.004*dr*(1-br)+stoss(t,tb,.02),(-.05,-.27,.835))
    return u
def vorne():
    """Der Corsa zieht als Feuerstreif vorbei."""
    f = Fahrt(30,30); z = TEIL['vorne']; k = Kam(22); DR = [welle_ring() for _ in range(3)]; tz = .95; dc = lambda q: 3.0-4*e(q,0,tz)-26*max(0,q-tz)**2; GS = [quader((0,0,0),(.34,1,.02),glut('strasse_gl',(1,.25,.03),5),None,0) for _ in range(2)]
    def u(t):
        Y = f(t,dc,lambda q: -2.2,3.4+4*e(t,tz-.1,tz+.1)); f.b.F.K.rotation_euler = (-.1,0,.95*e(t,tz+.05,tz+.3)); f.b.F.mund(.5*e(t,tz+.1,tz+.3),-.8*e(t,tz+.1,tz+.3),1-e(t,tz+.1,tz+.3)); L = min(110,max(.01,dc(tz)-dc(t))); [(setattr(o,'location',(f.xc+x*.93,f.yc+1.4+L/2,.03)),setattr(o,'scale',(1 if L > .1 else .001,L,1))) for o,x in zip(GS,(-1,1))]; [druck(o,t,tz+.07*i,(f.xc,f.yc+1.5*i,1.3),4.0,.45,(pi/2,0,0)) for i,o in enumerate(DR)]
        k((.2,Y-9.2,.70),(.15,Y+.5,1.35),24,.05*sin(t*3),.02+stoss(t,tz,.13),t)
    return u
def kreuz():
    """Vorstadt mit Seitenstraße, die genau auf Rüdigers Haus zuläuft."""
    siedlung(); gegenueber(3,0); a = bpy.data.materials['m_asphalt']; quader((0,-62,-.055),(7.0,103,.1),a,None,0); N = Netze(); [N.q((s*3.6,-62.5,.03),(.18,98,.14),'bord') for s in (-1,1)]; [N.q((s*4.5,-62.5,.0),(1.6,98,.10),'gehweg') for s in (-1,1)]; [N.q((0,-16-4*i,.0),(.14,1.9,.012),'strich') for i in range(22)]; B = [baum(31),baum(32)]
    for i in range(6):
        for s in (-1,1): landhaus(s*12.5,-34-11*i,'putz%d'%((i*2+(s > 0))%7),s*pi/2); c,_ = kopie(B[i%2]); c.location = (s*7.2,-28.5-11*i,0); c.scale = (1.1,)*3
    for q in B: q.location = (0,300,-50)
    N.q((1.3,-1.45,.95),(3.3,.07,.72),'rot'); [N.q((x,-1.40,.5),(.08,.08,1.0),'metall') for x in (.2,2.4)]; N.fertig(None,.008); w = farbe('weiss')   # Richtungstafel
    for i in range(4): x = .0+.82*i; netz([(x,-1.50,1.28),(x+.28,-1.50,1.28),(x+.62,-1.50,.95),(x+.28,-1.50,.62),(x,-1.50,.62),(x+.34,-1.50,.95)],[(0,1,2,5),(5,2,3,4)],w)
    umland(48,True,7,30); luftdunst()
def vorne2():
    """Hinter dem Corsa her, geradeaus auf das Haus zu."""
    kreuz(); z0 = TEIL['vorne']; D = DA['vorne']; s1 = satz('vorne',1)-z0; L = D-z0; c = Corsa(); tg,F,fl = dachturbine(c); sp = Spur(); k = Kam(22); z1 = L-.95; v = 24; y = lambda t: -20-v*(L-t)
    def u(t):
        Y = y(t); n = schnitt_(t,z1); c(-1.3+.15*sin(t*4)*(1-e(t,z1-.5,z1)),Y,t,v,pi); c.A.rotation_euler = (-.012,.010*sin(t*9),0); F.rotation_euler = (0,t*60,0); fl(t,1,2.2); sp(t,lambda q: -y(q)*0+y(q)-4.4,-1.3,v,.6); [setattr(o,'scale',(.001,)*3) for G in sp.G for o in G]; c.haltung(0); c.F.K.rotation_euler = (.04,0,.1*sin(t*2)); c.innen(n == 1)
        if n == 0: q = e(t,0,z1); k(mix((.9,Y-9.2,2.5),(.5,Y-8.2,3.0),q),(-.5,Y+9,1.7),23,.04*sin(t*3),.02,t)
        else: c.F.K.rotation_euler = (.02-.10*e(t,z1+.25,z1+.4),0,0); p,z = c.innen(True,(-.42,-.92,-.37),(0,0,-.50)); k(mix(p,z,.22*rein(t,z1,L)),z,20,.02,.010,t)
    return u
def kurve():
    """Sultan driftet einhändig um die Ecke, Rüdiger nimmt Gartentor, Gartenweg und Hauswand."""
    kreuz(); D = DA['kurve']; s0,s1 = satz('kurve'),satz('kurve',1); z1 = s1-.12; b = Bmw(); AU = auspuff(b); c = Corsa(); tg,F,fl = dachturbine(c); sp = Spur((.66,.62,.70),(.45,.10,1.0),60,24,0); sc = Spur(n=20,hinten=0); k = Kam(24); di = Ding(); t1 = s0+.35; dq = .95; ti = s1+.62; X = -1.3; v = 30; rn = random.Random(9); LI_ = flaeche((5,-1.5,3.2),(0,-6,.8),260,2,(1,.90,.82)); LI_.visible_glossy = False
    def bahn(t):
        if t < t1: return 1.3,-9.2-26*(t1-t),0
        q = min(1,(t-t1)/dq); th = q*pi/2; x,y = 5.5-4.2*cos(th),-9.2+4.2*sin(th); return x+18*max(0,t-t1-dq),y,th
    def yc(t): return 5.3-v*(ti-t) if t < ti else 5.3+2.5*raus(t,ti,ti+.14)
    zi = foto('g_ziegel','red_brick_03',2.0,(.95,.80,.70),.7,1.15,.3); r_ = [1.75*(.80+.34*rn.random()) for _ in range(22)]; LO = netz([(X+1.05*q*sin(2*pi*i/22),7.715,max(.05,1.75+q*cos(2*pi*i/22))) for i,q in enumerate(r_)],[tuple(range(22))],mat('lochdunkel',(.012,.010,.010),1)); RA_ = [quader((X+1.08*q*sin(2*pi*i/22),7.66,max(.08,1.75+q*cos(2*pi*i/22))),(.34,.20,.20),zi,None,.02,(0,i*.9,0)) for i,q in enumerate(r_)]; ZI = [(quader((0,0,0),(rn.uniform(.16,.42),.16,rn.uniform(.10,.30)),zi if i%3 else farbe('putz0'),None,.015),rn.uniform(-1,1),rn.uniform(.2,1.2),rn.uniform(.3,1.2)) for i in range(80)]; ST = [(kugel((0,0,0),1,dunst('staub_h',(.74,.66,.56),.20)),rn.uniform(-1,1),rn.uniform(0,1),rn.random()) for _ in range(64)]
    def u(t):
        n = schnitt_(t,z1); x,y,th = bahn(t); dr = .75*sin(pi*min(1,max(0,(t-t1+.25)/(dq+.35)))); b(x,y,t,26,pi-th-dr,0,.05*dr); AU(t,.5+.5*(dr > .1),1.5); b.haltung(0); b.F.mund(0,0,1); b.F.K.rotation_euler = (-.15,0,.55); di(b.F,t,t1+.62,pi/2 if 0 else 0,1.1)
        for o,p,d_,s_ in sp.D: m_ = math.floor(t/.9-p); t0 = (m_+p)*.9; r = (t-t0)/.9; bx,by,bt = bahn(t0); g = s_*(.5+2.6*r)*(1-r)**.5*1.6*(t0 > t1-.15); h = pi-bt-.5; o.location = (bx-2*sin(h)*1+.6*d_,by+2*cos(h)*-1*-1+.5*d_*0-.0,.14+.9*r*s_*3) if 0 else (bx-1.6*cos(bt-pi/2)*1+.5*d_,by-1.7*cos(bt)+.5*d_,.14+.9*r*s_*3); o.scale = (max(.001,g),)*3
        [setattr(o,'scale',(.001,)*3) for L in (sp.G,sc.G) for G in L for o in G]; [setattr(o,'scale',(.001,)*3) for o,*_ in sp.F]
        Y = yc(t); im = t-ti; st = math.exp(-max(0,im)*4)*(im > 0); c(X,Y if n == 1 else -60,t,v if im < 0 else 0,pi,(-.02 if im < 0 else .06-.05*e(im,.1,.5))); c.A.rotation_euler[1] += .05*st*sin(im*40); F.rotation_euler = (0,t*60 if im < 0 else ti*60+14*raus(im,0,1.2),0); fl(t,1 if im < 0 else max(0,.5-im*1.6),3.2); sc(t,lambda q: yc(q)-2.2-4.4*0,X,v,1 if n == 1 and im < .1 else 0); [setattr(o,'hide_render',im < .03) for o in [LO]+RA_]
        for o,a,w,h in ZI: r = max(0,im); o.location = (X+a*(1.3+4.2*r*h),7.5-6.5*w*min(r,1.0),max(.08,.4+2.6*h+3.4*h*r-6*r*r)); q = min(r,.9); o.rotation_euler = (9*q*w,7*q*a,5*q); o.scale = (1 if im > 0 else .001,)*3
        for o,a,w,h in ST: r = (im-.10*h)/1.7; o.location = (X+a*(1.5+1.8*max(0,r)),7.3-3.0*w*max(0,r)**.6,.5+2.6*h+1.5*max(0,r)); o.scale = (max(.001,(.35+1.1*r**.5)*(1-r)**.7) if 0 < r < 1 else .001,)*3
        if n == 0: q = e(t,t1-.3,t1+dq); k(mix((8.2,-3.5,.62),(9.6,-2.9,.72),q),mix((1.0,-9.5,.8),(x,y,.9),e(t,t1-.4,t1+.2)),25,-.07*q,.010+.02*(dr > .2),t)
        else: q = e(t,ti,D); k(mix((-4.9,-5.2,1.55),(-3.9,-2.3,2.0),q),mix((X+.2,3.2,1.6),(X+.35,7.2,2.35),e(t,z1,ti+.1)),25,.03,.006+stoss(t,ti,.20),t)
    return u
def lochwand(y, x0, x1, h, cx, cz, rx, rz, m, seed=3):
    """Wand mit ausgefranstem Loch."""
    rn = random.Random(seed); W_ = sorted([2*pi*i/44 for i in range(44)]+[math.atan2(z-cz,x-cx)%(2*pi) for x in (x0,x1) for z in (0,h)]); v = []
    for a in W_:
        c_,s_ = cos(a),sin(a); q = rn.uniform(.86,1.10); k = min([(x1-cx)/c_ if c_ > 1e-6 else (x0-cx)/c_ if c_ < -1e-6 else 1e9,(h-cz)/s_ if s_ > 1e-6 else -cz/s_ if s_ < -1e-6 else 1e9]); i = min(k*.999,q/math.hypot(c_/rx,s_/rz)); v += [(cx+c_*i,y,cz+s_*i),(cx+c_*k,y,cz+s_*k)]
    n = len(W_); o = netz(v,[(2*i,2*i+1,(2*i+3)%(2*n),(2*i+2)%(2*n)) for i in range(n)],m); o.modifiers.new('d','SOLIDIFY').thickness = .26; return v[::2]
def wohnzimmer(rz_=2.15):
    """Rüdigers Wohnzimmer mit Loch zur Straße: Tapete, Sofa, Stehlampe, Bilder. Loch hinten (+y)."""
    stadt.licht(); ta = mat('w_tapete',(.50,.34,.12),.85); ts = mat('w_streif',(.62,.45,.18),.85); bo = foto('f_diele','oak_wood_planks',2.0,(1,.72,.48),.6,1.0,.3,0,False,.6); quader((0,-1.5,-.05),(8.4,8.4,.1),bo,None,0); [quader((s*4.1,-1.5,2.1),(.2,8.4,4.2),ta,None,0) for s in (-1,1)]; [quader((s*3.995,-5.4+.6*i,2.1),(.012,.26,4.2),ts,None,0) for i in range(14) for s in (-1,1)]; quader((0,-1.5,4.25),(8.4,8.4,.1),mat('w_decke',(.70,.66,.58),.9),None,0); R_ = lochwand(2.6,-4,4,4.2,0,1.75,2.75,rz_,ta); zi = foto('g_ziegel','red_brick_03',2.0,(.95,.80,.70),.7,1.15,.3); rn = random.Random(5); [quader((x,2.55,max(.07,z)),(.30,.20,.16),zi,None,.015,(0,rn.uniform(0,3),0)) for x,_,z in R_ if z > .02]; [quader((rn.uniform(-3.2,3.2),rn.uniform(-.5,2.2),.06),(.28,.14,.11),zi,None,.015,(0,0,rn.uniform(0,3))) for _ in range(34)]
    N = Netze(); N.q((0,-1.0,.012),(4.6,4.0,.025),'rot'); [N.q((s*2.2,-1.0,.015),(.12,4.0,.028),'gelb') for s in (-1,1)]; wi = foto('m_wiese','leafy_grass',5.0,(.75,1.15,.40),.8,1.1,.4); quader((0,24,-.12),(90,42.4,.2),wi,None,0); quader((0,11.5,-.05),(90,7,.1),foto('m_asphalt','asphalt_02',4.0),None,0); N.q((0,7.4,.0),(90,1.4,.10),'gehweg'); N.q((0,15.6,.0),(90,1.4,.10),'gehweg'); N.fertig(None,.005); [landhaus(x,25+(i%2),'putz%d'%i,0) for i,x in enumerate((-22,-11,0,11,22))]; umland(60,False,8); luftdunst(); [flaeche((x,-3.2,3.9),(x*.4,0,.8),170,1.4,(1,.84,.62)) for x in (-2.2,2.2)]
def pointe():
    """Im eigenen Wohnzimmer. Draußen hält Sultan an und lacht."""
    wohnzimmer(); D = DA['pointe']; s0 = satz('pointe'); z1 = s0+1.28; c = Corsa(); tg,F,fl = dachturbine(c); b = Bmw(); AU = auspuff(b); di = Ding(); k = Kam(24); SO = gelenk('Sofa',None,(-2.75,-2.1,0)); SO.rotation_euler[2] = pi/2; sofa_(SO); LA = gelenk('Stehlampe',None,(2.75,-2.3,0)); zylinder((0,0,.9),.03,1.8,farbe('metall'),LA); zylinder((0,0,.03),.24,.06,farbe('metall'),LA); zylinder((0,0,1.85),.34,.42,mat('schirm',(1,.55,.20),.9),LA,bevel=.04); BI = gelenk('Bild',None,(-3.93,-.2,2.6)); quader((0,0,0),(.06,1.1,.8),farbe('holz'),BI,.02); quader((.035,0,0),(.02,.92,.62),farbe('tuerkis'),BI,0); rn = random.Random(3); ST = [(kugel((0,0,0),1,dunst('staub_h',(.74,.66,.56),.12)),rn.uniform(-1,1),rn.random(),rn.random()) for _ in range(16)]; FL = flaeche((0,0,-50),(0,1,-50),0,1.5,(1,.93,.86)); xb = lambda t: 13*(1-raus(t,.1,z1-.1))-1.2
    def u(t):
        n = schnitt_(t,z1); c(.0,.55,t,0,0,.03); c.A.rotation_euler[1] = .03; fl(t,0); F.rotation_euler = (0,2.5*raus(t,0,1.6),0); c.haltung(0); c.F.K.rotation_euler = (.03,0,.65*(e(t,.35,.55)-e(t,.85,1.05))-.70*(e(t,1.05,1.25)-e(t,z1,z1+.3))); b(xb(t),10.2,t,13*(1-raus(t,.1,z1-.1)),-pi/2); AU(t,0); b.WS.hide_render = n == 1; b.haltung(1); b.F.K.rotation_euler = (0,0,1.25); lacht(b.F,t,1,-.28); r = max(0,t-.5); LA.rotation_euler = (0,-1.25*rein(t,.45,.85)+.05*sin(t*20)*(t > .85)*math.exp(-max(0,t-.85)*6),0); BI.rotation_euler = (.35*math.sin(min(2.6,r*7))*math.exp(-r*1.2),0,0); BI.rotation_euler[0] = .22+.25*math.exp(-t*2)*sin(t*9)
        for o,a,q,h in ST: w = (t*.35+h)%1; o.location = (3*a,.4+2.2*q,3.4*(1-w)); o.scale = (.18+.25*w if t < 1.6 else .15,)*3
        bpy.context.view_layer.update(); kw = b.F.K.matrix_world.translation; di(b.F,t,z1+.55,0,.9); licht_an(FL,(kw.x+1.0,kw.y-2.6,kw.z+1.0),kw,90 if n else 0)
        if n == 0: k(mix((1.55,-5.4,1.75),(1.2,-4.9,1.65),e(t,0,z1)),(-.05,0,1.45),23,.0,.003+.03*math.exp(-t*4),t)
        else: q = e(t,z1,D); k((kw.x+.40-.12*q,kw.y-1.95+.2*q,kw.z+.06),(kw.x-.02,kw.y,kw.z-.03),38,.04,.004,t)
    return u
def fernseher(e_):
    """Fernseher, Bild nach -y: Strand, Palme, Flugzeug, Angebot."""
    g = gelenk('TV',e_); quader((0,.10,0),(3.1,.22,2.0),mat('tvrahmen',(.012,.012,.015),.25),g,.05); s = lambda n,f,k=1.3: leucht('tv_'+n,f,k); p = lambda x,y,b,h,m,t=0: quader((x,-.02-.004*t,y),(b,.004,h),m,g,0); p(0,.40,2.9,1.0,s('himmel',(.10,.52,.95))); p(0,-.22,2.9,.34,s('meer',(.01,.24,.55)),1); p(0,-.62,2.9,.56,s('sand',(.95,.66,.26)),1); zylinder((-1.0,-.03,.52),.20,.004,s('sonne',(1,.80,.10),3),g,(pi/2,0,0)); gr = s('palme',(.02,.30,.06)); br = s('stamm',(.28,.12,.03)); schlauch([(1.05,-.035,-.60),(1.12,-.035,-.10),(1.02,-.035,.32)],.035,br,g)
    for a in (-2.7,-2.1,-1.0,-.45,.4,2.7): netz([(1.02,-.045,.32),(1.02+.28*cos(a)+.06*sin(a),-.045,.42+.20*sin(a)),(1.02+.52*cos(a),-.045,.28+.22*sin(a)),(1.02+.26*cos(a)-.05*sin(a),-.045,.30+.16*sin(a))],[(0,1,2,3)],gr,g)
    w = s('weiss',(1,1,1),2.0); schrift('MALLORCA',(0,-.05,.60),.40,w,g); q = s('rot',(.85,.03,.03),1.4); A = gelenk('Angebot',g,(-.12,-.06,.02)); quader((0,0,0),(1.95,.01,.40),q,A,.0); schrift('NOCH 1 PLATZ',(0,-.012,-.005),.27,w,A); U = gelenk('Ort',g,(0,-.06,-.72)); quader((0,0,0),(2.9,.01,.30),s('blau',(.02,.08,.30),1.0),U,0); schrift('BUCHUNG NUR VOR ORT',(0,-.012,-.005),.19,s('gelb',(1,.80,.10),2),U); return g,A
def ende():
    """Vorschau: Werbung im Fernseher. Rüdiger sitzt auf dem Sofa, Sultan schaut durch das Loch in der Wand mit."""
    wohnzimmer(); quader((0,-5.6,2.1),(8.4,.1,4.2),mat('w_tapete',(.50,.34,.12),.85),None,0); [quader((-3.9+.6*i,-5.54,2.1),(.26,.012,4.2),mat('w_streif',(.62,.45,.18),.85),None,0) for i in range(14)]; quader((0,-5.15,.25),(2.9,.62,.50),farbe('holz'),None,.03); [quader((x,-4.83,.25),(1.1,.02,.36),mat('schub',(.40,.20,.07),.6),None,.01) for x in (-.65,.65)]; D = DA['ende']; s1 = satz('ende',1); z1 = s1-.95; z2 = s1+.15; z3 = D-.95; TV = gelenk('TVO',None,(0,-4.9,1.55)); TV.rotation_euler[2] = pi; g,A = fernseher(TV); SO = gelenk('Sofa',None,(-.35,.2,0)); SO.scale = (1.15,)*3; sofa_(SO); R = ruediger(4,.3); R.w.scale = (.86,)*3; S = sultan(.98); k = Kam(28); L = flaeche((0,-4.4,1.8),(0,1,1.4),120,2.2,(.55,.78,1)); di = Ding()
    def u(t):
        n = schnitt_(t,z1,z2,z3); A.scale = (1+.06*sin(t*9),)*3; R.ort(-.35,.02,.02,0); sitzen(R); [a.setze(((a.s*.40,0,1.24),(a.s*.62,-.26,1.0),(a.s*.34,-.60,.86))) for a in R.arme]; S.ort(1.45,2.05,.0,-.10); verschraenkt(S); bl = e(t,z3+.05,z3+.3); R.K.rotation_euler = (0,0,.95*bl); S.K.rotation_euler = (-.05*(1-bl),0,-.75*bl); S.mund(0,0,1); di(S,t,z3+.55,0,.8); L.data.energy = 120*(1+.15*sin(t*13))
        if n in (0,2): q = e(t,0,z1) if n == 0 else e(t,z2,z3); k((.05,-.55-.35*q-(.4 if n == 2 else 0),1.55),(0,-4.9,1.20),27,0,.002,t)
        else: q = e(t,z1,z2) if n == 1 else e(t,z3,D); k((.62,-4.15+.3*q,1.60),(.47,1.0,1.38),27 if n == 1 else 30,0,.003,t)
    return u
BAU = {'fenster':fenster,'sultan':auftritt,'plan':plan_,'knopf':nahe('knopf',(-1.72,-.35,.03),.10,0,lambda: tags(lambda: gasse(False))),'test':test,'vier':vier,'maeher':maeher,'dose':dose,'turbine':turbine_,'los':los,'gang2':gang2,'gang3':gang3,'gang4':gang4,'gang5':gang5,'gang6':gang6,'ham2':ham_innen(lambda: satz('ham2'),feuerkulisse),'wucht':wucht,'vorne':vorne,'kurve':kurve,'pointe':pointe,'ende':ende,'ham3':nahe('ham3',(-1.75,-2.6,.05),.10,4,lambda: tags(lambda: gasse(False)),True)}
TEIL = {'vorne':round((satz('vorne',1)-.10)*12)/12}   # diese Einstellung wechselt mittendrin den Schauplatz
SCHNITTE = []
for n,a,b in PLAN['schnitt']: SCHNITTE += [(n,a,b,BAU[n])] if n not in TEIL else [(n,a,a+TEIL[n],BAU[n]),(n,a+TEIL[n],b,vorne2)]
if __name__ == '__main__': werkzeug.haupt(SCHNITTE)
