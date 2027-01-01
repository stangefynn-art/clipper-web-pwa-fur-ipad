"""Folge 3 in Bewegung: Rüdiger wechselt die Glühbirne, am Abend. Aufruf wie folge_01_film.py. Schnittplan: ton/plan_folge_03.json"""
import os; os.environ['RUEDI_PLAN'] = 'plan_folge_03.json'
import folge_01_film as F1
from folge_01_film import *
import folge_02 as f2, folge_03 as f3
from szenen import buerste, sitzen, gisela
_tag = stadt.licht
def abendlicht(nacht=False):
    """Dämmerung: warmer Rand am Horizont, tiefe Sonne, Fenster und Laternen leuchten schon."""
    welt((.98,.50,.30),.75,(.07,.13,.36)); L = sonne((0,0,0),2.6,(1,.52,.26),.03); L.rotation_euler = Vector((.62,.70,-.30)).to_track_quat('-Z','Y').to_euler()
def abends(f):
    def g():
        stadt.licht = abendlicht; stadt.NACHT = True
        try: return f()
        finally: stadt.licht = _tag; stadt.NACHT = False
    g.__name__ = f.__name__; return g
def leiter_(e=None, l=3.4):
    g = gelenk('Leiter',e); [quader((x,0,0),(.09,.07,l),farbe('holz'),g,.01) for x in (-.24,.24)]; [quader((0,0,-l/2+.25+.34*i),(.42,.05,.06),farbe('holz'),g,.01) for i in range(int(l/.34))]; return g
def turm_(e=None, s=1, licht=9):
    """Leuchtturm im neuen Look, 9,3 m hoch, Fuß im Ursprung, Strahl dreht sich."""
    g = gelenk('LTurm',e); g.scale = (s,)*3; ro = foto('lt_rot','white_rough_plaster',2.0,(1.15,.16,.07),.5,1.1,.3); we = foto('lt_weiss','white_rough_plaster',2.0,(1.1,1.03,.92),.5,1.5,.3); me = farbe('metall'); d = mat('lt_dunkel',(.05,.055,.07),.4)
    [zylinder((0,0,.72+i*1.44),1.08-.10*i,1.44,(ro,we)[i%2],g,(0,0,0),1.08-.10*(i+1)) if False else zylinder((0,0,.72+i*1.44),1.05-.09*i,1.45,(ro,we)[i%2],g) for i in range(5)]
    [quader((0,-(1.05-.09*i)-.01,.9+i*1.44),(.30,.06,.46),leucht('lt_fenster',(1,.62,.26),3),g,.02) for i in (1,3)]; quader((0,-1.05,.62),(.62,.08,1.15),farbe('tuerkis'),g,.03); zylinder((0,0,7.28),1.02,.16,d,g); [zylinder((.95*cos(a),.95*sin(a),7.60),.022,.52,d,g) for a in [i*pi/7 for i in range(14)]]; ring((0,0,7.86),.95,.03,d,g,(0,0,0)); zylinder((0,0,7.92),.44,1.10,leucht('lt_licht',(1,.80,.42),licht),g); [zylinder((.50*cos(a),.50*sin(a),7.92),.025,1.12,d,g) for a in [i*pi/3 for i in range(6)]]; kugel((0,0,8.50),(.66,.66,.42),ro,g); kugel((0,0,8.98),.10,gold(),g)
    ST = [f3.strahl(g,(0,0,7.92),34,3.2,'lt_strahl',.20) for _ in (0,1)]; [setattr(q,'visible_shadow',False) for st in ST for q in st.children]; g['n'] = 1; return g,ST
def drehlicht(ST, w, neig=0): [setattr(q,'rotation_euler',(0,neig,w+i*pi)) for i,q in enumerate(ST)]
def birne_(e=None, s=1, an=0):
    g = gelenk('BirneN',e); g.scale = (s,)*3; m = leucht('birne_an',(1,.70,.32),an) if an else mat('birnenglas',(.80,.76,.66),.06); kugel((0,0,-.12),(.13,.13,.14),m,g); zylinder((0,0,.02),.065,.12,m,g); [ring((0,0,.08+i*.035),.06,.014,mat('chrom',(.5,.5,.52),.2),g,(0,0,0)) for i in range(4)]; return g
def flur_(hoehe=4.4, y1=5.5, lampe=True):
    """Hausflur mit Dielen, Garderobe, Bildern und der einen Lampe."""
    welt((.42,.48,.66),.55); wa = mat('f_wand',(.62,.36,.13),.85); bo = foto('f_diele','oak_wood_planks',2.0,(1,.72,.48),.6,1.0,.3,0,False,.6); hz = foto('f_holz','oak_wood_planks',1.4,(.62,.36,.20),.5,.9,.3); quader((0,0,-.05),(6,14,.1),bo,None,0); quader((0,y1,hoehe/2),(6,.2,hoehe),wa,None,0); [quader((s*2.8,0,hoehe/2),(.2,14,hoehe),wa,None,0) for s in (-1,1)]; [quader((s*2.66,0,.55),(.08,14,1.1),hz,None,.01) for s in (-1,1)]; quader((0,y1-.14,.55),(5.4,.08,1.1),hz,None,.01)
    if lampe: quader((0,0,hoehe+.05),(6,14,.1),mat('f_decke',(.72,.66,.56),.9),None,0)
    N = Netze(); ta = mat('tapete',(.70,.47,.21),.85); [quader((-2.6+.52*i,y1-.105,(hoehe+1.1)/2),(.22,.012,hoehe-1.1),ta,None,0) for i in range(11)]; [quader((s*2.695,-6+.52*i,(hoehe+1.1)/2),(.012,.22,hoehe-1.1),ta,None,0) for i in range(22) for s in (-1,1)]
    N.q((-.2,y1-.16,1.35),(1.6,.14,2.75),'creme'); N.q((-.2,y1-.24,1.32),(1.32,.08,2.55),'tuerkis'); [N.q((-.2+a,y1-.29,z),(.46,.03,.8),'dunkelgruen') for a in (-.31,.31) for z in (.72,1.85)]; N.k((.32,y1-.34,1.22),(.06,.06,.06),'gelb'); N.q((0,.6,.015),(1.7,7.5,.03),'rot'); [N.q((s*.80,.6,.018),(.07,7.5,.032),'gelb') for s in (-1,1)]
    for x,z,b,h,f in ((1.55,2.35,.95,.72,'blau'),(1.55,3.25,.62,.50,'orange'),(-1.85,2.6,.72,.95,'laub1')): N.q((x,y1-.15,z),(b,.07,h),'holz'); N.q((x,y1-.20,z),(b-.14,.03,h-.14),f); N.q((x,y1-.22,z-.12*h),(b-.14,.02,h*.35),'creme')
    N.q((2.45,2.2,1.95),(.10,1.6,.14),'holz'); [N.q((2.36,1.6+.4*i,1.50),(.16,.30,.85),c) for i,c in enumerate(('lila','orange','tuerkis','blau'))]; N.q((-2.35,2.4,.45),(.62,1.3,.85),'holz'); N.z((-2.35,2.1,1.08),.13,.42,'tuerkis',16,.08); N.fertig(None,.01); bs = busch((.85,.07,.05),4,130,.05); bs.location = (-2.35,2.1,1.42)
    zylinder((0,.2,hoehe-.35),.014,.7,mat('kabel',(.03,.03,.035),.5)) if lampe else None
