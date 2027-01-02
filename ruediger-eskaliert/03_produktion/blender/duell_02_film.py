"""Duell 2: Nur einer fliegt nach Mallorca. Aufruf wie folge_01_film.py. Schnittplan: ton/plan_duell_02.json"""
import os; os.environ['RUEDI_PLAN'] = 'plan_duell_02.json'
from duell_01_film import *
stadt.licht = TAGLICHT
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
def autobahn(y0=70, y1=-260):
    stadt.licht(); wi = foto('m_wiese','leafy_grass',5.0,(.75,1.15,.40),.8,1.1,.4); m = (y0+y1)/2; l = y0-y1; quader((0,m,-.12),(166,l,.2),wi,None,0); quader((0,m+10,-.005),(13.6,l+20,.03),foto('autob','asphalt_02',4.0,(1.0,1.0,1.05),.5,1.25,.3),None,0); w = farbe('strich'); [quader((x,m,.016),(.20,l,.008),w,None,0) for x in (-5.7,5.7)]; [quader((0,y0-10*i,.016),(.18,5,.008),w,None,0) for i in range(int(l/10))]; N = Netze()
    for s in (-1,1): N.q((s*7.3,m,.72),(.08,l,.32),'grau'); [N.q((s*7.35,y0-4*i,.36),(.10,.14,.72),'grau') for i in range(int(l/4))]
    N.fertig(None,0); umland(70,False,8); BA = [baum(41),baum(44)]; rn = random.Random(3); [(setattr(q,'location',(s*rn.uniform(11,26),y0-9*i-rn.uniform(0,6),0)),setattr(q,'scale',(rn.uniform(1.1,1.8),)*3)) for i in range(int(l/9)) for s in (-1,1) for q,_ in (kopie(BA[rn.randrange(2)]),)]; [setattr(b,'location',(0,0,-90)) for b in BA]; luftdunst()
def autobahnschild(y, text, km, rz=0):
    g = gelenk('ABS',None,(0,y,0)); g.rotation_euler[2] = rz; m = farbe('grau'); [zylinder((s*7.7,0,3.4),.14,6.8,m,g) for s in (-1,1)]; quader((0,0,6.7),(15.6,.18,.18),m,g,0); quader((0,-.12,5.9),(8.4,.10,2.3),mat('schild_bl',(.01,.10,.42),.35),g,.06); schrift(text,(0,-.19,6.15),.95,farbe('weiss'),g); schrift(km,(0,-.19,5.15),.62,farbe('weiss'),g)