def lampenlicht(ort, kraft, farbe_=(1,.70,.36), gr=.12):
    L = bpy.data.lights.new('Lampe','POINT'); L.energy = kraft; L.color = farbe_; L.shadow_soft_size = gr; o = bpy.data.objects.new('Lampe',L); bpy.context.scene.collection.objects.link(o); o.location = ort; return L
# ---------------------------------------------------------------- Szenen
def flur():
    """Die Lampe flackert und geht aus. Rüdiger sieht hoch, dann auf den Zettel."""
    flur_(); A,B_ = birne_(None,1.5,14),birne_(None,1.5,0); [setattr(b,'location',(0,.2,3.62)) for b in (A,B_)]; L = lampenlicht((0,.0,3.2),330); mo = flaeche((-2.2,-5.2,3.4),(0,0,1.5),110,2.0,(.50,.66,1)); mo2 = flaeche((2.2,3.5,3.6),(0,0,1.2),60,1.2,(.55,.68,1)); R = ruediger(0,.15); D = DA['flur']; s1 = satz('flur',1); N1 = birne_(None,1.15,0); Z = gelenk('Zettel'); quader((0,0,0),(1.0,.02,.74),farbe('weiss'),Z,.01); schrift('GISELA KOMMT',(0,-.03,.13),.125,mat('dunkel',DUNKEL,.15),Z); schrift('20:00 UHR',(0,-.03,-.13),.16,farbe('rot'),Z); k = Kam(30); ta = .95
    def u(t):
        an = 1 if t < .35 or .45 < t < .55 or .70 < t < .78 or .90 < t < ta else 0; L.energy = 330*an; A.scale = (1.5 if an else .001,)*3; B_.scale = (.001 if an else 1.5,)*3; mo.data.energy = 110+210*e(t,ta,ta+.6)
        R.ort(-.25,.0,.03,.05); h = e(t,s1-.15,s1+.2); hb = e(t,1.3,1.6)*(1-h); R.arme[0].setze(STEH_L); R.arme[1].setze(armmix(armmix(STEH_R,((.40,0,1.24),(.62,-.36,1.10),(.56,-.72,1.42)),hb),((.40,0,1.24),(.60,-.40,1.0),(.42,-.90,.92)),h)); N1.location = Vector(R.w.location)+Vector((.60,-.80,1.66)) if hb > .02 else (0,0,-9); N1.rotation_euler = (pi,0,0); R.K.rotation_euler = (-.48*(e(t,.5,.8)-e(t,1.3,1.6))+.22*h,0,.12*hb+.12*h); Z.location = mix((2.2,-1.6,.4),(.12,-1.18,.98),h); Z.rotation_euler = (-.10,.02*sin(t*3),-.05)
        q = e(t,.2,s1); k(mix(mix((.55,-6.4,1.55),(.35,-5.6,1.6),q),(.15,-4.9,1.62),h), mix((-.05,0,2.15),(-.08,0,1.55),q), 30, 0, .003, t)
    return u
def leiter():
    """Ein Käufer trägt die Leiter weg, Sultan zählt die Scheine."""
    gasse(); D = DA['leiter']; s1 = satz('leiter',1); R = ruediger(0,.2); S = sultan(1.0); M = statist((.62,.16,.06),(.16,.08,.04),dick=1.1); L = leiter_(M.w); L.location = (-.58,0,1.36); T_ = gelenk('Schild',M.w,(-.88,-.1,1.36)); T_.rotation_euler = (0,0,-pi/2); quader((0,0,0),(1.35,.03,.46),farbe('gelb'),T_,.01); schrift('VERKAUFT',(0,-.03,0),.25,farbe('rot'),T_); sg = mat('schein',(.14,.40,.18),.8); so_ = mat('schein2',(.75,.34,.10),.8); SC = [quader((0,0,0),(.15,.008,.28),(sg,so_)[i%2],None,0) for i in range(5)]; FL = [quader((0,0,0),(.17,.008,.34),sg,None,0) for _ in range(3)]; k = Kam(30); fl = flaeche((-2.5,-8.5,3.4),(0,-2.5,1.4),240,2.4,(1,.80,.62)); L.rotation_euler = (pi/2,pi/2,0)
    def u(t):
        R.ort(-1.45,-2.45,.05,.25); R.steh(); R.K.rotation_euler = (0,0,.70*e(t,.2,.45)-.12*e(t,s1+.7,s1+1.0)); R.strähne.rotation_euler = (0,1.0*e(t,s1+.8,s1+1.0),0); x = -.9+1.75*t; M.ort(x,-3.95,.03,pi/2); geh(M,t,1.9); M.arme[0].setze(((-.42,0,1.16),(-.62,-.12,1.35),(-.30,-.20,1.62))); S.ort(.45,-2.75,.05,-.12); S.K.rotation_euler = (.24*(1-e(t,s1+.75,s1+1.0))-.12*e(t,s1+.75,s1+1.0),0,-.25*e(t,s1+.75,s1+1.0))
        z = .05*sin(t*22)*(t < s1+.7); S.arme[0].setze(((-.36,0,1.46),(-.52,-.26,1.20),(-.10,-.50,1.24))); S.arme[1].setze(((.36,0,1.46),(.52,-.28,1.22),(.16,-.54+z,1.30-z))); bpy.context.view_layer.update(); W_ = S.w.matrix_world
        for i,o in enumerate(SC): o.location = W_@Vector((-.05+.085*(i-2),-.76-.014*i,1.28-.014*(i-2)**2)); o.rotation_euler = (-.15,.30*(i-2),-.12)
        for i,o in enumerate(FL): r = (t*1.6+i/3)%1; o.location = W_@Vector((.22-.22*r,-.80,1.40+.26*sin(pi*r))) if t < s1+.7 else (0,0,-9); o.rotation_euler = (0,1.2*r,-.22)
        q = e(t,s1-.3,s1+.2); k(mix((-.6,-9.2,1.55),(-.40,-7.4,1.60),q), mix((-.45,-2.3,1.45),(-.42,-2.4,1.50),q), 28+1*q, .015, .003, t)
    return u
def klavier(e, z):
    g = gelenk('Klavier',e,(0,0,z)); d = mat('klavierlack',(.018,.016,.020),.10); quader((0,.10,.72),(1.75,.62,1.44),d,g,.05); quader((0,-.32,.62),(1.68,.46,.13),d,g,.03); quader((0,-.36,.70),(1.50,.30,.05),farbe('creme'),g,.005); [quader((-.66+i*.12,-.30,.735),(.055,.18,.05),d,g,.004) for i in range(12) if i%7 not in (2,6)]; quader((0,-.23,1.12),(.62,.03,.36),farbe('weiss'),g,.005); [quader((s*.78,-.38,.28),(.12,.12,.56),d,g,.02) for s in (-1,1)]; return g
def moebel_(e=None):
    """Kommode, Sofa, Klavier, Stuhl. Rückgabe: Teile von unten nach oben, Standhöhe."""
    hz = foto('m_holz','oak_wood_planks',1.2,(.75,.42,.22),.5,1.0,.3); S = []
    def st(z): g = gelenk('Teil',e,(0,0,z)); S.append(g); return g
    g = st(0); quader((0,0,.62),(1.7,.85,1.24),hz,g,.04); [quader((0,-.44,.25+i*.37),(1.5,.04,.30),farbe('tuerkis'),g,.02) for i in range(3)]; [kugel((s*.42,-.49,.25+i*.37),.045,gold(),g) for i in range(3) for s in (-1,1)]
    g = st(1.24); so = f2.sofa(g,0,0,(.62,.16,.06)); so.scale = (.92,)*3
    g = st(2.10); klavier(g,0)
    g = st(3.54); quader((0,0,.52),(.70,.66,.10),hz,g,.03); quader((0,.30,1.0),(.70,.08,.90),hz,g,.03); [quader((x,y,.24),(.08,.08,.50),hz,g,.01) for x in (-.29,.29) for y in (-.27,.27)]; return S,4.11
def turm():
    """Möbel fallen im Takt aufeinander, ganz oben landet Rüdiger."""
    flur_(12,5.5,False); quader((0,5.38,7),(5.6,.02,8),bpy.data.materials['f_wand'],None,0); [flaeche(o,(0,0,z),en,2.4,f) for o,z,en,f in (((-2.0,-5.5,2.4),1.4,300,(1,.78,.52)),((1.8,-5.5,5.6),4.5,420,(1,.80,.55)),((-2.2,-2.0,8.5),5.0,220,(.55,.68,1)))]; T_,H = moebel_(); D = DA['turm']; s1 = satz('turm',1); R = ruediger(1,.4); k = Kam(28); ti = [-.1,.40,.95,1.45]; tr = 2.05; St = staub(16,(.62,.50,.40)); B1 = birne_(None,1.15,0); z0 = [0,1.24,2.10,3.54]; V_ = taube((0,0,0),.4)
    def u(t):
        w = .035+.03*e(t,tr,D)
        for i,(g,a) in enumerate(zip(T_,ti)):
            f = max(0,t-a); hoeh = max(0,3.2*(1-(f/.26)**2)) if f < .26 else .10*math.exp(-(f-.26)*9)*abs(sin((f-.26)*18)); g.location = ((i+1)*w*sin(t*3.0+i*.45),0,z0[i]+hoeh if f > 0 or i == 0 else 30); g.rotation_euler = (0,.6*w*(i+1)*sin(t*3.0+i*.45+.4),.10*(-1)**i)
        T_[0].location.z = 0; q = min(1,max(0,(t-tr+.45)/.45)); x = T_[3].location.x+.10*sin(t*3.0+2)*q; zz = mix((2.0,0,0),(H,0,0),q)[0]+1.3*sin(pi*q); R.ort(x+1.6*(1-q),-.02,zz if t > tr-.45 else 30,.05); R.steh(); R.w.rotation_euler[1] = -.09*sin(t*3.0+1.5)*(q >= 1); R.arme[1].setze(((.40,0,1.24),(.62,-.05,1.62),(.45,-.08,2.10))); R.arme[0].setze(((-.40,0,1.24),(-.72,-.05,1.25),(-1.0,-.05,1.30+.14*sin(t*3.0)))); R.K.rotation_euler = (-.40*e(t,s1,s1+.3),0,0); bpy.context.view_layer.update(); B1.location = R.w.matrix_world@Vector((.45,-.12,2.24)); B1.rotation_euler = (pi,0,0); V_.location = T_[2].matrix_world@Vector((-.65,.05,1.46)) if t > ti[2]+.6 else (0,0,-9)
        for o,ph,u_,s in St: j = int(ph*4)%4; r = max(0,min(1,(t-ti[j]-.26)/.6)); o.location = (u_*(1+r),-.4,z0[j]+.1+.4*r); o.scale = (max(.001,s*(1-r)*(t > ti[j]+.26)*1.1),)*3
        zc = mix((1.1,0,0),(4.6,0,0),e(t,.35,tr+.1))[0]; k((-.5+.25*t,-7.4,zc+.5), (0,0,zc+.25), 26, .05*sin(t*1.5), .003+sum(stoss(t,a+.26,.05) for a in ti[1:]), t)
    return u