def gipfel(x, y, r, h, seed):
    """Zackiger Berg, oben Schnee."""
    from werkzeug import mix as _m; n,m_ = 110,40; rn = random.Random(seed); ph = [rn.uniform(0,6) for _ in range(6)]; v = []
    for j in range(m_+1):
        q = j/m_
        for i in range(n): a = 2*pi*i/n; z = 1+.16*sin(3*a+ph[0])+.10*sin(7*a+ph[1]+q*3)+.07*sin(13*a+ph[2]+q*7)+.035*sin(29*a+ph[3]+q*17)+.03*sin(47*a+ph[4]-q*23); R_ = r*(1-q)**1.15*z+.9*(q > .99)*0+.75*q; v.append((x+R_*cos(a),y+R_*sin(a),h*q*(1+.05*sin(5*a+ph[3])*(1-q))-1.5))
    v.append((x,y,h-1.5)); F_ = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m_) for i in range(n)]; gr = lambda f: (f[0]//n)/m_ > .52+.10*sin((f[0]%n)/n*2*pi*6+ph[4])+.05*sin((f[0]%n)/n*2*pi*15)+.03*sin((f[0]%n)/n*2*pi*37); fe = foto('fels2','white_rough_plaster',4.0,(.46,.47,.52),1.4,1.2,.5); sn = mat('schneefeld',(.44,.52,.66),.7); ma = foto('alm','leafy_grass',5.0,(.7,1.0,.4),.8,1.0,.4); T = {'s':[],'f':[],'m':[]}; [T['s' if gr(f) else 'm' if (f[0]//n)/m_ < .16+.05*sin((f[0]%n)/n*2*pi*7) else 'f'].append(f) for f in F_]; T['s'] += [(m_*n+i,m_*n+(i+1)%n,(m_+1)*n) for i in range(n)]; [netz(v,T[a],b) for a,b in (('s',sn),('f',fe),('m',ma)) if T[a]]
def faehre():
    """Fähre, Bug bei -y. Heck offen mit Autodeck, oben Reling."""
    g = gelenk('Faehre'); w = mat('fl_w',(.86,.87,.90),.25); bl = mat('schiff_bl',(.01,.10,.30),.35); karosse([(-19,.6,-1.5,4.2),(-17,2.4,-1.8,4.0),(-12,5.2,-2,3.8),(-4,6.2,-2,3.6),(8,6.2,-2,3.6),(15,6.1,-2,3.6),(15.4,5.9,-1.6,3.4)],w,g,7); quader((0,0,.5),(12.52,25,.9),bl,g,.1) if False else None; [quader((s*6.18,2,1.2),(.12,24,1.0),bl,g,0) for s in (-1,1)]; quader((0,0,4.9),(9.6,20,2.6),w,g,.25); quader((0,-2,7.2),(8.0,13,2.2),w,g,.25); quader((0,-8.4,7.5),(7.4,.3,1.1),mat('fl_glas',(.03,.05,.08),.08),g,.05); [quader((s*4.84,-7.5+1.9*i,5.2),(.06,1.1,.9),mat('fl_glas',(.03,.05,.08),.08),g,.05) for s in (-1,1) for i in range(9)]; zylinder((0,2.0,9.6),1.2,3.0,farbe('orange'),g,bevel=.1); zylinder((0,2.0,10.5),1.22,.5,bl,g)
    m = farbe('weiss'); [quader((0,15.1,3.8+.45*i),(11.4,.07,.07),m,g,0) for i in (1,2)]; [quader((-5.6+1.4*i,15.1,4.1),(.07,.07,1.2),m,g,0) for i in range(9)]; quader((0,12.6,3.62),(11.6,5.2,.10),foto('deck','oak_wood_planks',1.6,(.9,.7,.5),.4,1.2,.3),g,0); q = gelenk('Heck',g,(0,15.52,1.5)); q.rotation_euler[2] = pi; quader((0,0,0),(9.4,.10,2.4),bl,q,.06); schrift('MALLORCA',(0,-.07,-.28),1.35,farbe('weiss'),q); return g
def hafenkulisse():
    stadt.licht(); quader((0,1.90,-3.2),(500,.6,5.9),foto('kaiwand','concrete_pavers',3.0,(.60,.60,.60),.7,1.25,.5),None,0); W = flaeche_(1.9,1500,1400,-1.3,wasser('hafenw',(.012,.19,.25),.75,.6),.05); pf = foto('kai','concrete_pavers',3.0,(.95,.92,.88),.7,1.25,.3); quader((0,-58,-.4),(500,120,.8),pf,None,0); quader((0,2.0,.06),(500,.6,.16),farbe('gelb'),None,.02); [zylinder((x,1.3,.35),.22,.7,mat('poller',(.05,.055,.07),.5),None,bevel=.06) for x in (-9,-4.2,4.6,9.5)]; N = Netze(); rn = random.Random(3)
    for i in range(16): x = 16+rn.uniform(0,30); N.q((x,-3-rn.uniform(0,8),1.3+2.6*(i%3)),(6,2.4,2.5),rn.choice(('orange','tuerkis','rot','blau','gelb')))
    for i in range(16): x = -16-rn.uniform(0,30); N.q((x,-3-rn.uniform(0,8),1.3+2.6*(i%3)),(6,2.4,2.5),rn.choice(('orange','tuerkis','rot','blau','gelb')))
    for x,y,r in ((-260,620,120),(210,760,160),(60,980,200)): N.k((x,y,-4),(r,r*.4,r*.28),'laub2')
    N.fertig(None,.02); luftdunst(900,(.60,.74,.92),.9,70); return W
def wohn_(offen=False):
    """Rüdigers Wohnzimmer wie am Ende von Duell 1. Gibt (Sofa, lockeres Brett, Flickteile) zurück."""
    wohnzimmer(); vor = set(bpy.data.objects); LB = flickwerk(); T = [o for o in bpy.data.objects if o not in vor and o.parent is None]; SO = gelenk('Sofa',None,(-1.0,-.6,0)); SO.scale = (1.15,)*3; sofa_(SO); return SO,LB,T
def sitzt(R, x=-1.0, y=-.72): R.ort(x,y,.02,0); sitzen(R); [a.setze(((a.s*.40,0,1.24),(a.s*.62,-.26,1.0),(a.s*.34,-.60,.86))) for a in R.arme]
def tv_(): g,A = fernseher(gelenk('TVO',None,(0,-60,60))); quader((0,-59,60),(30,.1,30),mat('schwarz_w',(.004,.004,.006),1),None,0); return A
def sofa():
    """Rüdiger schaut fern, hinter ihm das vernagelte Loch. Dann das Angebot."""
    wohn_(); A = tv_(); D = DA['sofa']; z1 = satz('sofa',1)-.06; R = ruediger(4,.3); R.w.scale = (.92,)*3; c = Corsa(fahrer=False); c(2.25,-.1,0,0,0); k = Kam(30); L = flaeche((-1.0,-4.6,1.5),(-1.0,-.6,1.3),130,1.8,(.55,.78,1)); K_ = kugel((0,0,0),(.055,.02,.055),farbe('gelb'))
    def u(t):
        n = schnitt_(t,z1); A.scale = (1+.06*sin(t*9),)*3; L.data.energy = 130*(1+.18*sin(t*13)+.1*sin(t*29)); sitzt(R); R.K.rotation_euler = (.04+.02*sin(t*2),0,.05*sin(t*1.1)); K_.location = (0,0,-9)
        if n == 0: k(mix((.4,-7.4,2.0),(-.5,-5.0,1.65),e(t,0,z1)), mix((-.1,0,1.75),(-.95,-.5,1.45),e(t,0,z1)), 29, 0, .002, t)
        else: q = e(t,z1,D); k(mix((0,-64.6,60.1),(-.12,-63.0,60.02),q),mix((0,-60,60.05),(-.12,-60,60.02),q),40,0,.002,t)
    return u
def auftritt():
    """Die Bretter fliegen weg, Sultan lehnt im Loch und isst Erdnüsse. Standbild mit Name."""
    SO,LB,T = wohn_(); D = DA['sultan']; s1 = satz('sultan',1); tf = s1-.08; tb = tf-.34; R = ruediger(4,.3); R.w.scale = (.92,)*3; c = Corsa(fahrer=False); c(2.25,-.1,0,0,0); S = sultan(1.04); ST = ueberstrahl(None,7.5); ST.location = (.1,6.2,2.1); rn = random.Random(7); LB.rotation_euler = (0,-1.15,0); FT = [(o,Vector(o.location),Vector(o.rotation_euler),rn.uniform(-1,1),rn.uniform(.5,1.3),rn.uniform(-1,1)) for o in T]; k = Kam(30); di = Ding(); F = flaeche((1.4,-.6,3.6),(.1,2.9,1.8),0,1.4,(1,.95,.9)); nu = mat('nuss',(.62,.36,.13),.6); NU = [kugel((0,0,0),(.045,.06,.040),nu) for _ in range(4)]; WO = [(kugel((0,0,0),1,dunst('staub_l',(.74,.66,.56),.14)),rn.uniform(-1,1),rn.random(),rn.random()) for _ in range(26)]
    def u(t):
        T_ = min(t,tf); r = max(0,T_-tb); sitzt(R); R.K.rotation_euler = (.04,0,.10*sin(t)+2.1*e(t,tb+.1,tb+.4)); R.strähne.rotation_euler = (-.9*e(T_,tb,tb+.1),0,0)
        for i,(o,p,d,a,h,w) in enumerate(FT): o.location = p+Vector((a*3.2*r,-5.2*h*r,2.4*h*r-3.0*r*r)); o.rotation_euler = (d.x+6*r*w,d.y+3*r*a,d.z+2*r*w); o.hide_render = t > tf+.03 and o.location.y < 2.5; [setattr(q,'hide_render',o.hide_render) for q in o.children_recursive]
        x = .15; q = raus(T_,tb+.02,tf); S.ort(x,4.6-1.55*q,-.02,.10); S.w.rotation_euler[0] = .16*q; kau = .35*abs(sin(t*9))*(t > tf+.45); an = t > tf+.05
        S.arme[0].setze(((-.36,0,1.46),(-.72,-.30,1.22),(-.66,-.62,1.00))); hb = (.5+.5*sin((t-tf)*5.2)) if an else .2; S.arme[1].setze(((.36,0,1.46),(.72,-.24,1.14),(.46-.10*hb,-.52,1.18+.50*hb))); S.K.rotation_euler = (-.16*q,0,-.10); S.mund(kau,.5,.5); bpy.context.view_layer.update(); M = S.w.matrix_world
        for i,o in enumerate(NU): o.location = M@(S.arme[1].ende+Vector((.05*(i%2)-.02,-.03*(i//2),.10+.02*i)))
        for o,a,h,p in WO: q_ = (T_-tb)*1.3-p*.3; o.location = (a*(1.9+1.1*max(0,q_)),2.3-1.6*max(0,q_)*h,.5+2.6*h+.5*max(0,q_)); o.scale = (max(.001,(.3+1.0*q_)*(1-q_)**.7*(1-e(t,tf+.1,tf+.9))) if 0 < q_ < 1 else .001,)*3
        p = raus(t,tf,tf+.16); a = 1-e(t,D-.20,D-.04); ST.rotation_euler = (0,.35*t,0); ST.scale = (max(.001,p*a),)*3; F.data.energy = 130*p; di(S,t,tf+.62,0,1)
        z = raus(t,tf,tf+.14); k(mix(mix((-.9,-6.2,1.9),(-.7,-5.3,1.8),e(t,0,tf)),(.35,-1.15+.35*e(t,tf+.2,D),1.95),z), mix((-.3,1,1.8),(.16,3.0,1.72),z), 28+6*z, .05*p*a, .06*math.exp(-(t-tf)*7) if t >= tf else .004+stoss(t,tb,.06), t)
    return u
def ort():
    """Der Hinweis im Fernsehen, dann der Blick zwischen den beiden."""
    SO,LB,T = wohn_(); [setattr(o,'location',(0,0,-9)) for o in T]; A = tv_(); D = DA['ort']; z1 = satz('ort',1)-.06; R = ruediger(4,.3); R.w.scale = (.92,)*3; S = sultan(1.04); c = Corsa(fahrer=False); c(2.25,-.1,0,0,0); k = Kam(40); di = Ding(); L = flaeche((-1.0,-4.6,1.5),(-.6,0,1.3),150,1.8,(.55,.78,1)); L2 = flaeche((1.3,.6,2.6),(.2,2.6,1.75),70,.8,(1,.94,.88)); tw = satz('ort',1)+.95
    def u(t):
        n = schnitt_(t,z1); A.scale = (1+.06*sin(t*9),)*3; sitzt(R,-.95); S.ort(.20,3.05,-.02,.10); S.w.rotation_euler[0] = .16; S.arme[0].setze(((-.36,0,1.46),(-.72,-.30,1.22),(-.66,-.62,1.00))); S.arme[1].setze(((.36,0,1.46),(.72,-.30,1.22),(.60,-.62,1.00))); S.mund(0,.2,.9); q = e(t,tw,tw+.16); q2 = e(t,D-.34,D-.2); R.K.rotation_euler = (.02,0,1.9*q*(1-q2)); S.K.rotation_euler = (-.05+.20*q*(1-q2),0,-.55*q*(1-q2)); di(S,t,tw+.55,0,.8); R.w.location.z -= .25*q2*0
        if n == 0: q = e(t,0,z1); k(mix((0,-64.0,60.0),(0,-63.5,59.60),q),mix((0,-60,60.0),(0,-60,59.50),q),40,0,.002,t)
        else: k(mix((-.55,-5.0,1.60),(-.45,-4.5,1.62),e(t,z1,D)), (-.28,1,1.52), 34, 0, .003, t)
    return u
def haustuer():
    """Der Corsa kommt durch die Haustür, samt Haustür. Sultan parkt daneben schon aus."""
    tags(lambda: gasse(False)); D = DA['haustuer']; s1 = satz('haustuer',1); ti = s1-.16; X = .6; Y0 = 7.66; c = Corsa(); tg,F,fl = dachturbine(c); motor(c.A); b = Bmw(); AU = auspuff(b); k = Kam(24); rn = random.Random(4); zi = foto('g_ziegel','red_brick_03',2.0,(.95,.80,.70),.7,1.15,.3); v = 13; LI_ = flaeche((-4.5,-1.5,3.6),(-.5,3,1.2),240,2,(1,.90,.82)); LI_.visible_glossy = False
    r_ = [1.55*(.80+.30*rn.random()) for _ in range(22)]; LO = netz([(X+1.0*q*sin(2*pi*i/22),7.605,max(.05,1.55+q*cos(2*pi*i/22))) for i,q in enumerate(r_)],[tuple(range(22))],mat('lochdunkel',(.012,.010,.010),1)); RA_ = [quader((X+1.03*q*sin(2*pi*i/22),7.58,max(.08,1.55+q*cos(2*pi*i/22))),(.34,.20,.20),zi,None,.02,(0,i*.9,0)) for i,q in enumerate(r_)]; TU = gelenk('Tuer'); quader((0,0,1.12),(1.02,.10,2.15),mat('tuer',PETROL,.4),TU,.03); kugel((.38,-.09,1.1),.06,mat('knopf',ORANGE,.22),TU); ZI = [(quader((0,0,0),(rn.uniform(.16,.42),.16,rn.uniform(.10,.30)),zi,None,.015),rn.uniform(-1,1),rn.uniform(.3,1.2),rn.uniform(.3,1.2)) for i in range(70)]; ST = [(kugel((0,0,0),1,dunst('staub_h',(.74,.66,.56),.20)),rn.uniform(-1,1),rn.random(),rn.random()) for _ in range(40)]
    yc = lambda t: Y0+.6-v*(t-ti) if t < ti+.55 else Y0+.6-v*.55-1.3*raus(t,ti+.55,ti+1.2)
    def u(t):
        im = t-ti; qx = e(t,ti,ti+.55); hup = .05*abs(sin(t*23))*(0 < im < .6); c(X-1.95*qx,yc(t) if im > -.02 else 60,t,v if im < .6 else 0,-.34*sin(pi*min(1,qx)),.06*sin(max(0,im)*12)*math.exp(-max(0,im)*3),0,hup); F.rotation_euler = (0,t*14,0); fl(t,.35 if im > 0 else 0,1.6); c.F.K.rotation_euler = (.0,0,-.3*e(t,ti+.9,ti+1.2)); [setattr(o,'hide_render',im < 0) for o in [LO]+RA_]; c.F.strähne.rotation_euler = (.9*(0 < im < .8),0,0)
        r = max(0,im); TU.location = (X+.35*r,7.52-7.5*r,2.4*r-1.9*r*r); TU.rotation_euler = (-1.9*r,.25*r,.5*r); TU.scale = (1,)*3
        for o,a,w,h in ZI: q = min(r,1.1); o.location = (X+a*(.9+4.0*q*h),7.4-7.0*w*q,max(.08,.3+2.6*h+3.2*h*q-5.6*q*q)); o.rotation_euler = (9*q*w,7*q*a,5*q); o.scale = (1 if im > 0 else .001,)*3
        for o,a,w,h in ST: q = (im-.10*h)/1.5; o.location = (X+a*(1.3+1.8*max(0,q)),7.3-4.5*w*max(0,q)**.6,.5+2.4*h+1.3*max(0,q)); o.scale = (max(.001,(.35+1.0*q**.5)*(1-q)**.7) if 0 < q < 1 else .001,)*3
        xb = 5.5-26*max(0,t-ti-.95)**1.3; b(xb,-5.6,t,20,-pi/2); AU(t,.5*(t > ti+.9),1.5); b.F.K.rotation_euler = (-.14,0,.5)
        k(mix((-3.9,-8.4,1.25),(-3.5,-7.9,1.45),e(t,0,D)), mix((X,7,2.3),(-.95,1.0,1.45),e(t,ti,ti+.5)), 30, .02, .004+stoss(t,ti,.20), t)
    return u
def reisebuero():
    """Ladenfront in der Innenstadt: Schaufenster mit Plakat, Tür mit Schild GESCHLOSSEN."""
    strasse(46,-60); N = Netze(); N.q((0,8.9,2.6),(8.6,1.2,5.2),'putz1'); N.q((0,8.15,3.62),(8.7,.5,.14),'weiss'); N.fertig(None,.02); [quader((0,8.26,4.42),(7.4,.08,1.25),farbe('tuerkis'),None,.05), schrift('REISEBÜRO',(0,8.20,4.42),1.15,farbe('weiss'),None,(pi/2,0,0),.03)]; gl = mat('sch_glas',(.05,.08,.10),.08); quader((-1.75,8.27,1.75),(4.2,.06,2.7),gl,None,.02); [quader((-1.75+a*2.15,8.23,1.75),(.12,.14,2.9),farbe('weiss'),None,.01) for a in (-1,1)]; [quader((-1.75,8.23,z),(4.4,.14,.12),farbe('weiss'),None,.01) for z in (.36,3.14)]; quader((2.3,8.25,1.35),(1.5,.10,2.7),farbe('tuerkis'),None,.03); quader((2.3,8.19,1.65),(1.1,.03,1.6),gl,None,.02); kugel((1.72,8.13,1.1),.06,farbe('orange'))
    P = gelenk('Plakat',None,(-1.75,8.20,1.78)); s = lambda n,f,k_=1.0: leucht('pl_'+n,f,k_); quader((0,0,0),(3.5,.02,2.2),s('blau',(.03,.34,.72)),P,0); quader((0,-.015,-.72),(3.5,.01,.76),s('sand',(.95,.66,.26)),P,0); schrift('VOR ORT',(0,-.03,.62),.62,s('weiss',(1,1,1),1.6),P); schrift('HEISST: AUF',(0,-.03,.10),.36,s('weiss',(1,1,1),1.6),P); schrift('MALLORCA',(0,-.03,-.52),.66,s('rot',(.80,.03,.02),1.0),P); G = gelenk('Zu',None,(2.3,8.13,1.78)); quader((0,0,0),(1.0,.03,.42),farbe('weiss'),G,.02); schrift('GESCHLOSSEN',(0,-.019,0),.155,mat('rotschrift',(.62,.02,.015),.6),G); schlauch([(-.35,0,.2),(0,0,.5),(.35,0,.2)],.01,farbe('metall'),G); flaeche((-1.0,4.5,4.6),(0,8.2,2.0),260,2.0,(1,.88,.74)); return G
def buero():
    """Beide bremsen gleichzeitig vor dem Reisebüro. Es hat zu."""
    G = reisebuero(); D = DA['buero']; z1 = satz('buero',1)-.06; z2 = satz('buero',2)-.06; c = Corsa(); b = Bmw(); AU = auspuff(b); dachturbine(c)[2](0,0); motor(c.A); k = Kam(26); tb = satz('buero')+.35; sp = [(kugel((0,0,0),1,dunst('schwaden.7',(.70,.66,.64),.17)),random.Random(i).uniform(-1,1),random.Random(i+9).random(),i%2) for i in range(30)]; ts = z1+.40
    def u(t):
        n = schnitt_(t,z1,z2); q = raus(t,-.1,tb); w = math.exp(-max(0,t-tb)*6)*sin(max(0,t-tb)*18)*(t > tb); c(-2.4,.8-26*(1-q) if n < 2 else 300,t,20*(1-q),pi-.62*e(t,tb-.5,tb-.05),0,.05*w); b(2.3,.6-26*(1-q) if n < 2 else 300,t,20*(1-q),pi+.62*e(t,tb-.5,tb-.05),0,.05*w); AU(t,.3*(1-q),1.0); c.F.K.rotation_euler = (-.1,0,.0); b.F.K.rotation_euler = (-.14,0,.0)
        for o,a,p,s_ in sp: r = (t-tb+.55-p*.5)/1.0; x = (-3.5 if s_ else 3.5); o.location = (x+a*.8+(-.8 if s_ else .8)*r,-1.0+a*.5,.2+.9*max(0,r)); o.scale = (max(.001,(.25+.8*r)*(1-r)**.7) if 0 < r < 1 else .001,)*3
        G.rotation_euler = (0,.28*math.exp(-max(0,t-.0)*.4)*sin(t*7),0)
        if n == 0: k(mix((0,-9.0,2.7),(0,-7.6,2.5),e(t,0,z1)), (0,7,2.45), 25, 0, .004+stoss(t,tb,.05), t)
        elif n == 1: k(mix((2.0,4.9,1.72),(2.15,5.7,1.76),e(t,z1,z2)), (2.3,8.2,1.78), 32, 0, .003, t)
        else: k(mix((-1.3,1.2,1.9),(-1.7,3.0,1.8),e(t,z2,D)), (-1.75,8.2,1.80), 30, 0, .003, t)
    return u
def autob(y0, y1, text=None, km=None, y=0):
    autobahn(y0,y1); text and autobahnschild(y,text,km,pi)
def los():
    """Autobahn Richtung Süden, beide Seite an Seite, unter dem Schild durch."""
    autob(40,-260,'MALLORCA','NUR NOCH 1.846 km',-52); A = autos(); D = DA['los']; c = Corsa(); tg,TF,fl = dachturbine(c); motor(c.A); b = Bmw(); AU = auspuff(b); s1_,s2_ = Spur(),Spur((.66,.62,.70),(.45,.10,1.0)); k = Kam(24); v = 34; VK = [(kopie(A[i%6])[0],-4.15 if i%2 else 4.15,-20-14*i) for i in range(12)]; weg(A); F = flaeche((0,0,0),(0,1,0),150,1.8,(1,.9,.8)); Yt = lambda t: 24-v*t
    def u(t):
        Y = Yt(t); c(1.35,Y-1.2*sin(t*1.2),t,v,.012*sin(t*5)); b(-1.35,Y+1.2*sin(t*1.2),t,v,.012*sin(t*6+1)); TF.rotation_euler = (0,t*60,0); fl(t,.8,2.6); AU(t,.6,1.3); s1_(t,Yt,1.35,v,1); s2_(t,Yt,-1.35,v,1); [setattr(o,'location',(x,y-9*t,0)) for o,x,y in VK]; c.F.strähne.rotation_euler = (.5+.2*sin(t*47),0,0); licht_an(F,(0,Y-6,4),(0,Y,.9),170); q = e(t,0,D); k(mix((.5,Y+9.5,3.2),(-.3,Y+7.6,2.3),q), (0,Y-9,2.2+1.2*(1-q)), 23, .03*sin(t*2), .02, t)
    return u
def stau():
    """Stau. Rüdiger fährt vorbildlich zur Seite, alle anderen auch. Sultan nimmt die Gasse."""
    autobahn(70,-60); autobahnschild(17,'MALLORCA','NUR NOCH 1.400 km'); A = autos(); Q = []
    for i in range(18):
        s = -1 if i%2 else 1; y = -6.4+5.3*(i//2)+(.8 if s < 0 else 0)
        if s > 0 and i//2 == 1: continue
        Q.append((kopie(A[i%6])[0],s,y,.05*(i%3)))
    weg(A); c = Corsa(); dachturbine(c)[2](0,0); motor(c.A); b = Bmw(); AU = auspuff(b); D = DA['stau']; s1,s2 = satz('stau',1),satz('stau',2); tb = s2+.05; yC = -.9; k = Kam(27); yb = lambda t: yC+46*(tb-t)
    def u(t):
        for o,s,y,d in Q: a = s1+.25+d+.02*abs(y); q = e(t,a,a+.6); w = .10*math.exp(-abs(t-(tb+(yC-y)/46))*5)*sin(t*40); o.location = (s*(1.75+2.15*q),y,0); o.rotation_euler = (0,w,s*.14*sin(pi*q))
        q = e(t,s1+.1,s1+.8); ws = math.exp(-max(0,t-tb)*3.5)*(t > tb-.05); c(1.75+2.15*q,yC,t,2*sin(pi*q),.14*sin(pi*q),0,.06*ws*sin(t*30)); c.haltung(0); c.F.K.rotation_euler = (.04,0,-.2-.25*e(t,s1,s1+.3)+.9*e(t,tb+.05,tb+.3)); c.F.strähne.rotation_euler = (0,1.0*ws,0); y = yb(t); b(0,y if y < 66 else 300,t,46); AU(t,.9,1.6); b.F.K.rotation_euler = (-.12,0,0); z = e(t,s1-.1,s1+.6)
        v = e(t,s2-.45,s2-.15); n = schnitt_(t,tb+.42); c.innen(n == 1)   # Kamera neben der Gasse, danach zu Rüdiger ins Auto
        if n == 0: k(mix(mix((-.5,-13.5,3.6),(-1.2,-10.6,3.0),z),(1.62,-9.0,1.15),v), mix(mix((.4,2,2.6),(.9,1.5,1.8),z),(.9,yC,1.25),v), 26, 0, .003+.10*math.exp(-abs(t-tb-.12)*7), t)
        else: c.F.K.rotation_euler = (.04,0,-.75+.75*e(t,tb+1.1,tb+1.5)); p_,z_ = c.innen(True,(-.50,-.96,-.35),(-.02,0,-.50)); k(mix(p_,z_,.12*e(t,tb+.42,D)),z_,20,.02,.004+.03*math.exp(-(t-tb-.42)*4),t)
    return u
def felsen(ort, gr, m, e=None, rn=random):
    """Kantiger Felsbrocken: konvexe Hülle aus Zufallspunkten."""
    import bmesh; b = bmesh.new()
    for _ in range(16): d = Vector((rn.gauss(0,1),rn.gauss(0,1),rn.gauss(0,1))).normalized(); b.verts.new((d.x*gr[0]/2,d.y*gr[1]/2,d.z*gr[2]/2))
    h = bmesh.ops.convex_hull(b,input=b.verts); bmesh.ops.delete(b,geom=[q for q in h['geom_interior'] if isinstance(q,bmesh.types.BMVert)],context='VERTS'); b.verts.ensure_lookup_table(); b.verts.index_update(); o = netz([tuple(v.co) for v in b.verts],[tuple(v.index for v in f.verts) for f in b.faces],m,e); b.free(); o.location = ort; return o
def container():
    """Land hinter dem Hafen: Containerstapel, Lagerhallen und Bäume, damit nie der Rand zu sehen ist."""
    rn = random.Random(5); N = Netze(); F_ = ('rot','blau','tuerkis','orange','gelb','grau')
    for i in range(-9,10):
        for j in range(rn.randint(1,4)): N.q((i*6.9+rn.uniform(-.3,.3),-38,1.3+2.6*j),(6.1,2.5,2.5),rn.choice(F_))
        for j in range(rn.randint(2,5)): N.q((i*6.9+2,-47,1.3+2.6*j),(6.1,2.5,2.5),rn.choice(F_))
    for i in range(-5,6): N.q((i*24,-78,5),(21,16,10),rn.choice(('creme','putz1','putz5'))); N.q((i*24,-78,10.4),(22,17,.8),'ziegel')
    N.fertig(None,0); BA = [baum(41),baum(44)]; [(setattr(q,'location',(x*5.5+rn.uniform(-2,2),-62+rn.uniform(-3,3),0)),setattr(q,'scale',(rn.uniform(1.6,2.4),)*3)) for x in range(-22,23) for q,_ in (kopie(BA[x%2]),)]; [setattr(b,'location',(0,0,-90)) for b in BA]
def bergland(seed=3):
    stadt.licht(); wi = foto('m_wiese','leafy_grass',5.0,(.75,1.15,.40),.8,1.1,.4); quader((0,-30,-.15),(700,260,.2),wi,None,0); luftdunst(700,(.56,.70,.92),.9,60); rn = random.Random(seed); return rn
def alpen():
    """Die Berge. Der Corsa steht klein davor. Dann läuft der Rasenmäher, und er fährt einfach hinein."""
    rn = bergland(); [gipfel(x,y,r,h,i) for i,(x,y,r,h) in enumerate(((0,78,46,64),(-62,90,44,52),(60,92,46,58),(-120,120,60,66),(122,128,60,62)))]; quader((0,-32,-.03),(7.0,96,.06),foto('m_asphalt','asphalt_02',4.0),None,0); [quader((0,8-6*i,.006),(.16,3,.01),farbe('strich'),None,0) for i in range(14)]; fe = foto('fels2','white_rough_plaster',4.0,(.46,.47,.52),1.4,1.2,.5)
    BW = gelenk('Wand',None,(0,16.6,0)); [felsen((rn.uniform(-15,15),rn.uniform(-.2,3.2)+abs(x_)*0,rn.uniform(.2,9.5)),(rn.uniform(3,6.5),rn.uniform(3,5),rn.uniform(2.6,5.5)),fe,BW,rn) for x_ in range(95)]; BA = [baum(41),baum(44)]; [(setattr(q,'location',(s*rn.uniform(6.5,22),12-5*i-rn.uniform(0,3),-.1)),setattr(q,'scale',(rn.uniform(.9,1.4),)*3)) for i in range(12) for s in (-1,1) for q,_ in (kopie(BA[i%2]),)]; [setattr(b_,'location',(0,0,-90)) for b_ in BA]
    c = Corsa(); dachturbine(c)[2](0,0); g,M,ZU = motor(c.A); D = DA['alpen']; z1 = satz('alpen',1)-.08; z2 = satz('alpen',2)-.08; k = Kam(26); ta = satz('alpen',2)+1.10; yc = lambda t: -6.5+18*raus(t,-.6,1.0)-8.3+(0 if t < ta else 15.5*min(1.05,(t-ta)/1.35)); SB = [(felsen((0,0,0),(rn.uniform(.16,.55),)*3,fe,None,rn),rn.uniform(-1,1),rn.uniform(.4,1.2),rn.random()) for _ in range(70)]; ST = [(kugel((0,0,0),1,dunst('staub_fe',(.60,.60,.64),.18)),rn.uniform(-1,1),rn.random(),rn.random()) for _ in range(34)]; L = flaeche((-4,2,4),(0,9,1),240,2,(1,.94,.86)); ti = ta+.60
    def u(t):
        n = schnitt_(t,z1,z2); Y = yc(t); an = e(t,z2-.1,z2+.25); c(0,Y,t,6*(t > ta)+8*(t < .8),pi); c.A.location.z += .014*an*sin(t*75); c.A.rotation_euler = (.012*an*sin(t*61)-.02*(t > ti)*abs(sin(t*31)),.012*an*sin(t*83),0); M.rotation_euler = (0,0,t*47*an); c.F.K.rotation_euler = (-.30*e(t,z1-.5,z1)*(1-e(t,z2,z2+.3)),0,0)
        for o,a,h,p in SB: q = ((t-ti)/.95-p); q = q%1 if q > 0 else 0; o.location = (a*(1.3+3.4*q),12.2-7.5*q*h,1.0+4.6*h*q-5.2*q*q); o.rotation_euler = (8*q+p*6,7*q*a,p*9); o.scale = (1 if q > 0 and o.location.z > .1 else .001,)*3
        for o,a,h,p in ST: q = ((t-ti)/1.1-p); q = q%1 if q > 0 else 0; o.location = (a*(1.2+1.8*q),12.4-3.6*q,.5+2.6*h+1.2*q); o.scale = (max(.001,(.35+1.2*q)*(1-q)**.6) if q > 0 else .001,)*3
        if n == 0: k(mix((3.4,-20,1.6),(2.6,-17,1.5),e(t,0,z1)), (0,20,9.5), 22, 0, .003, t)
        elif n == 1: k(mix((1.9,Y+5.2,.95),(1.7,Y+4.9,1.0),e(t,z1,z2)), (.1,Y,1.35), 30, 0, .003, t)
        else: k(mix((5.0,1.2,1.3),(4.4,1.6,1.9),e(t,z2,D)), (0,min(Y+2.5,11.5),1.7), 24, .02*sin(t*9), .004+.012*an+.02*(t > ti), t)
    return u
def schneehang():
    """Tunnelausgang am Fuß eines verschneiten Hangs, darüber die Passstraße."""
    rn = bergland(); sn = mat('schneefeld',(.44,.52,.66),.7); fe = foto('fels2','white_rough_plaster',4.0,(.46,.47,.52),1.4,1.2,.5); [gipfel(x,y,r,h,i) for i,(x,y,r,h) in enumerate(((0,116,64,78),(-82,118,50,64),(84,122,52,68)))]; quader((0,-60,-.06),(400,150,.1),sn,None,0)
    n,m = 120,26; v = [(-120+240*i/n,12+1.5*j,min(7.6 if j < 12 else 99,-.1+1.02*j+.5*sin(i*.9+j*.5)*(j > 1)+.35*sin(i*2.1)*(j > 1))) for j in range(m) for i in range(n+1)]; H = netz(v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m-1) for i in range(n)],sn); [setattr(p,'use_smooth',True) for p in H.data.polygons]; quader((0,25.9,7.7),(240,6.6,.5),sn,None,.1); quader((0,25.7,7.955),(240,4.4,.012),foto('m_asphalt','asphalt_02',4.0),None,0); [(quader((-100+4*i,22.95,8.25),(.12,.12,.7),farbe('weiss'),None,.02),quader((-100+4*i,22.95,8.42),(.13,.13,.18),farbe('rot'),None,.02)) for i in range(51)]; quader((0,-32,.01),(6.0,88,.06),foto('m_asphalt','asphalt_02',4.0),None,0)
    [felsen(((2.55+rn.uniform(0,.5))*cos(a),10.9+rn.uniform(-.3,.3),.2+(2.9+rn.uniform(0,.4))*sin(a)),(rn.uniform(1.4,2.1),1.8,rn.uniform(1.3,1.9)),fe,None,rn) for a in [pi*i/12 for i in range(13)]]; [felsen((rn.choice((-1,1))*rn.uniform(3.6,8.5),12.0+rn.uniform(-.4,.8),rn.uniform(0,2.2)),(rn.uniform(2,3.6),2.6,rn.uniform(1.8,3.2)),fe,None,rn) for _ in range(20)]; [felsen((rn.uniform(-3.5,3.5),12.6,rn.uniform(3.2,4.4)),(2.8,2.4,2.0),fe,None,rn) for _ in range(8)]; netz([(1.75*cos(a),11.25,max(.0,2.35*sin(a))) for a in [pi*i/16 for i in range(17)]],[tuple(range(17))],mat('lochdunkel',(.012,.010,.010),1)); TA = tanne_(); [(setattr(q,'location',(x,y,z)),setattr(q,'scale',(s_,)*3)) for x,y,z,s_ in [(rn.choice((-1,1))*rn.uniform(5,40),yy,max(0,(yy-12)*.68),rn.uniform(.8,1.5)) for yy in [rn.uniform(3,11) for _ in range(14)]+[rn.uniform(32,46) for _ in range(44)]] for q,_ in (kopie(TA),)]; TA.location = (0,0,-90); return rn,sn
def tanne_():
    g = gelenk('Tanne'); zylinder((0,0,.5),.16,1.0,farbe('holz'),g); gr = mat('tanne',(.02,.13,.06),.8); sn = mat('schneefeld',(.44,.52,.66),.7)
    for i,(z,r,h) in enumerate(((.7,1.25,1.7),(1.7,1.0,1.5),(2.6,.72,1.4))): w = [2*pi*q/14 for q in range(14)]; netz([(r*(1+.10*(q%2))*cos(a),r*(1+.10*(q%2))*sin(a),z) for q,a in enumerate(w)]+[(0,0,z+h)],[(q,(q+1)%14,14) for q in range(14)],gr,g); netz([(r*.62*cos(a),r*.62*sin(a),z+h*.42) for a in w]+[(0,0,z+h+.05)],[(q,(q+1)%14,14) for q in range(14)],sn,g)
    return g
def wagenlicht(c, x=0): return flaeche((0,0,-50),(0,1,-50),0,1.8,(1,.95,.9))
def tunnel():
    """Der Corsa kommt staubig aus dem Berg. Oben driftet Sultan quer über den Pass."""
    rn,sn = schneehang(); D = DA['tunnel']; z1 = satz('tunnel',1)-.06; s2 = satz('tunnel',2); c = Corsa(); dachturbine(c)[2](0,0); g,M,ZU = motor(c.A); b = Bmw(); AU = auspuff(b); k = Kam(26); L = flaeche((3,-1,4),(0,8,1),260,2,(1,.94,.86)); ST = [(kugel((0,0,0),1,dunst('staub_fe',(.60,.60,.64),.18)),rn.uniform(-1,1),rn.random(),rn.random()) for _ in range(30)]; SN = [(kugel((0,0,0),1,mat('schneestaub',(.80,.87,.97),.9)),rn.uniform(-1,1),rn.uniform(.3,1.2),rn.random()) for _ in range(120)]; ZB = 7.95; xb = lambda t: -20+17*(t-z1); F = flaeche((0,0,0),(0,1,0),0,2.4,(1,.95,.9))
    def u(t):
        n = schnitt_(t,z1); q = raus(t,.15,1.2); c(0,15.5-5.2*q,t,4*(1-q),0); M.rotation_euler = (0,0,20*t*(1-.5*q)); c.A.rotation_euler = (.01*sin(t*61),.01*sin(t*71),0); x = xb(t); dr = .95+.15*sin(t*4); b(x,25.6,t,18,pi/2+dr,0,-.05,ZB); AU(t,.6,1.3); b.haltung(0); b.F.K.rotation_euler = (-.16,0,-.6)
        for o,a,h,p in ST: r = ((t-.1)/1.5-p*.4); o.location = (a*(1.6+1.4*max(0,r)),10.6-3*max(0,r),.4+2.2*h+.8*max(0,r)); o.scale = (max(.001,(.3+1.1*r)*(1-r)**.6) if 0 < r < 1 else .001,)*3
        for o,a,h,p in SN: r = (t/.7+p)%1; xa = xb(t-.7*r)-1.2; o.location = (xa+.4*a-1.0*r,24.6-3.4*r*h+a*.4,ZB+.25+3.4*h*r-3.4*r*r); o.scale = (.13*(1-r)*(.6+h),)*3 if n == 1 else (.001,)*3
        licht_an(F,(x+3,18.5,ZB+3),(x,25,ZB+.8),0 if n == 0 else 260)
        if n == 0: k(mix((-3.6,-2.6,1.1),(-3.0,-1.2,1.25),e(t,0,z1)), (.2,10.6,1.7), 25, 0, .004, t)
        else: z = e(t,s2-.15,s2+.1); k(mix((x+5.0,13.6,10.6),(x+2.6,18.0,ZB+1.25),z), (x+.1,25.4,ZB+.9), 24+4*z, .04, .010, t)
    return u
def lawine():
    """Der Schnee rutscht vor den Tunnel. Nur Rüdigers Kopf schaut heraus. Oben fährt Sultan unbeeindruckt weiter."""
    rn,sn = schneehang(); D = DA['lawine']; s0 = satz('lawine'); z1 = s0-.10; z2 = PLAN and satz_ende('lawine')+.12; c = Corsa(); dachturbine(c)[2](0,0); motor(c.A); b = Bmw(); auspuff(b); R = ruediger(1,.25); k = Kam(25); m = mat('schneestaub',(.80,.87,.97),.9); BL = [(kugel((0,0,0),rn.uniform(.35,1.15),m),rn.uniform(-1,1),rn.uniform(-1,1),rn.random()) for _ in range(150)]; WO = [(kugel((0,0,0),1,dunst('schneewolke',(.70,.77,.88),.13)),rn.uniform(-1,1),rn.random(),rn.random()) for _ in range(34)]; HA = gelenk('Haufen'); [kugel((rn.uniform(-3.6,3.6),8.6+rn.uniform(-2.4,2.6),rn.uniform(-.2,1.3)),rn.uniform(1.1,1.8),sn,HA) for _ in range(44)]; di = Ding(); tl = .85; KT = mat('schneekappe',(.93,.96,1.0),.7); [kugel((x_,-.02+y_,.46+z_),r_,KT,R.K) for x_,y_,z_,r_ in ((0,0,.02,.24),(.14,.05,-.04,.17),(-.15,.06,-.03,.16))]; F = flaeche((-2.4,2.6,4.2),(0,6,2),200,1.6,(1,.95,.9))
    def u(t):
        n = schnitt_(t,z1,z2); c(0,9.4,t,0,0); HA.scale = (1,1,max(.001,rein(t,tl-.15,tl+.05))) if n == 0 else (1,1,1); R.ort(0,6.2 if n == 1 else 60,.62,0); R.K.rotation_euler = (.05,0,.55*sin(t*2.2)); R.strähne.rotation_euler = (.1*sin(t*9),0,0)
        for o,a,b_,p in BL: q = min(1.0,max(0,(t-.02-.35*p)/(tl-.1))); y = 27-(18.6+b_*2.2)*q; z = max(.3+.9*abs(a),(y-12)*.68+.9)+1.2*sin(pi*q*3+p*6)**2*(1-q); o.location = (a*(2.6+2.0*q)+b_*.6,y,z); o.rotation_euler = (9*q,a*5*q,0); o.scale = (1 if n == 0 else .001,)*3
        for o,a,h,p in WO: q = (t-.15-.5*p)/1.7; o.location = (a*(2.2+3.2*max(0,q)),max(6.5,24-19*min(1,max(0,q)*1.9))+h,1.0+2.5*h+2*max(0,q)); o.scale = (max(.001,(.6+1.9*q)*(1-q)**.5) if 0 < q < 1 and n < 1 else .001,)*3
        b(-14+8*t,25.6,t,14,pi/2,0,0,7.95 if n < 2 else 13.5); b.innen(n == 2); b.haltung(0); b.F.mund(0,0,1); b.F.K.rotation_euler = (-.16,0,-.55*e(t,z2+.1,z2+.35)*(1-e(t,z2+.75,z2+1.0))); di(b.F,t,z2+.80,0,.45)
        if n == 0: k(mix((-4.6,-4.2,1.4),(-4.4,-5.4,1.7),e(t,0,z1)), (.2,11.5,3.4), 23, 0, .008+.05*e(t,.3,tl), t)
        elif n == 1: k(mix((-.5,2.2,2.75),(-.35,2.9,2.70),e(t,z1,z2)), (0,6.2,2.46), 33, 0, .003, t)
        else: p_,z_ = b.innen(True,(-.50,-.96,-.36),(-.03,0,-.48)); k(mix(p_,z_,.14*e(t,z2,D)),z_,20,.02,.005,t)
    return u
def hafen():
    """Die Fähre ist gerade weg. Beide stehen an der Kante."""
    hafenkulisse(); container(); FA = faehre(); FA.rotation_euler[2] = pi; c = Corsa(); dachturbine(c)[2](0,0); motor(c.A); b = Bmw(); auspuff(b)(0,0); D = DA['hafen']; z1 = satz('hafen',1)-.06; k = Kam(27); tb = .55; F = flaeche((-1,-9,4),(0,-3,1),280,2,(1,.94,.86)); F.visible_glossy = False
    def u(t):
        q = raus(t,-.5,tb); w = math.exp(-max(0,t-tb)*5)*cos(max(0,t-tb)*12)*(t > tb-.25); c(2.0,-2.2-11*(1-q),t,12*(1-q),pi,.10*w); b(-2.0,-2.4-13*(1-q),t,12*(1-q),pi,.08*w); FA.location = (1.0,38+4.2*t,-.6+.05*sin(t*1.5)); c.F.K.rotation_euler = (-.05,0,.9*e(t,z1+.5,z1+.8)); b.F.K.rotation_euler = (-.14,0,-.9*e(t,z1+.9,z1+1.2)); b.haltung(1)
        if schnitt_(t,z1) == 0: k(mix((.3,-15.5,3.4),(.0,-12.6,3.9),e(t,0,z1)), (.3,10,1.9), 25, 0, .003+stoss(t,tb,.03), t)
        else: k(mix((.4,6.6,2.0),(.2,7.3,2.2),e(t,z1,D)), (-.05,-3.0,1.55), 23, 0, .003, t)
    return u
def hafen_innen():
    W = hafenkulisse(); container(); FA = faehre(); FA.rotation_euler[2] = pi; c = Corsa(); dachturbine(c)[2](0,0); [setattr(o,'hide_render',True) for o in c.BS]; return c,lambda t: (setattr(FA,'location',(6.5,46+3*t,-.6)),c(-1.0,-3.6,t,0,.10))
def see():
    stadt.licht(); W = flaeche_(-220,1600,1500,-.10,wasser('meer',(.012,.20,.26),.75,.7),.05); [ballen((x,y,z),s_,i) for i,(x,y,z,s_) in enumerate(((-90,420,60,16),(70,380,75,14),(10,600,90,22)))]; luftdunst(1100,(.62,.76,.90),.9,80); return W
class Gischt:
    def __init__(s, n=190, x=1.1): rn = random.Random(4); s.x = x; s.G = [(kugel((0,0,0),1,mat('gischt',(.86,.93,.97),.55)),rn.random(),rn.uniform(-1,1),rn.uniform(.04,.15),i%4) for i in range(n)]
    def __call__(s, t, an=1, y=0):
        for o,p,b,r,i in s.G: q = (t/.55+p)%1; X = s.x+(-.85,.85,-.85,.85)[i]; o.location = (X+(1 if i%2 else -1)*(.1+2.1*q*abs(b))+.2*b,y+(-1.3 if i < 2 else 1.4)+13*q,.02+4.4*q*(1-q)*(.35+abs(b))); o.scale = (max(.001,r*(1-q*.5)*an),)*3
def meer():
    """Rüdiger im Wagen, die Rückblende (Bilder aus Duell 1), dann: Turbine an, der Corsa läuft übers Wasser."""
    W = see(); c = Corsa(); tg,TF,fl = dachturbine(c); GI = Gischt(); D = DA['meer']; FA = faehre(); P_ = [statist(f,h,dick=1.0) for f,h in (((.75,.10,.05),(.25,.12,.05)),((.10,.30,.50),(.35,.22,.10)))]; k = Kam(26); z1 = satz_ende('meer')+1.10
    def u(t):
        n = schnitt_(t,z1); W.location = (0,(-32*t)%4.0 if n else 0,0); h = (.07*sin(t*7)+.05*sin(t*11.3))*n; c(1.1,0,t,32*n,.03*sin(t*2)*n,(.05*sin(t*7+1)-.07)*n,.04*sin(t*5)*n,.10+h); TF.rotation_euler = (0,t*60*n,0); fl(t,n,3.8); GI(t,n); c.innen(n == 0); c.haltung(0); c.F.K.rotation_euler = (.04,0,-.8*e(t,z1+.5,z1+.8)); c.F.strähne.rotation_euler = ((.8+.2*sin(t*47))*n,0,0); FA.location = (-13.5,-20+15*max(0,t-z1),-.6+.15*sin(t*1.4))
        for i,S in enumerate(P_): S.w.parent = FA; S.w.location = (5.2,6+1.4*i,3.65); S.w.rotation_euler = (0,0,1.2); S.K.rotation_euler = (0,0,.4*sin(t*2+i)); [a.setze(((a.s*.36,0,1.16),(a.s*.62,-.1,1.45),(a.s*.55,-.2,1.95+.1*sin(t*12+i)))) for a in S.arme]
        q = e(t,z1,D)
        if n == 0: p_,z_ = c.innen(True,(-.50,-.96,-.35),(-.02,0,-.50)); k(mix(p_,z_,.16*e(t,0,z1)),z_,20,0,.003,t)
        else: k(mix((-2.9,-9.4,1.7),(-2.2,-8.2,1.3),q), mix((-.3,2,2.0),(.3,0,1.6),q), 24, .04*sin(t*2), .012, t)
    return u
def flug():
    """Rüdiger fährt übers Wasser. Dann hebt am Kai der BMW ab und fliegt über ihn weg."""
    W = see(); c = Corsa(); tg,TF,fl = dachturbine(c); GI = Gischt(150,0); D = DA['flug']; s1 = satz('flug',1); z1 = satz('flug',1)-.06; z2 = satz('flug',2)-.10; b = Bmw(); AU = auspuff(b); k = Kam(25); di = Ding(); F = flaeche((0,0,0),(0,1,0),0,2,(1,.95,.9))
    dz = rbdose()
    def u(t):
        n = schnitt_(t,z1,z2); W.location = (0,(-32*t)%4.0,0); h = .07*sin(t*7)+.05*sin(t*11.3); c(0,0,t,32,.03*sin(t*2),.05*sin(t*7+1)-.05,.04*sin(t*5),.10+h); TF.rotation_euler = (0,t*60,0); fl(t,1,3.4); GI(t); c.F.K.rotation_euler = (-.55*e(t,z2+.35,z2+.6),0,-.3*e(t,z2+.35,z2+.6)); c.F.strähne.rotation_euler = (.8+.2*sin(t*47),0,0); q = t-z2; yb = 20-31*max(0,q)/(D-z2); b(-1.5+.4*sin(t*2),yb if n == 2 else 0,t,0,.05*sin(t*2),-.10+.05*sin(t*3),.10*sin(t*2.4),(4.2+.35*sin(t*2.6)) if n == 2 else 30); AU(t,1,2.4); b.F.K.rotation_euler = (.10,0,.2); b.haltung(1); dz.location = (0,0,-9)
        if n == 1: b(0,0,t,0,0,-.06,0,30); b.haltung(1); b.innen(True); dz.scale = (.62,)*3; bpy.context.view_layer.update(); b.F.arme[1].setze(((.36,0,1.46),(.62,-.30,1.24),(.30,-.60,1.60))); bpy.context.view_layer.update(); dz.location = b.F.w.matrix_world@(b.F.arme[1].ende+Vector((0,-.10,.06))); dz.rotation_euler = (0,0,.4)
        else: b.innen(False)
        di(b.F,t,z1+.75,0,.45); licht_an(F,(1.5,yb-5,7.5),(-1.3,yb,4.9),0 if n < 2 else 420)
        if n == 0: k(mix((3.9,-5.4,.75),(3.2,-6.2,.95),e(t,0,z1)), (.0,.2,1.45), 24, .05*sin(t*2), .012, t)
        elif n == 1: p_,z_ = b.innen(True,(-.50,-.96,-.36),(-.03,0,-.48)); k(mix(p_,z_,.12*e(t,z1,z2)),z_,20,.02,.004,t)
        else: k(mix((1.5,-9.5,1.1),(1.9,-11.5,1.6),e(t,z2,D)), (-.6,mix((4,0,0),(-1.0,0,0),e(t,z2+.3,D))[0],3.1), 21, .04*sin(t*2), .012, t)
    return u
def strandbude():
    """Mallorca: Strand, Palmen, Bude mit Tresen. Kundschaft kommt von -y."""
    stadt.licht(); sa = foto('p_sand','white_stucco',3.0,(1.15,.88,.58),.5,1.1,.05); quader((0,30,-.1),(700,100,.2),sa,None,0); flaeche_(-22,-900,900,-.06,wasser('meer',(.02,.42,.50),.9,.5),.03); wi = foto('p_berg','leafy_grass',9.0,(.9,1.0,.5),.8,1.0,.4); N = Netze(); rn = random.Random(4)
    for hx,hb,et,f in ((-30,20,5,'creme'),(16,24,7,'putz1'),(46,20,5,'weiss'),(-56,22,6,'putz5')):
        N.q((hx,50,et*1.5),(hb,9,et*3.0),f); [(N.q((hx-hb/2+1.7+3.4*i,45.3,1.6+3*j),(2.0,.12,2.1),'zimmer'),N.q((hx-hb/2+1.7+3.4*i,44.6,.75+3*j),(2.9,1.5,.14),'weiss'),N.q((hx-hb/2+1.7+3.4*i,43.9,1.25+3*j),(2.9,.08,.9),rn.choice(('tuerkis','weiss','weiss','orange')))) for i in range(int(hb/3.4)) for j in range(et)]
    N.fertig(None,0); [netz([(x+r*cos(a)*(1+.2*sin(a*3+x)),190+r*.4*sin(a),-1) for a in [2*pi*i/24 for i in range(24)]]+[(x+r*.45*cos(a+.2)*(1+.25*sin(a*2+x)),190+r*.2*sin(a),h*.7) for a in [2*pi*i/24 for i in range(24)]]+[(x+4,190,h)],[(i,(i+1)%24,24+(i+1)%24,24+i) for i in range(24)]+[(24+i,24+(i+1)%24,48) for i in range(24)],wi) for x,r,h in ((-110,95,38),(20,120,52),(140,100,34))]
    P = [palme((0,0,-90),1,i) for i in range(3)]; [(setattr(q,'location',(x,y,0)),setattr(q,'scale',(s_,)*3),setattr(q,'rotation_euler',(0,0,x))) for i,(x,y,s_) in enumerate(((-7.5,11,1.3),(6.8,10,1.45),(11.5,13,1.3),(-13,15,1.5),(-20,18,1.4),(19,16,1.5),(-5.2,15,1.1),(4.5,16,1.2))) for q,_ in (kopie(P[i%3]),)]
    G = gelenk('Bude',None,(0,6.0,0)); hz = foto('f_brett','oak_wood_planks',1.2,(1,.80,.55),.6,1.0,.3); quader((0,0,.52),(3.6,.9,1.04),farbe('tuerkis'),G,.04); quader((0,-.06,1.08),(3.9,1.15,.09),hz,G,.02); [zylinder((s*1.75,y,1.6),.07,3.2,hz,G) for s in (-1,1) for y in (-.35,2.2)]; quader((0,2.3,1.6),(3.6,.1,3.2),hz,G,0); n = 9; [quader((-2.0+.5*i,.7,3.35),(.5,3.9,.10),farbe('orange' if i%2 else 'weiss'),G,.02,(.14,0,0)) for i in range(n)]; quader((0,-1.22,2.98),(3.7,.07,.62),farbe('weiss'),G,.03); schrift('LAST MINUTE',(0,-1.27,2.98),.50,mat('rotschrift',(.62,.02,.015),.6),G); zylinder((1.0,-.15,1.17),.11,.05,farbe('metall'),G); kugel((1.0,-.15,1.20),(.10,.10,.075),farbe('gold') if 'gold' in stadt.FARBEN else gold(),G); luftdunst(900,(.60,.74,.92),.9,70); return G
def karte_():
    """Flugticket, 0,9 breit, Vorderseite nach -y."""
    T = gelenk('Ticket'); dk = mat('dunkel',DUNKEL,.15); quader((0,0,0),(1.0,.012,.50),farbe('creme'),T,.01); quader((0,-.008,.185),(1.0,.006,.13),farbe('orange'),T,0); schrift('FLUGTICKET',(-.10,-.014,.185),.085,farbe('weiss'),T); schrift('NACH MALLORCA',(-.10,-.012,.065),.080,dk,T); schrift('ABFLUG: DEUTSCHLAND',(-.06,-.012,-.055),.070,mat('rotschrift',(.62,.02,.015),.6),T); schrift('IN 3 MINUTEN',(-.10,-.012,-.165),.085,dk,T); [quader((.36,-.010,-.20+.025*i),(.14,.004,.006+.010*(i%3)/2),dk,T,0) for i in range(13)]; return T
def strand():
    """Rüdiger rennt zur Bude und ist zuerst da. Sultan kommt hinterher, ganz ohne Eile."""
    G = strandbude(); D = DA['strand']; z1 = satz('strand',1)-.08; z2 = satz('strand',2)-.08; c = Corsa(fahrer=False); dachturbine(c)[2](0,0); motor(c.A); c(-5.6,-6.4,0,0,pi-.5,.04,.05); b = Bmw(fahrer=False); auspuff(b)(0,0); b(5.4,-7.4,0,0,pi+.4); R = ruediger(1,.35); R.knie_an(); S = sultan(1.04); V_K = statist((.95,.80,.20),(.12,.06,.03),dick=1.05); T = karte_(); k = Kam(26); th = z1+.30; SA = [(kugel((0,0,0),1,mat('sandkorn',(.92,.70,.42),.9)),random.Random(i).random(),random.Random(i+9).uniform(-1,1)) for i in range(60)]; F = flaeche((-2.5,1.0,3.6),(0,5.0,1.6),170,1.6,(1,.94,.86)); F2 = flaeche((.9,7.7,2.9),(-.6,4.8,1.5),60,.8,(1,.95,.88))
    def u(t):
        n = schnitt_(t,z1,z2); q = min(1,max(0,t/(th))); yR = -5.8+10.6*q; R.ort(-.55-1.9*(1-q),yR,0,pi+.18*(1-q))
        if t < th: R.renn(t,3.6,.22)
        else:
            knie_steh(R); R.ort(-.55,4.80,0,pi); w = e(t,th,th+.07); R.arme[0].setze(((-.40,0,1.24),(-.66,-.34,1.20),(-.42,-.70,1.28-.0*w))); ho = e(t,z2+.45,z2+.75); R.arme[1].setze(armmix(((.40,0,1.24),(.60,-.06,1.0),(.60,-.16,.74)),((.40,0,1.24),(.66,-.24,1.36),(.46,-.40,1.80)),ho)); R.K.rotation_euler = (0,0,-.5*e(t,z2+.9,z2+1.2))
        S.ort(1.0,-4.9+1.45*t,0,pi); geh(S,t,1.0) if n < 2 or S.w.location.y < 4.6 else None; S.arme[0].setze(((-.36,0,1.46),(-.62,.02,1.20),(-.44,-.06,.92))); S.arme[1].setze(((.36,0,1.46),(.62,.02,1.20),(.44,-.06,.92))); V_K.ort(-1.30,7.05,0,.35); gb = e(t,z2+.02,z2+.35)*(1-e(t,z2+.5,z2+.7)); V_K.arme[0].setze(armmix(((-.36,0,1.16),(-.58,-.12,1.12),(-.36,-.34,1.28)),((-.36,0,1.16),(-.54,-.30,1.30),(-.10,-.84,1.42)),gb)); V_K.K.rotation_euler = (.05+.10*gb,0,-.25); bpy.context.view_layer.update(); p1 = V_K.w.matrix_world@(V_K.arme[0].ende+Vector((0,-.05,.05))); p2 = R.w.matrix_world@(R.arme[1].ende+Vector((0,-.05,.22))); g_ = e(t,z2+.40,z2+.50); T.location = p1.lerp(p2,g_) if n == 2 else (0,0,-9); T.rotation_euler = (0,.05*sin(t*5),0); T.scale = (.62,)*3
        for o,p,a in SA: r = (t/.5+p)%1; o.location = (R.w.location.x+.5*a,yR-.2-1.6*r,.05+1.3*r*(1-r)*(1+a)); o.scale = (.035*(1-r) if t < th else .001,)*3
        if n == 0: k(mix((-4.7,2.6,1.25),(-4.2,3.4,1.35),e(t,0,z1)), mix((-1.9,-5,1.15),(-.9,1.5,1.2),e(t,0,z1)), 24, .02, .008, t)
        elif n == 1: k(mix((.75,7.5,1.62),(.60,7.25,1.60),e(t,z1,z2)), (-.50,4.9,1.38), 25, 0, .003+stoss(t,th,.06), t)
        else: k(mix((3.7,3.7,1.95),(3.3,3.9,1.90),e(t,z2,D)), (-.75,5.9,1.42), 25, 0, .003, t)
    return u
def ticket():
    """Das Ticket in Rüdigers Hand, dann der Haken daran."""
    strandbude(); D = DA['ticket']; s1,s2 = satz('ticket',1),satz('ticket',2); R = ruediger(1,.3); R.ort(0,2.0,0,0); T = karte_(); k = Kam(40); zR = s2+.75; F = flaeche((-1.5,-1.5,2.8),(0,1.5,1.6),90,1.2,(1,.96,.90))
    def u(t):
        n = schnitt_(t,zR); hz_ = 1.62-.30*n; [a.setze(((a.s*.40,0,1.24),(a.s*.70,-.32,1.22),(a.s*.44,-.76,hz_))) for a in R.arme]; R.K.rotation_euler = (.26,0,0) if n == 0 else (.26-.28*e(t,zR+.12,zR+.3),0,0); T.location = (0,1.16,1.44); T.rotation_euler = (-.10 if n == 0 else .0,0,0); T.scale = (.92,)*3; z = e(t,s1-.1,s1+.25); z_ = e(t,s2-.1,s2+.15)
        if n == 0: k(mix(mix((0,-.75,1.56),(0,-.22,1.46),z),(-.03,-.12,1.36),z_), mix(mix((0,1.16,1.50),(-.02,1.16,1.40),z),(-.03,1.16,1.33),z_), 40, 0, .002+stoss(t,s1,.01)+stoss(t,s2,.01), t)
        else: T.location.z -= .30; k((0,-1.3,1.95),(0,2,1.85),40,0,.002,t)
    return u
def pointe():
    """Der Corsa schießt zurück übers Meer. Sultan liegt schon, mit Dose und Erdnüssen."""
    strandbude(); D = DA['pointe']; z1 = satz('pointe',1)-.08; s2 = satz('pointe',2); c = Corsa(); tg,TF,fl = dachturbine(c); motor(c.A); GI = Gischt(110,-3.0); S = sultan(1.0); L0 = liege_(None,(1.2,.6,0),'lila'); sschirm((2.45,1.3,0),'orange'); dz = rbdose(); TI = gelenk('Tisch',None,(.18,.15,0)); zylinder((0,0,.45),.30,.05,farbe('weiss'),TI); zylinder((0,0,.22),.04,.45,farbe('weiss'),TI); go = gold(); zylinder((0,0,.52),.15,.08,go,TI,bevel=.02); nu = mat('nuss',(.62,.36,.13),.6); rn = random.Random(1); [kugel((.11*rn.uniform(-1,1),.11*rn.uniform(-1,1),.57+.03*rn.random()),(.03,.045,.028),nu,TI) for _ in range(26)]; NU = kugel((0,0,0),(.04,.055,.035),nu); k = Kam(27); di = Ding(); F = flaeche((-.8,-3.0,3.2),(1.2,.2,.9),130,1.5,(1,.95,.9)); SA = [(kugel((0,0,0),1,mat('sandkorn',(.92,.70,.42),.9)),random.Random(i).random(),random.Random(i+9).uniform(-1,1)) for i in range(70)]; yc = lambda t: 1-2*t-11*t*t
    S.w.location = (1.2,-.35,.50); S.w.rotation_euler = (-.95,0,0); [setattr(b_,'rotation_euler',(-.02,0,(i*2-1)*.05)) for i,b_ in enumerate(S.beine)]
    def u(t):
        n = schnitt_(t,z1); Y = yc(t); c(-3.0,max(-300,Y),t,30,0,-.04,0,.04 if Y < -14 else 0); TF.rotation_euler = (0,60*t,0); fl(t,1,3.8); GI(t,1 if Y < -18 and Y > -200 else 0,max(-300,Y))
        for o,p,a in SA: r = (t/.5+p)%1; o.location = (-3+a*1.1,Y+1.8+5*r,.05+2.6*r*(1-r)*(1+a)); o.scale = (.07*(1-r) if Y > -18 else .001,)*3
        S.arme[0].setze(((-.36,0,1.46),(-.74,-.10,1.24),(-.62,-.46,1.44))); ph = ((t-z1+.2)%1.25)/1.25; auf = e(ph,0,.22)*(1-e(ph,.22,.40)); S.arme[1].setze(((.36,0,1.46),(.74,-.10,1.22),(.52,-.50,1.30+.22*auf))); S.K.rotation_euler = (.88,0,-.15-.35*e(t,s2,s2+.3)); S.mund(.5*(e(ph,.40,.55)-e(ph,.74,.80)),.1,.8); bpy.context.view_layer.update(); M = S.w.matrix_world; dz.location = M@(S.arme[0].ende+Vector((0,-.08,.10))); dz.rotation_euler = (-.2,0,.3); dz.scale = (.95,)*3; h0 = M@(S.arme[1].ende+Vector((0,0,.10))); h1 = S.K.matrix_world@Vector((0,-.40,-.17)); f_ = min(1,max(0,(ph-.20)/.55)); NU.location = Vector(h0).lerp(h1,f_)+Vector((0,0,1.3*f_*(1-f_))); NU.scale = ((.04,.055,.035) if ph < .76 else (.001,)*3); di(S,t,s2+.55,0,1.1)
        if n == 0: k(mix((-.6,6.0,1.5),(-1.2,5.2,1.7),e(t,0,z1)), (-3.0,max(-60,Y),1.5), 24, .03, .010+stoss(t,.2,.05), t)
        else: q = e(t,z1,D); k(mix((-.6,-4.7,1.55),(-.15,-3.9,1.42),q), (1.02,.25,1.12), 30, 0, .003, t)
    return u
def parkplatz():
    """Vorschau: riesiger Parkplatz, alles voll, genau eine Lücke leuchtet. Die beiden kommen von links und rechts."""
    stadt.licht(); D = DA['ende']; quader((0,0,-.06),(700,700,.1),foto('m_vorfeld','asphalt_02',6.0,(.80,.80,.84),.3,1.0,.35),None,0); umland(190,False,8); luftdunst(); A = autos(); rn = random.Random(2); w = farbe('strich'); N = Netze()
    for r_ in range(-4,9):
        y = r_*8.6
        for i in range(-13,14):
            N.q((i*2.9-1.45,y,.0),(.10,5.2,.012),'strich')
            if r_ == 0 and i == 0: continue
            o,_ = kopie(A[rn.randrange(6)]); o.location = (i*2.9,y+rn.uniform(-.25,.25),0); o.rotation_euler = (0,0,rn.choice((0,pi))+rn.uniform(-.04,.04))
    N.fertig(None,0); weg(A); gl = quader((0,0,.012),(2.6,5.0,.012),leucht('luecke',(.10,1,.30),1.6),None,0); SP = flaeche((0,0,7),(0,0,0),500,1.6,(.6,1,.7)); c = Corsa(); dachturbine(c)[2](0,0); motor(c.A); b = Bmw(); AU = auspuff(b); k = Kam(26)
    def u(t):
        q = e(t,0,D); gl.scale = (1+.04*sin(t*9),)*3; x = 3.55+20*(1-raus(t,-.2,D-.35)); c(x+.25,-4.3,t,8,-pi/2); b(-x+.25,-4.35,t,8,pi/2); AU(t,.4,1.0); k(mix((0,-22,24),(0,-14.5,9.5),q), mix((0,6,0),(0,-.8,.3),q), 27, 0, .002, t)
    return u
def satz_ende(n): return max(b for m,a,b,_ in PLAN['saetze'] if m == n)-{m:a for m,a,b in PLAN['schnitt']}[n]
BAU = {'sofa':sofa,'sultan':auftritt,'ort':ort,'knopf':nahe('knopf',(-1.0,-1.6,0),.05,0,lambda: [setattr(o,'location',(0,0,-9)) for o in wohn_()[2]]),'haustuer':haustuer,'buero':buero,'los':los,'stau':stau,'alpen':alpen,'tunnel':tunnel,'lawine':lawine,'hafen':hafen,'ham2':ham_innen(lambda: satz('ham2'),hafen_innen),'meer':meer,'flug':flug,'strand':strand,'ticket':ticket,'pointe':pointe,'ende':parkplatz,'ham3':nahe('ham3',(0,-2.6,0),.0,4,lambda: (parkplatz()(0),None),True)}
SCHNITTE = [(n,a,b,BAU[n]) for n,a,b in PLAN['schnitt']]
def licht_fest(name, f):
    """Jede Szene bekommt ihr Licht passend zur eingeblendeten Uhrzeit, unabhängig davon, was vorher gebaut wurde."""
    def g(): stadt.licht = abend if name in ('buero','los','stau','alpen') else TAGLICHT; return f()
    return g
SCHNITTE = [(n,a,b,licht_fest(n,f)) for n,a,b,f in SCHNITTE]
if __name__ == '__main__': werkzeug.haupt(SCHNITTE)