def _hausturm(): return next(o for o in bpy.context.scene.objects if o.name.startswith('Haus') and abs(o.location.x-.6) < .1 and o.location.y > 5)
def dach():
    """Außen: Der Kopf kracht durchs Ziegeldach, die Birne geht zu Bruch."""
    siedlung(); umland(48,True,7,30); D = DA['dach']; s1 = satz('dach',1); tb = .42; tz = s1+.70; X,Y,Z_ = .6,9.45,7.30; zi = farbe('ziegel'); rnd = random.Random(3); Tr = [(quader((X+rnd.uniform(-.7,.7),Y+rnd.uniform(-.4,.2),Z_+rnd.uniform(-.1,.2)),(.42,.36,.07),zi,None,.02),.42,(rnd.uniform(-1,1),-.8+rnd.uniform(-.4,.2),1.0)) for _ in range(26)]; f = truemmer(Tr,4,3.2); RD = [quader((X+.62*cos(a),Y+.10+.36*sin(a),Z_-.02+.30*sin(a)),(.42,.36,.08),zi,None,.02) for a in [i*pi/5 for i in range(10)]]; [setattr(o,'rotation_euler',(.68+.35*sin(i),.3*cos(i*2),i*.6)) for i,o in enumerate(RD)]; R = ruediger(1,.45); B1 = birne_(None,1.3,0); SP = [(quader((0,0,0),(.07,.05,.01),mat('birnenglas',(.80,.76,.66),.06),None,0),rnd.uniform(-1,1),rnd.uniform(.4,1.3),rnd.uniform(-1,1)) for _ in range(22)]; St = staub(18,(.45,.30,.24)); V_ = taube((X+1.9,Y+1.15,Z_+.72),.8); k = Kam(32); fl = flaeche((X-3,Y-6,9.5),(X,Y,8),420,2.5,(1,.76,.52)); luftdunst(400,(.80,.58,.50),.6,40)
    def u(t):
        q = raus(t,tb-.06,tb+.12); R.ort(X,Y,Z_-2.75+1.32*q+.05*math.exp(-max(0,t-tb)*5)*sin(t*30),.0); R.steh(); R.K.rotation_euler = (-.1*(1-q),0,-.45*e(t,s1-.1,s1+.15)+.0); R.arme[1].setze(((.40,0,1.24),(.70,-.10,1.62),(.66,-.18,2.16))); R.arme[0].setze(STEH_L); bpy.context.view_layer.update(); h = R.w.matrix_world@Vector((.66,-.24,2.32)); B1.location = h if t < tz else (0,0,-9); B1.rotation_euler = (pi,0,0); [setattr(o,'scale',(1,1,1) if t > tb else (.001,)*3) for o in RD]
        f(t-tb+.42)
        for o,a,b,c in SP: r = max(0,t-tz); o.location = (h.x+a*1.0*r,h.y+c*.6*r-.3*r,h.z+2.0*b*r-4.5*r*r) if r else (0,0,-9); o.rotation_euler = (8*r*a,9*r*b,5*r)
        for o,ph,u_,s in St: r = max(0,min(1,(t-tb)/1.1)); o.location = (X+u_*(.6+1.2*r),Y-.3,Z_+.1+1.3*ph*r); o.scale = (max(.001,s*1.3*(1-r)*(t > tb)),)*3
        V_.rotation_euler = (0,0,.8-1.0*e(t,tb+.4,tb+.5)); V_.location.z = Z_+.72+.35*max(0,sin((t-tb)*9))*(tb < t < tb+.35); k(mix((X-.9,Y-6.6,Z_+1.0),(X-.3,Y-5.0,Z_+1.35),e(t,.3,D)), (X+.10,Y,Z_+.75), 31, .02, stoss(t,tb,.14)+stoss(t,tz,.03)+.003, t)
    return u
def fern():
    """Blick über Rüdigers Schulter zum Leuchtturm an der Küste. Dann ist er weg."""
    abendlicht(); rnd = random.Random(8); wi = foto('m_wiese','leafy_grass',5.0,(.50,.85,.36),.8,.9,.4); quader((0,24,-9.0),(300,72,.2),wi,None,0); W = flaeche_(58,1400,1500,-9.2,wasser('abendmeer',(.03,.10,.20),.5,.6),.12); LT,ST = turm_(None,1.7,30); LT.location = (2.4,56,-9); N = Netze(); [N.k((2.4+rnd.uniform(-7,7),57+rnd.uniform(-4,4),-9.0),(rnd.uniform(.6,1.8),)*3,'grau') for _ in range(24)]; N.fertig(None,0); [landhaus(x,y,'putz%d'%(i%6),a) for i,(x,y,a) in enumerate(((-11,22,.2),(-20,33,.1),(-7,38,-.2),(13,30,.1),(22,40,-.1),(-26,46,.2),(11,46,0)))] ; [setattr(o.location,'z',-9) for o in list(bpy.context.scene.objects) if o.name.startswith('Haus')]; B_ = [baum(11),baum(17)]
    for i in range(40): c,_ = kopie(B_[i%2]); s = rnd.choice((-1,1)); c.location = (s*rnd.uniform(5,46),rnd.uniform(12,52),-9); q = rnd.uniform(1.0,1.8); c.scale = (q,)*3
    [setattr(b,'location',(0,-300,-50)) for b in B_]; zi = farbe('ziegel'); DG = gelenk('Dachg',None,(0,.4,-.9)); quader((0,0,0),(12,5.2,.14),zi,DG,.02); DG.rotation_euler = (-.55,0,0); [quader((x,y,.09),(.03,5.2,.05),mat('fuge',(.12,.03,.02),.9),DG,0) for x in [-6+.46*i for i in range(27)] for y in (0,)]; VD = gelenk('Dachv',None,(0,-5.3,-1.68)); quader((0,0,0),(12,8.2,.14),zi,VD,.02); VD.rotation_euler = (.55,0,0); [quader((-6+.46*i,0,.09),(.03,8.2,.05),bpy.data.materials['fuge'],VD,0) for i in range(27)]; R = ruediger(1,.45); D = DA['fern']; s1 = satz('fern',1); tw = s1+.45; St = staub(22,(.55,.40,.32)); k = Kam(35); RD = [quader((.66*cos(a),-2.75+.46*sin(a),.0+.28*sin(a)),(.42,.36,.08),zi,None,.02) for a in [i*pi/5 for i in range(10)]]; [setattr(o,'rotation_euler',(.55+.3*sin(i),.3*cos(i*2),i*.6)) for i,o in enumerate(RD)]; fl = flaeche((-3,-5,3),(0,0,.4),160,2,(1,.72,.48)); luftdunst(500,(.86,.56,.44),.75,30)
    def u(t):
        drehlicht(ST,-1.9+t*1.35); w = rein(t,tw-.18,tw); sp = -.10*e(t,tw-.45,tw-.18); R.ort(0,-2.75,-1.28+sp+9*w*w,pi+.35*(1-e(t,.3,.6))); R.steh(); R.K.rotation_euler = (0,0,.35*(1-e(t,.4,.7))+.0); 
        for o,ph,u_,s in St: r = max(0,min(1,(t-tw)/.9)); o.location = (u_*(.4+1.2*r),-2.7,.0+1.8*ph*r); o.scale = (max(.001,s*1.5*(1-r)*(t > tw)),)*3
        k(mix((-1.1,-8.2,1.95),(-.95,-7.5,1.85),e(t,0,D)), mix((.45,4,.55),(.75,8,.60),e(t,.2,s1)), 31, 0, stoss(t,tw,.08)+.003, t)
    return u
def tragen():
    """Mit dem ganzen Leuchtturm durch die Stadt. Sultan fährt im Lichtkegel mit."""
    P = F1._jagd(); L = Rennen(.75); LT,ST = turm_(None,.66,30); S,g,RA,BL = sultan_faehrt(); [o.data.materials.__setitem__(0,farbe('metall')) for o in g.children_recursive if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('rollerlicht')]; D = DA['tragen']; s1,s2 = satz('tragen',1),satz('tragen',2); vv = min(34,165/D); y = lambda t: 38-vv*t; k = Kam(24); LL = lampenlicht((0,0,0),1500,(1,.78,.44),.4); FL = lampenlicht((0,0,0),260,(1,.70,.44),.5)
    def u(t):
        Y = y(t); L(t,y,lambda q: vv); P(t,Y); X = L.R.w.location.x; b = .06*sin(t*22); [a.setze(((a.s*.40,0,1.24),(a.s*.74,-.10,1.50),(a.s*.56,-.18,2.02+b*.4))) for a in L.R.arme]; LT.location = (X,Y+.05,2.12+b); LT.rotation_euler = (-.10+.03*sin(t*9),.07*sin(t*5.3),t*.6); drehlicht(ST,t*3.2,.10); LL.id_data; o = bpy.data.objects; [setattr(q,'location',(X-.2,Y-2.6,5.6)) for q in o if q.type == 'LIGHT' and q.data == LL]; [setattr(q,'location',(X-1.2,Y-4.2,2.4)) for q in o if q.type == 'LIGHT' and q.data == FL]
        ys = Y+16-15.6*e(t,s1-.75,s1+.35); fahrend(S,g,RA,-1.05,ys,t,8); verschraenkt(S,e(t,s2-.1,s2+.2),(((-.36,0,1.46),(-.52,-.22,1.24),(-.30,-.40,1.26)),((.36,0,1.46),(.52,-.22,1.24),(.30,-.40,1.26)))); S.K.rotation_euler = (-.16,0,-.30*e(t,s2,s2+.3)); q = e(t,s1-.5,s1+.1); k(mix((-1.5,Y-9.4,.85),(-.6,Y-7.0,1.15),q), mix((.55,Y,3.75),(-.10,Y,2.35),q), 23+2*q, .05*sin(t*2.4), .012, t)
    return u
def dreh():
    """Der Turm steckt im Dach. Rüdiger dreht, und das Haus dreht sich mit."""
    gasse(); H = _hausturm(); LT,ST = turm_(H,.72,34); LT.location = (0,-.6,4.9); [setattr(o,'location',(0,0,-60)) for o in ()]; R = ruediger(2,.8); D = DA['dreh']; s1 = satz('dreh',1); zi = farbe('ziegel'); rnd = random.Random(2); RD = [quader((.95*cos(a),-.6+.95*sin(a),7.45-.35*abs(sin(a))),(.42,.36,.08),zi,H,.02,(rnd.uniform(-.6,.6),rnd.uniform(-.6,.6),a)) for a in [i*pi/8 for i in range(16)]]; FA = [(quader((0,0,0),(.38,.32,.07),zi,None,.02),rnd.uniform(-1,1),rnd.random(),rnd.uniform(.5,1.2)) for _ in range(16)]; St = staub(24,(.62,.52,.42)); k = Kam(27); R.w.parent = H; fl = flaeche((-5,-7,4),(.6,8,5),900,4,(1,.74,.50))
    def u(t):
        ru = [s1+.25+i*.42 for i in range(5)]; w = sum(raus(t,a,a+.20)*.36-.0*e(t,a+.2,a+.4) for a in ru); vor = .10*sin(t*7)*(t < s1); LT.rotation_euler = (0,.02*sin(t*30)*(t > s1),w*1.0+vor); H.rotation_euler = (0,.012*sin(t*24)*(t > s1+.2),w); LT.location.z = 4.9-.42*raus(t,s1+.2,D-.2)*1.0; a = -.95; R.w.location = (1.18*cos(a+vor),-.6+1.18*sin(a+vor),6.42); R.w.rotation_euler = (0,0,a-pi/2+pi+vor); R.steh(); [q.setze(((q.s*.40,0,1.24),(q.s*.62,-.30,1.20),(q.s*.52,-.66,1.28))) for q in R.arme]; R.w.location.z = 6.42+.05*abs(sin(t*9)); R.beine[0].rotation_euler[0] = .5*sin(t*9); R.beine[1].rotation_euler[0] = -.5*sin(t*9); R.K.rotation_euler = (0,0,2.2-.4*e(t,s1,s1+.3)); drehlicht(ST,t*1.6)
        for o,a_,ph,b in FA: r = ((t-s1-.3)*.9+ph)%1; an = t > s1+.3+ph*.6; o.location = (.6+a_*3.6,7.4-1.2*b*r,6.0+1.2*b*r-6.6*r*r) if an else (0,0,-9); o.rotation_euler = (6*r,5*r*a_,3*r)
        for o,ph,u_,s in St: r = ((t-s1)*.8+ph)%1; o.location = (.6+u_*4.4,7.2,.3+1.2*r); o.scale = (max(.001,s*2.2*sin(pi*r)*(t > s1+.2)),)*3
        z = e(t,s1-.35,s1+.15); k(mix((-1.2,-1.5,8.3),(-1.6,-9.6,2.2),z), mix((.7,9.6,8.6),(.7,9,6.1),z), 27-2*z, 0, .003+sum(stoss(t,a,.07) for a in ru), t)
    return u
def dunkel():
    """Nacht über Europa: Deutschland geht Reihe für Reihe aus, ein Strahl bleibt."""
    welt((.05,.08,.18),.50,(.002,.004,.012)); sterne(1600,900,4,.7); ort = erdkugel(); so = sonne((0,0,0),.30,(.45,.60,1),.02); z = ort(10.2,51.2); n = z.normalized(); so.rotation_euler = (-(n+Vector((-.6,.1,.3)))).to_track_quat('-Z','Y').to_euler(); D = DA['dunkel']; s1 = satz('dunkel',1); rnd = random.Random(5); lon = lambda x: 10.4+x*1.36; lat = lambda y: 51.0+y*.84; G = [[] for _ in range(8)]; A_ = []
    for _ in range(1900):
        x,y = rnd.uniform(-3.4,3.5),rnd.uniform(-4.2,4.9)
        if f3.innen(x,y): G[min(7,int((y+4.2)/9.1*8))].append((lon(x),lat(y),rnd.choice((.035,.045,.06,.10))))
    for l0,l1,b0,b1,m in ((-1,5.2,44.5,49.3,260),(16,24,49.5,54,240),(8,12.5,44.6,46,60),(13,17,48.6,50.4,70),(-2.5,0,51,53.5,90),(4.2,6,51,53,70),(16,21,46,48,90)): A_ += [(rnd.gauss((l0+l1)/2,(l1-l0)*.30),rnd.gauss((b0+b1)/2,(b1-b0)*.28),rnd.choice((.025,.035,.05,.08))) for _ in range(m)]
    mg = leucht('stadtlicht_n',(1,.60,.22),9)
    def lichter(L): P = [(*ort(l,b,.35),r,r,r) for l,b,r in L]; return netzkopien(P,mg,(6,4))
    GR = [lichter(L) for L in G if L]; lichter(A_); BS = gelenk('Strahl'); BS.location = ort(9.8,51.6,.2); BS.rotation_euler = (n+Vector((-.12,0,.10))).to_track_quat('X','Z').to_euler(); f3.strahl(BS,(0,0,0),30,1.5,'strahl_nacht',.45); GL = kugel(tuple(ort(9.8,51.6,.3)),1,glut('hausglut',(1,.74,.34),30)); k = Kam(32); ta = .55; os_ = n.cross(Vector((0,0,1))).normalized()*-1; no = n.cross(os_).normalized(); no = no if no.z > 0 else -no
    def u(t):
        dt = max(.12,(s1-ta-.25)/8)
        for i,o in enumerate(GR): a = ta+dt*i; an = t < a or a+.07 < t < a+.12; o.scale = (1,1,1) if an else (.0001,)*3
        r = raus(t,s1-.05,s1+.12); BS.scale = (max(.001,r),)*3; GL.scale = (max(.001,.75*r*(1+.08*sin(t*40))),)*3; q = e(t,0,D); k(mix(z+n*36+os_*-2+no*-12,z+n*30+os_*-5+no*-14,q), z+n*.5+no*1.0, 32, 0, .02+stoss(t,s1,.25), t)
    return u
def schiff():
    """Ein Schiff schiebt sich durch die Wohnstraße und bleibt vor dem Gartentor stehen."""
    gasse(False); H = _hausturm(); LT,ST = turm_(H,.72,34); LT.location = (0,-.6,4.5); D = DA['schiff']; s1 = satz('schiff',1); th = s1+.15; F_ = gelenk('SchiffG'); w = foto('sw','white_rough_plaster',3.0,(1.05,1.05,1.02),.2,1.5,.2); r = foto('sr','white_rough_plaster',3.0,(1.0,.13,.06),.3,1.0,.3); P = [(-2.3,16),(-2.3,2.0),(-1.7,.4),(-.8,-.8),(0,-1.4),(.8,-.8),(1.7,.4),(2.3,2.0),(2.3,16)]; n = len(P)
    for a,b,z0,z1,m in ((.62,.80,0,1.3,r),(.80,1.12,1.3,4.6,w)): netz([(x*a,y if y > 10 else y*a+(1-a)*2,z0) for x,y in P]+[(x*b,y if y > 10 else y*b+(1-b)*2,z1) for x,y in P],[(i,i+1,n+i+1,n+i) for i in range(n-1)]+[tuple(range(n,2*n))],m,F_).data.shade_flat()
    quader((0,5.4,5.7),(3.6,4.2,2.2),w,F_,.10); quader((0,3.26,6.0),(3.2,.10,.75),leucht('bruecke_n',(1,.72,.38),4),F_,.01); quader((0,3.3,7.0),(4.2,1.0,.16),r,F_,.03); zylinder((0,6.4,7.7),.55,2.0,r,F_); zylinder((0,6.4,8.5),.57,.35,farbe('metall'),F_); schlauch([(P_[0]*1.14,P_[1]*1.14-.28,5.1) for P_ in P[1:8]],.035,farbe('metall'),F_); [schlauch([(P_[0]*1.14,P_[1]*1.14-.28,4.6),(P_[0]*1.14,P_[1]*1.14-.28,5.1)],.03,farbe('metall'),F_) for P_ in P[1:8]]; an_ = farbe('metall'); [ring((s*1.35,-.05,3.4),.22,.06,an_,F_,(pi/2,0,s*.9)) for s in (-1,1)]
    sg = gelenk('Name',F_,(0,-2.05,3.35)); sg.rotation_euler = (.16,0,0); quader((0,.06,0),(3.0,.08,.62),mat('tinte_s',(.03,.05,.16),.5),sg,.04); schrift('MS ABGEBOGEN',(0,-.02,0),.36,farbe('weiss'),sg)
    LS = [kugel((s*1.1,-.55,4.75),.13,leucht('bugl',(1,.85,.6),30),F_) for s in (-1,1)]; R = ruediger(3,.5); V_ = taube((-3.6,-3.0,.06),.5); St = staub(30,(.60,.56,.52)); BR = [(quader((0,0,0),(.55,.42,.10),bpy.data.materials['m_asphalt'],None,.02),random.Random(i).uniform(-1,1),random.Random(i+40).random(),random.Random(i+9).uniform(.5,1.2)) for i in range(24)]; k = Kam(25); fl = flaeche((-7,-6.5,2.6),(-1,-3.5,1.4),240,2,(1,.76,.52)); lb = lampenlicht((0,0,0),700,(1,.85,.62),.4); LO = next(o for o in bpy.data.objects if o.type == 'LIGHT' and o.data == lb)
    def u(t):
        q = raus(t,-.6,th); x = .9+34*(1-q); F_.location = (x,-6.9,-.10+.05*sin(t*3)); F_.rotation_euler = (.015*sin(t*2.6),.02*sin(t*3.1),-pi/2); LO.location = (x-3.4,-6.9,3.6); drehlicht(ST,t*1.4); R.ort(-2.3,-4.15,.05,.55); R.steh(); R.K.rotation_euler = (-.30*e(t,s1-.4,s1),0,.25+.35*e(t,.3,.6)-1.25*e(t,s1+.55,s1+.8)); R.strähne.rotation_euler = (.5*(1-q)*sin(t*20),.0,0); V_.rotation_euler = (0,0,.5+1.1*e(t,.5,.55)); f = max(0,t-s1+.35); V_.location = (-3.6-1.3*f,-3-.6*f,.06+1.9*f)
        v = (1-q)
        for o,ph,u_,s in St: r = (ph+t*1.3)%1; o.location = (x-.6+3.5*r,-6.9+u_*2.2,.1+.9*r); o.scale = (max(.001,s*2.0*sin(pi*r)*min(1,v*5)),)*3
        for o,a,ph,b in BR: r = (ph+t*1.5)%1; o.location = (x-1.5+2.4*r,-6.9+a*(1.2+1.6*r),.02+3.4*b*r*(1-r)) if v > .03 else (o.location.x,o.location.y,.05); o.rotation_euler = (5*r*b,4*r*a,3*r)
        z = e(t,.2,s1); k(mix((-9.0,-5.3,1.25),(-8.2,-5.5,1.35),z), mix((6,-6.0,2.5),(1.5,-5.75,2.75),z), 22, .02, .010*min(1,v*4+.2)+stoss(t,th,.10), t)
    return u
def riesenlampe(z=3.6):
    """Das Oberteil des Leuchtturms hängt als Lampe von der Decke."""
    g = gelenk('Riesenlampe',None,(0,1.7,z)); d = mat('lt_dunkel',(.05,.055,.07),.4); kugel((0,0,0),(.62,.62,.74),leucht('rl',(1,.84,.52),22),g); [ring((0,0,q),.66-abs(q)*.25,.035,d,g,(0,0,0)) for q in (-.45,0,.45)]; [schlauch([(.66*cos(a),.66*sin(a),-.6),(.70*cos(a),.70*sin(a),0),(.60*cos(a),.60*sin(a),.7)],.025,d,g) for a in [i*pi/4 for i in range(8)]]; zylinder((0,0,1.0),.95,.5,foto('lt_rot','white_rough_plaster',2.0,(1.15,.16,.07),.5,1.1,.3),g); return g
def schwester():
    """Der Flur ist gleißend hell. Gisela kommt herein, Sultan verkauft Sonnenbrillen."""
    flur_(5.2); G = riesenlampe(3.7); lampenlicht((0,.7,3.3),900,(1,.84,.58),.6); flaeche((0,-6,3.8),(0,0,1.4),380,2.5,(1,.88,.70)); D = DA['schwester']; s1,s2 = satz('schwester',1),satz('schwester',2); R = ruediger(4,.6); GI = gisela(); d = mat('sonnenbrille',(.01,.01,.012),.06); br = gelenk('Brille',GI.K,(0,0,0)); [quader((s*.16,-.425,.07),(.25,.05,.17),d,br,.03) for s in (-1,1)]; quader((0,-.43,.10),(.12,.03,.03),d,br,.01); S = sultan(1.0); BL_ = gelenk('Bauchladen',S.w,(0,-.62,1.02)); quader((0,0,0),(1.05,.52,.09),farbe('holz'),BL_,.02); q_ = quader((0,-.275,-.13),(1.05,.03,.30),farbe('gelb'),BL_,.005); schrift('BRILLEN 50 €',(0,-.30,-.13),.135,farbe('rot'),BL_)
    for i in range(4): b = gelenk('B',BL_,(-.36+.24*i,-.02,.085)); b.rotation_euler = (-.5,0,0); m = farbe(('orange','tuerkis','lila','rot')[i]); [quader((s*.052,0,0),(.09,.02,.07),d,b,.01) for s in (-1,1)]; quader((0,-.005,.034),(.20,.022,.014),m,b,.002)
    [schlauch([(s*.45,-.45,1.06),(s*.36,-.30,1.35),(s*.20,-.02,1.62)],.022,farbe('orange'),S.w) for s in (-1,1)]; SF = [quader((0,0,0),(.17,.008,.34),mat('schein',(.16,.42,.20),.8),None,0) for _ in range(1)]; k = Kam(28)
    def u(t):
        q = e(t,.0,.95); GI.ort(.05,3.6-2.9*q,.03,0); geh(GI,t,2.0) if q < 1 else [setattr(b,'rotation_euler',(0,0,0)) for b in GI.beine]; ar = e(t,.75,.95)*(1-e(t,s1+.55,s1+.80)); GI.arme[1].setze(armmix(((.42,0,1.16),(.62,-.10,.95),(.52,-.22,.75)),((.42,0,1.16),(.70,-.42,1.42),(.10,-.72,1.72)),ar)); b_ = raus(t,s1+.55,s1+.72); br.scale = (max(.001,b_),)*3; br.location = (0,-.5*(1-b_),.6*(1-b_)); GI.K.rotation_euler = (.18*ar,0,.10+.35*e(t,s2,s2+.3)); R.ort(-1.35,.35,.03,.22); R.steh(); R.K.rotation_euler = (0,0,.55*e(t,.5,.8)); sx = 3.4-2.15*raus(t,s2-.35,s2+.10); S.ort(sx,-.35,.03,-.30); [a.setze(((a.s*.36,0,1.46),(a.s*.60,-.20,1.16),(a.s*.42,-.56,1.10))) for a in S.arme]; S.K.rotation_euler = (-.14,0,-.10); [setattr(o,'location',(0,0,-9)) for o in SF]
        z = e(t,s2-.35,s2+.10); k(mix((.1,-6.4,1.70),(.18,-5.7,1.55),z), mix((-.10,0,1.95),(.05,0,1.45),z), 27, 0, .003, t)
    return u
def pointe():
    """Rüdigers Stecker ist gezogen, Sultans steckt drin. Die Kamera folgt dem Kabel bis zum Roller."""
    welt((.55,.52,.62),.70); wa = foto('p_wand','red_brick_03',2.0,(1.0,.86,.76),.8,1.25,.3); quader((3,.12,2.6),(24,.2,6.4),wa,None,0); quader((3,-4,-.05),(24,9,.1),foto('p_pfl','concrete_pavers',2.4,(1,.92,.84),.8,1.2,.35),None,0); flaeche((-1.5,-5.5,3.6),(0,0,1.6),420,2.4,(1,.80,.56)); flaeche((6.5,-5.5,3.8),(5,0,1.3),460,2.4,(1,.78,.56)); flaeche((2.5,-3,5.4),(2.5,0,1),220,2.0,(.55,.68,1)); N = Netze(); rnd = random.Random(3); [N.q((x,-.04,1.15),(.08,.08,2.3),'metall') for x in (2.4,)]; N.q((2.95,-.02,2.7),(1.0,.12,1.3),'creme'); N.q((2.95,-.07,2.7),(.82,.06,1.12),'warm'); N.q((2.95,-.10,2.7),(.05,.05,1.12),'creme'); N.fertig(None,.01); BU = [busch(q,8+i,130,.05) for i,q in enumerate(((.85,.07,.05),(.95,.42,.04),(.90,.86,.80)))]; [(setattr(c,'location',(x,-.35,.25)),setattr(c,'scale',(1.3,)*3)) for i,x in enumerate((1.3,1.8,2.3,2.8,3.3,7.4,7.9,8.4)) for c,_ in (kopie(BU[i%3]),)]; [setattr(b,'location',(0,0,-40)) for b in BU]
    KA = gelenk('Kasten',None,(.10,-.05,1.75)); KA.scale = (1.18,1,1.18); quader((0,0,0),(1.35,.22,1.25),farbe('metall'),KA,.03); quader((0,-.115,0),(1.20,.02,1.10),farbe('creme'),KA,.01); quader((0,-.13,.40),(1.12,.02,.24),mat('dunkel',DUNKEL,.15),KA,.005); schrift('STROM: RÜDIGER',(0,-.145,.40),.145,farbe('weiss'),KA); tk = quader((-.98,-.42,0),(.04,.74,1.25),farbe('metall'),KA,.01)
    for x,tx,f in ((-.30,'FLUR','weiss'),(.30,'SULTAN','lila')): quader((x,-.135,-.10),(.40,.03,.40),farbe('weiss'),KA,.03); zylinder((x,-.15,-.10),.13,.03,mat('dosengrau',(.55,.55,.53),.4),KA,(pi/2,0,0)); quader((x,-.14,-.42),(.56,.02,.19),farbe('gelb'),KA,.003); schrift(tx,(x,-.155,-.42),.125,mat('dunkel',DUNKEL,.15),KA)
    or_ = farbe('orange'); ST2 = zylinder((.455,-.30,1.63),.115,.24,or_,None,(pi/2,0,0)); ST1 = gelenk('Stecker'); zylinder((0,0,0),.105,.24,farbe('weiss'),ST1,(pi/2,0,0)); [zylinder((s*.045,.17,0),.014,.12,mat('chrom',(.5,.5,.52),.2),ST1,(pi/2,0,0)) for s in (-1,1)]; schlauch([(.455,-.42,1.63),(.62,-.75,1.2),(.9,-.95,.05),(1.8,-1.25,.035),(2.9,-.85,.035),(4.0,-1.35,.035),(4.8,-1.0,.05),(4.95,-1.1,.45)],.035,or_); S,g,RA,BL = sultan_faehrt(); g.location = (5.25,-1.15,0); g.rotation_euler[2] = -.35; S.w.parent = None; S.w.scale = (1,1,1); AK = gelenk('Akku',g,(0,-.36,1.42)); quader((0,0,0),(.62,.03,.26),mat('dunkel',DUNKEL,.15),AK,.02); BA_ = [quader((-.21+.105*i,-.02,0),(.085,.02,.17),leucht('akku',(.25,1,.35),5),AK,.005) for i in range(5)]; R = ruediger(4,.5); D = DA['pointe']; s1 = satz('pointe',1); k = Kam(30); KW = schlauch([(0,0,0)]*3,.028,farbe('weiss')); 
    def u(t):
        zu = e(t,s1-.35,s1+1.35); R.ort(-1.55,-.95,.0,pi/2-.12); R.steh(); h = e(t,.25,.55); R.arme[1].setze(STEH_R); R.arme[0].setze(armmix(STEH_L,((-.40,0,1.24),(-.62,-.40,1.18),(-.40,-.72,1.40)),h)); R.K.rotation_euler = (.15*h,0,-.35*h+.35*e(t,s1-.6,s1-.3)); bpy.context.view_layer.update(); p = R.w.matrix_world@Vector((-.36,-.84,1.50)) if h > .05 else Vector((-.7,-1.0,.06)); ST1.location = p; ST1.rotation_euler = (0,0,.5); a,b = p+Vector((-.05,-.10,0)),Vector((-.62,-.55,.02))
        for q,o in zip(KW.data.splines[0].bezier_points,(a,(a+b)/2+Vector((.12,-.12,-.3)),b)): q.co = o; q.handle_left_type = q.handle_right_type = 'AUTO'
        S.w.location = (6.35,-1.0,0); S.w.rotation_euler = (0,0,-.42); [setattr(b_,'rotation_euler',(0,0,0)) for b_ in S.beine]; verschraenkt(S); S.K.rotation_euler = (-.16,0,-.05-.30*e(t,s1+1.4,s1+1.7)); n = int((t*3.2)%6); [setattr(o,'scale',(1,1,1) if i < n or t > s1+1.9 else (.001,)*3) for i,o in enumerate(BA_)]
        x = .0+5.75*zu; ti = math.sin(pi*zu); k((x-.55+.45*zu,-5.5+1.1*ti,1.75-.75*ti), (x-.22+.17*zu,-.7,1.62-.95*ti-.12*zu), 32-3*zu, 0, .003, t)
    return u
ende3 = lambda: ende('RASEN MÄHEN','RUHE AB 12 UHR','ohne')
BAU3 = {'flur':flur,'leiter':abends(leiter),'knopf':abends(nahe('knopf',(-2.0,-2.45,.05),.10,0,lambda: gasse())),'turm':turm,'dach':abends(dach),'fern':abends(fern),'tragen':abends(tragen),'dreh':abends(dreh),'ham2':nahe('ham2',(0,0,.03),0,2,lambda: (flur_(5.2),riesenlampe(3.9),lampenlicht((0,-1.4,3.4),420,(1,.80,.52),.5),flaeche((-2,-4.5,3),(0,0,1.6),150,2,(1,.85,.65)))),'dunkel':dunkel,'schiff':abends(schiff),'schwester':schwester,'pointe':pointe,'ende':ende3,'ham3':ham3}
SCHNITTE = [(n,a,b,BAU3[n]) for n,a,b in PLAN['schnitt']]
if __name__ == '__main__': werkzeug.haupt(SCHNITTE)
