"""Folge 1 in Bewegung: Rüdiger gegen Sultan. Aufruf: python folge_01_film.py <Ausgabe> <Höhe> <Samples> <jedes n-te Bild> <alle|a:b|Liste> [Teil/Teile]
Der Schnittplan kommt aus ton/plan_folge_01.json (siehe film_plan.py)."""
import json, os
import folge_01_bilder as B
from folge_01_bilder import *
from duell import *
from types import SimpleNamespace as NS
PLAN = json.load(open(pathlib.Path(__file__).parent.parent/'ton'/os.environ.get('RUEDI_PLAN','plan_folge_01.json'))); DA = {n:b-a for n,a,b in PLAN['schnitt']}; B.FILM = True
def bau(f): return NS(**f())
def satz(n, k=0): a = next(a for m,a,b in PLAN['schnitt'] if m == n); return [q[1] for q in PLAN['saetze'] if q[0] == n][k]-a
def eltern(p, L):
    for o in L: o.parent = p
def ruck(t, zeiten): return sum(raus(t,z,z+.11) for z in zeiten)
def beben(t, t0, a): return stoss(t,t0,a)
BLAU = (.02,.13,.42); PL = (-1.0,-2.55)   # Rüdigers Platz auf dem Gehweg
def fest(t, T): T.location = t; return T
def tonne_b(x, y, dreh=0): T = tonne((x,y,.05),BLAU); T.rotation_euler[2] = dreh; quader((0,-.352,.80),(.44,.012,.17),farbe('weiss'),T,.01); schrift('PAPIER',(0,-.362,.80),.13,mat('blau_schrift',(.02,.14,.40),.5),T); return T
def tonne_r(ort=(0,0,0), e=None): T = tonne(ort); quader((0,-.352,.80),(.54,.012,.17),farbe('weiss'),T,.01); schrift('RESTMÜLL',(0,-.362,.80),.115,mat('dunkel',DUNKEL,.15),T); T.parent = e; return T
def gasse(blau=True):
    """Vorstadt mit beiden Straßenseiten, Rüdigers aufgemaltem Platz und den blauen Tonnen der Nachbarn."""
    siedlung(); gegenueber(); w = farbe('strich'); x,y = PL
    for a,b,c,d in ((0,-.52,1.16,.07),(0,.52,1.16,.07),(-.55,0,.07,1.1),(.55,0,.07,1.1)): quader((x+a,y+b,.053),(c,d,.006),w,None,0)
    schrift('RÜDIGER',(x,y,.058),.27,w,None,(0,0,0),.001)
    if blau: [tonne_b(q,-2.5,.1*sin(q*3)) for q in (-13.5,-8.2,7.4,13.2,20,27)]
    umland(48,True,7,30); luftdunst()
def ueberstrahl(e, r=7.5, n=22):
    """Lila Strahlenkranz für Sultans Auftritt."""
    g = gelenk('Strahlen',e); a_,b_ = leucht('strahl_a',(1.0,.62,.12),1.5),leucht('strahl_b',(.95,.27,.03),1.6)
    for i in range(n): p = 2*pi*i/n; q = 2*pi*(i+1)/n; netz([(0,0,0),(r*cos(p),0,r*sin(p)),(r*cos(q),0,r*sin(q))],[(0,1,2)],a_ if i%2 else b_,g)
    return g
class Rennen:
    """Höchsttempo: Rüdiger mit Wirbelbeinen, Staub, Funken und glühender Spur. y(t) = Ort, v(t) = Tempo in m/s."""
    def __init__(s, x=.9, spur=True):
        s.x = x; s.R = ruediger(2,.8); s.R.knie_an(); s.bein = beinrad(s.R); s.S = staub(46,(.66,.60,.54),7); [o[0].data.materials.__setitem__(0,dunst('staubwolke',(.80,.72,.62),.55)) for o in s.S]; random.seed(3); w = mat('papier',(.90,.88,.82),.9)
        s.P = [(quader((0,0,0),(.24,.32,.008),w,None,0),random.random(),random.uniform(-1,1),random.uniform(.6,1.5)) for _ in range(14)]; s.F = [(kugel((0,0,0),1,leucht('funke',(1,.55,.12),14)),random.random(),random.uniform(-1,1)) for _ in range(34)]
        s.G = [[kugel((0,0,0),1,glut('spurglut',(1,.30,.04),7)) for _ in range(9)] for _ in (0,1)] if spur else []
    def __call__(s, t, y, v, schnell=1):
        x, Y = s.x+.12*sin(t*2.6), y(t); s.R.ort(x,Y,0,0); s.R.renn(t,3.4,.42); s.bein(t,e(schnell,.25,.6),5.3); s.R.strähne.rotation_euler = (.9+.2*sin(t*47),0,0); g_ = min(1.6,.5+v(t)/40)
        [a.setze(((a.s*.40,0,1.24),(a.s*.62,.16,1.05),(a.s*.56,.50+.03*sin(t*50+a.s),1.12))) for a in s.R.arme] if schnell > .45 else 0
        def spur(L, dauer, f):
            for q in L: k = math.floor(t/dauer-q[1]); t0 = (k+q[1])*dauer; f(q,(t-t0)/dauer,t0,y(t0))
        def st(q,r,t0,Y0): g = q[3]*(.5+1.9*r)*(1-r)**.5*1.7*g_; q[0].location = (x+q[2]*.45*(1+r),Y0+.5,.10+.6*r*q[3]*2); q[0].scale = (max(.001,g),)*3
        def pa(q,r,t0,Y0): d = r*1.1; z = .4+q[3]*(4.4*d-3.4*d*d); q[0].location = (x+q[2]*(.4+2.4*r),Y0-6*r*(1-r),z); q[0].rotation_euler = (7*r*q[3]+q[2],5*r,9*r*q[2]); q[0].scale = (1,1,1) if z > .05 else (.001,)*3
        def fu(q,r,t0,Y0): q[0].location = (x+q[2]*(.3+1.2*r),Y0-v(t)*.10*r,.06+2.6*r*(1-r)*abs(q[2])); q[0].scale = (max(.001,.038*(1-r)*min(1,schnell*1.4)),)*3
        spur(s.S,.8,st); spur(s.P,1.1,pa); spur(s.F,.28,fu)
        for i,L in enumerate(s.G):
            for j,o in enumerate(L): u = y(max(0,t-.012-.017*j)); o.location = (x+(i-.5)*.42,u+.25,.07+.03*sin(t*60+j)); k = max(.001,schnell*(1-j/9)); o.scale = (.13*k,.34*k+.01,.10*k+.03*k*sin(t*70+j*2))
def fahrend(S, g, R, x, y, t, tempo=6, kurve=0):
    g.location = (x,y,.0+.015*abs(sin(t*23))); g.rotation_euler = (0,kurve*.6,kurve); [setattr(q,'rotation_euler',(-tempo*2*pi*t,0,0)) for q in R]
def lenker(S, winkt=0): S.arme[0].setze(((-.36,0,1.46),(-.52,-.22,1.24),(-.30,-.40,1.26))); S.arme[1].setze(armmix(((.36,0,1.46),(.52,-.22,1.24),(.30,-.40,1.26)),((.36,0,1.46),(.70,-.10,1.55),(.62,-.26,1.92)),winkt))
def sultan_faehrt():
    S = sultan(1.0); g,R,BL = roller(); S.w.parent = g; S.w.location = (0,.12,.27); fahrer(S,.10); lenker(S); return S,g,R,BL
def blinken(t, an=1):
    p = principled(bpy.data.materials['blinker-1']) if False else None
    for n in ('blinker-1','blinker1'):
        m = bpy.data.materials.get(n)
        if m: [setattr(q.inputs[1],'default_value',(30 if (t*2.6)%1 < .5 else .3)*an+.2) for q in m.node_tree.nodes if q.type == 'EMISSION']; [setattr(q.inputs['Emission Strength'],'default_value',(30 if (t*2.6)%1 < .5 else .3)*an+.2) for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED']
# ---------------------------------------------------------------- 1 Vorgarten
def start():
    gasse(); R = ruediger(0,.1); R.ort(-1.75,-.35,.03,.10); T = tonne_r((-.80,-.30,.03)); R.arme[1].setze(GRIFF); R.arme[0].setze(STEH_L); V_ = taube((-.84,-.31,1.235),-.5); k = Kam(30); D = DA['start']; z2 = satz('start',1); tb = z2+.35
    def u(t):
        z = raus(t,0,.8); q = e(t,.9,D); k(mix(mix((-3.8,-13.5,3.4),(-2.5,-7.4,1.45),z),(-1.75,-5.3,1.40),q), mix((-1.12,1,1.9),(-1.25,0,1.45),q), 30, .05*(1-z), .004, t)
        R.K.rotation_euler = (.03*sin(t*2)-.10*e(t,1.6,1.8)+.10*e(t,2.2,2.4)+.22*e(t,z2,z2+.25)*(1-e(t,z2+1.1,z2+1.3)),0,.12+.55*e(t,.8,1.0)-.75*e(t,1.7,1.95)+.35*e(t,z2,z2+.25)); R.w.scale = (1,1,1+.008*sin(t*3.3)); R.arme[1].setze(armmix(GRIFF,((.40,0,1.24),(.62,-.10,1.12),(.84,-.12,1.24)),.5*abs(sin(t*9))*e(t,tb,tb+.2)*(1-e(t,tb+.6,tb+.8))))
        f = max(0,t-tb); V_.location = (-.84+.9*f*f,-.31-.8*f,1.235+.05*abs(sin(t*9))*(t < tb)+2.6*f+1.4*f*f); V_.rotation_euler = (-.5*min(1,f*4),.35*sin(t*42)*(f > 0),-.5+.7*(int(t*2.2)%2)*(f == 0)+1.2*min(1,f*2)); T.rotation_euler = (.02*sin(t*38)*e(t,tb,tb+.2)*(1-e(t,tb+.6,tb+.8)),0,0)
    return u
def auftritt():
    """Rüdiger steht vorn, hinter ihm driftet Sultan ins Bild. Bild friert ein, Strahlen, Name."""
    gasse(); R = ruediger(0,.1); S,g,RA,BL = sultan_faehrt(); tonne_b(1.55,-2.5,-.1); D = DA['sultan']; s0 = satz('sultan'); tf = s0-.10; ST = ueberstrahl(None); k = Kam(32); W = staub(34,(.66,.60,.54),9); [o[0].data.materials.__setitem__(0,dunst('driftstaub',(.62,.45,.78),.6)) for o in W]; gl = [quader((0,0,0),(.03,.02,l),leucht('blinkstern',(1,.93,.7),25),None,0) for l in (.9,.9)]; F = flaeche((-1,-8,3.5),(-.6,-2.2,1.5),0,2.5,(1,.95,.9))
    def u(t):
        f = t >= tf; T_ = min(t,tf); q = raus(T_,.45,tf); x = 9.5-10.0*q; S_ = .5*(1-q); g.location = (x,-2.35+.25*sin(q*pi),.05); g.rotation_euler = (0,.28*sin(q*pi)*(1-q),-pi/2+(pi/2+.20)*e(T_,tf-.55,tf-.12)); [setattr(r,'rotation_euler',(-40*(1-(1-q)**1.5),0,0)) for r in RA]
        S.K.rotation_euler = (.05,0,.55*(1-e(T_,tf-.35,tf-.1))); S.w.rotation_euler[0] = .10-.10*e(T_,tf-.3,tf-.05); lenker(S,.0+1.0*e(t,tf+.05,tf+.25)*(1-.0)); S.arme[1].setze(armmix(((.36,0,1.46),(.52,-.22,1.24),(.30,-.40,1.26)),((.36,0,1.46),(.62,-.22,1.58),(.33,-.40,2.02)),e(t,tf+.55,tf+.75)))
        h = e(T_,.50,.70); R.ort(-2.35,-3.35,.05,.10); R.arme[0].setze(armmix(STEH_L,((-.40,0,1.24),(-.60,-.24,1.0),(-.12,-.60+.06*sin(T_*26),1.02)),1-h)); R.arme[1].setze(armmix(STEH_R,((.40,0,1.24),(.60,-.24,1.0),(.12,-.60-.06*sin(T_*26),1.08)),1-h)); R.K.rotation_euler = (.25*(1-h),0,.0+1.15*e(T_,tf-.42,tf-.18)); R.w.rotation_euler[1] = 0
        for o,a,b,c in W: r = max(0,min(1,(T_-.55-a*.7)/.9)); xx = 9.5-10.0*raus(.55+a*.7,.45,tf); o.location = (xx+b*.3,-2.1+.4*b,.15+.8*r*c*3); o.scale = (max(.001,c*(.6+2.4*r)*(1-r)**.5*1.6) if 0 < r < 1 else .001,)*3
        p = raus(t,tf,tf+.16); a = 1-e(t,D-.20,D-.05); ST.location = (-.52,-1.62,1.75); ST.rotation_euler = (0,.35*t,0); ST.scale = (max(.001,p*a),)*3; F.data.energy = 260*p*a
        b_ = math.exp(-((t-tf-.85)/.10)**2); [(setattr(o,'location',(-.38,-3.25,2.28)),setattr(o,'rotation_euler',(0,i*pi/2+.4+t*2,0)),setattr(o,'scale',(max(.001,b_),)*3)) for i,o in enumerate(gl)]
        k(mix(mix((-1.7,-8.6,1.55),(-1.45,-7.8,1.55),e(t,0,tf)),(-1.35,-7.0,1.55),raus(t,tf,tf+.14)+.25*e(t,tf+.14,D)), mix((-1.35,-2,1.52),(-1.22,-2,1.62),raus(t,tf,tf+.14)), 32, .0-.05*p*a, .05*math.exp(-(t-tf)*7) if f else .004, t)
    return u
def platz():
    """Rüdiger hat seinen Platz mit dem Handtuch reserviert, Sultan parkt trotzdem darauf."""
    gasse(); R = ruediger(0,.1); S,g,RA,BL = sultan_faehrt(); tonne_b(2.0,-2.5,-.1); H = handtuch(None,(PL[0],PL[1],.07)); H.scale = (1.15,1,1); k = Kam(30); D = DA['platz']; s1 = satz('platz',1); s2 = satz('platz',2); tp = s2+.42; W = staub(20,(.66,.60,.54),9); [o[0].data.materials.__setitem__(0,dunst('staubwolke',(.80,.72,.62),.55)) for o in W]
    def u(t):
        q = raus(t,s2-.55,tp); w = math.exp(-max(0,t-tp)*6)*sin(max(0,t-tp)*22)*(t > tp); g.location = (mix((8.5,0,0),(PL[0]+.12,0,0),q)[0],-2.50+.25*sin(q*pi),.075); g.rotation_euler = (.05*w,.22*sin(q*pi)*(1-q)+.04*w,-pi/2+(pi/2-.10)*e(t,tp-.45,tp)); [setattr(r,'rotation_euler',(-26*q,0,0)) for r in RA]
        v = e(t,tp+.12,tp+.42); lenker(S); verschraenkt(S,v,(((-.36,0,1.46),(-.52,-.22,1.24),(-.30,-.40,1.26)),((.36,0,1.46),(.52,-.22,1.24),(.30,-.40,1.26)))); S.K.rotation_euler = (.05-.20*v,0,.35*(1-v)+.20*v); H.scale = (1.15+.03*w,1,1); H.rotation_euler = (0,0,.10*e(t,tp-.15,tp))
        st = e(t,s1-.05,s1+.15)*(1-e(t,s1+.75,s1+.95)); R.ort(-2.35,-2.75,.05,.55+.2*e(t,s2-.2,s2)); R.w.rotation_euler[0] = .22*st; R.K.rotation_euler = (.42*(1-e(t,s2-.25,s2-.05)),0,.25+.35*e(t,s2-.25,s2-.05)); R.strähne.rotation_euler = (0,.9*e(t,tp,tp+.12),0)
        R.arme[1].setze(armmix(((.40,0,1.24),(.62,-.22,1.02),(.60,-.62,.92)),((.40,0,1.24),(.62,-.40,1.0),(.66+.10*sin(t*14),-.80,.72)),st)); R.arme[1].setze(armmix(((.40,0,1.24),(.62,-.22,1.02),(.60,-.62,.92)),STEH_R,e(t,tp,tp+.4))) if t > s2 else None
        for o,a,b,c in W: r = max(0,min(1,(t-tp+.25-a*.4)/.8)); o.location = (PL[0]+1.2*a+b*.5+.5*r,-2.6+.5*b,.15+.8*r*c*3); o.scale = (max(.001,c*(.5+2.0*r)*(1-r)**.5*1.3) if 0 < r < 1 else .001,)*3
        z = e(t,s2-.3,tp); k(mix((-1.35,-6.6,1.75),(-1.15,-7.2,1.30),z), mix((-1.30,-2.4,.95),(-1.15,-2.4,1.25),z), 30, .02, stoss(t,tp,.05)+.003, t)
    return u
def wette():
    """Duell der Blicke: Nase an Nase, Funken dazwischen."""
    gasse(False); R = ruediger(0,.5); S = sultan(1.0); H = handtuch(None,(PL[0],PL[1],.07)); k = Kam(48); D = DA['wette']; F = [(kugel((0,0,0),1,leucht('funke',(1,.55,.12),14)),i*.37%1,random.Random(i).uniform(-1,1)) for i in range(26)]; zk = [schlauch([(0,0,0)]*6,.012,leucht('blitzdraht',(1,.85,.5),22)) for _ in range(2)]
    def u(t):
        q = e(t,0,.35); n = .05*e(t,.35,D); R.ort(-1.98+.12*q+n,-2.55,.05,pi/2-.28); S.ort(.02-.14*q-n,-2.55,.05,-pi/2+.28); R.w.rotation_euler[0] = .10*q; S.w.rotation_euler[0] = .20*q; R.K.rotation_euler = (-.28,0,.20); S.K.rotation_euler = (.30,.0,-.18); R.strähne.rotation_euler = (.1*sin(t*40),0,0)
        [a.setze(((a.s*.40,0,1.24),(a.s*.72,.05,1.02),(a.s*.50,-.10,.72))) for a in R.arme]; [a.setze(((a.s*.36,0,1.46),(a.s*.68,.08,1.22),(a.s*.42,-.06,.98))) for a in S.arme]
        c = Vector((-.98,-3.02,2.03))
        for i,(o,p,b) in enumerate(F): r = (t*2.2+p)%1; w = i*2.4; o.location = c+Vector((.55*r*cos(w),-.1,.55*r*sin(w)-.5*r*r)); o.scale = (max(.001,.022*(1-r)*q),)*3
        for j,o in enumerate(zk):
            rn = random.Random(int(t*14)*7+j)
            for i,b in enumerate(o.data.splines[0].bezier_points): b.co = Vector((-1.42,-2.98,2.02)).lerp(Vector((-.56,-2.98,2.12)),i/5)+Vector((0,0,rn.uniform(-.09,.09) if 0 < i < 5 else 0)); b.handle_left_type = b.handle_right_type = 'VECTOR'
        k(mix((-1.0,-8.8,1.75),(-1.0,-7.3,1.85),e(t,0,D)), (-1.0,-2.5,1.86), 48, .03*sin(t*3), .008, t)
    return u
def rad():
    gasse(); T = None; R = ruediger(0,.1); A = gelenk('Kipp',None,(-1.05,-.45,.03)); tonne_r((0,0,0),A); R.ort(-1.25,.75,.03,.05); [a.setze(((a.s*.40,0,1.24),(a.s*.52,-.40,1.10),(a.s*.26,-.80,1.12))) for a in R.arme]; k = Kam(24); D = DA['rad']; g0 = R.w.location.copy()
    def u(t):
        p = sum(math.exp(-((t-c)/.13)**2) for c in (.18,.62,1.05,1.42)); w = p*sin(t*46); A.rotation_euler = (-.10-.05*p,.13+.035*w,.35+.05*w); A.location = (-1.05+.012*w,-.45-.03*p,.03+.02*p); R.w.location = (g0.x+.01*w,g0.y-.10*p,g0.z); R.w.rotation_euler = (.10*p,.015*w,.05); R.K.rotation_euler = (.42+.10*p,0,.05)
        q = e(t,0,D); k(mix((-2.35,-3.3,.42),(-1.98,-2.15,.30),q), mix((-1.0,.1,1.05),(-1.05,.0,.80),q), 24, .05+.02*sin(t*2), .02*p, t)
    return u
def nahe(name, ort, dreh, n0, kulisse, los=False):
    """Nahaufnahme für Rüdigers Satz: drei harte Rucke auf das Gesicht, der Mund bewegt sich. los: danach rennt er in die Kamera."""
    def f():
        kulisse(); a = satz(name); D = DA[name]; R0 = ruediger(n0,.25); R0.ort(*ort,dreh); knopf_ = name == 'knopf'; R1 = ruediger(n0+1,.25) if knopf_ else R0; R1.ort(*ort,dreh); k = Kam(45,None); x,y,z = ort; c,s_ = cos(dreh),sin(dreh); K = KNOPF_Z[n0]; vor = lambda d,h,q=0: (x+s_*d+c*q,y-c*d+s_*q,z+h); M = [kugel((0,-.462,-.215),1,mat('mund_auf',(.045,.006,.008),.6),R.K) for R in {id(R0):R0,id(R1):R1}.values()]
        if los: R0.knie_an()
        def u(t):
            zu = knopf_ and t > .50
            if knopf_: R0.zeige(not zu); R1.zeige(zu)
            sp = (a < t < a+.95)*abs(sin((t-a)*13.5))**.7*(1-.4*e(t,a+.5,a+.95)); [setattr(m,'scale',(.050+.018*sp,.022,.004+.056*sp) if sp > .12 else (.001,)*3) for m in M]
            for R in (R0,R1):
                R.K.rotation_euler = (.42*(1-e(t,a-.30,a-.05)) if knopf_ else (-.62 if name == 'ham2' else 0)*(1-e(t,a-.32,a-.08)),.02*sin(t*2),.0); R.K.scale = (1,1,1+.020*sp)
                if knopf_: h = ((.30,-.62,K-.03),(.075,-.60,K+.0)); q = e(t,.15,.48); g = mix(*h,q); w = e(t,.60,.80); R.arme[1].setze(((.40,0,1.24),mix((.72,-.34,.95),(.60,-.06,1.0),w),mix(g,(.60,-.16,.74),w)))
            st = ruck(t,(a,a+.30,a+.62)); m_ = e(t,a-.32,a-.06) if knopf_ else 1; l_ = a+1.10
            p0, z0 = vor(1.55,K+.22,-.18), vor(.4,K,.0); p1, z1 = vor(4.3-.72*st,1.92,-.25+.08*st), vor(0,1.72+.04*st)
            if los and t > l_:   # Ausholen, dann ungebremst in die Kamera
                q = t-l_; ho = e(q,0,.22); g = rein(q,.22,D-l_); zu_ = raus(q,0,.2); p1 = mix(p1,vor(5.6,1.35,-.1),zu_); z1 = mix(z1,vor(0,1.35),zu_); d_ = -.35*ho+5.6*g; R0.ort(x+s_*d_,y-c*d_,z,dreh); R0.renn(q,3.9,.34) if q > .2 else 0; k(p1,z1,42+7*st*(1-zu_)-8*zu_,.03,.05*g,t); return
            k(mix(p0,p1,m_),mix(z0,z1,m_),42+7*st*m_,.03+.018*st,.012*math.exp(-((t-a)%.31)*14)*(t > a),t)
        return u
    return f
knopf = nahe('knopf',(-1.72,-.35,.03),.10,0,lambda: (gasse(),tonne_r((-.72,-.30,.03))))
ham2 = nahe('ham2',(.2,8.6,0),0,1,lambda: (strasse(),verkehr(),passanten(leute(),GEHER)(.2,9)))
ham3 = nahe('ham3',(-1.75,-2.6,.05),.10,4,gasse,True)
def stossen():
    gasse(); R = ruediger(1,.4); R.knie_an(); A = gelenk('Achse'); tonne_r((0,-.27,-.13),A); S = sultan(1.0); H = handtuch(None,(PL[0],PL[1],.07)); H.scale = (1.15,1,1); tonne_b(1.6,-2.5,-.1); k = Kam(24); D = DA['stoss']; tk = .52; DR = [welle_ring() for _ in range(3)]; rnd = random.Random(4); LA = [(quader((0,0,0),(.26,.20,.07),farbe('grau'),None,.02),rnd.uniform(-1,1),rnd.uniform(3,8),rnd.uniform(4,9),rnd.uniform(-9,9)) for _ in range(18)]; W = staub(40,(.66,.60,.54),9); [o[0].data.materials.__setitem__(0,dunst('staubwolke',(.80,.72,.62),.55)) for o in W]
    def u(t):
        h = e(t,.05,tk-.12); s_ = rein(t,tk-.12,tk); d = max(0,t-tk); y = -.15-17*d; A.location = (-1.25+.6*d,y,.18+1.6*d*(1-1.6*d) if d < .6 else .15); A.rotation_euler = (-.10*h+(-.45-.0*d)*min(1,d*9),.25*sin(d*21)*min(1,d*4),.1*sin(d*13)); lf = max(0,t-1.05)
        R.ort(-1.35,1.05+.55*h-.75*s_-13*lf*lf-2.5*lf,.03,0); R.w.rotation_euler[0] = -.16*h+.62*s_*(1-e(t,tk+.12,tk+.35)); ar = ((.40,0,1.24),(.50,-.12,1.18),(.26,-.36,1.22)); br = ((.40,0,1.24),(.42,-.42,1.26),(.24,-.86,1.22)); q = s_*(1-.6*e(t,tk+.2,tk+.4)); [a.setze(tuple((x*a.s,y_,z_) for x,y_,z_ in armmix(ar,br,q))) for a in R.arme]; R.K.rotation_euler = (.05-.2*s_,0,0)
        if lf > 0: R.renn(lf,3.8,.40); R.strähne.rotation_euler = (.9,0,0)
        for i,o in enumerate(DR): druck(o,t,tk+.07*i,(-1.25,-.6-.8*i,.95),4.6-1.0*i,.5,(pi/2,0,0))
        w = math.exp(-d*3)*sin(d*16)*(d > 0); S.ort(.55+.55*min(1,d*3)*(d > 0),-2.2,.05,.45); S.w.rotation_euler[0] = -.42*e(t,tk+.05,tk+.2)*(1-e(t,tk+.7,tk+1.0)); S.K.rotation_euler = (.0,0,.55-1.3*e(t,tk+.12,tk+.3)); [a.setze(armmix(((a.s*.36,0,1.46),(a.s*.62,.0,1.2),(a.s*.36,-.26,1.10)),((a.s*.36,0,1.46),(a.s*.72,-.05,1.55),(a.s*.92,-.12,1.90)),e(t,tk+.05,tk+.2)*(1-e(t,tk+.9,tk+1.1)))) for a in S.arme]
        f = max(0,t-tk-.10); H.location = (PL[0]+1.3*f+.4*sin(f*5),PL[1]-3.0*f,.07+4.6*f-1.1*f*f); H.rotation_euler = (5*f,3*f,2*f)
        for o,a,vy,vz,ra in LA: r = max(0,t-tk-.02); o.location = (-1.25+a*.5+a*5*r,-1.1-vy*r,max(.06,.45+vz*r-7*r*r)) if r else (0,0,-9); o.rotation_euler = (ra*r,3*ra*r,a)
        for o,a,b,c in W: r = max(0,min(1,(t-tk-a*.5)/.9)); o.location = (-1.25+b*(.4+2.2*r),-.2-9*a*.5,.15+.9*r*c*3); o.scale = (max(.001,c*(.7+2.8*r)*(1-r)**.5*1.7) if 0 < r < 1 else .001,)*3
        k(mix((-.7,-6.5,1.0),(-.65,-7.6,1.10),e(t,tk,tk+.3)), mix((-1.0,-.5,1.25),(-.8,-1,1.45),e(t,tk,tk+.4)), 25-3*e(t,tk,tk+.15), .02+.03*sin(d*30)*math.exp(-d*5), stoss(t,tk,.16)+.05*e(t,1.35,1.7), t)
    return u
# ---------------------------------------------------------------- 2 Jagd durch die Stadt
def _jagd(n=22): strasse(46,-165); A = autos(); parker(A,[(j,3.35,30-j*7.0,0) for j in range(n) if j not in (5,14)]+[(j+2,-3.35,33-j*6.4,pi) for j in range(n+2)]); weg(A); return passanten(leute(),GEHER)
class Rolltonne:
    def __init__(s, x): s.x = x; s.A = gelenk('Rolltonne'); tonne_r((0,-.27,-.13),s.A); s.F = [(kugel((0,0,0),1,leucht('funke',(1,.55,.12),14)),random.random(),random.uniform(-1,1)) for _ in range(26)]
    def __call__(s, t, Y, v):
        s.A.location = (s.x+.25*sin(t*3.1),Y,.16+.10*abs(sin(t*15))); s.A.rotation_euler = (-.42+.08*sin(t*19),.12*sin(t*13),.16*sin(t*3.1+1.5))
        for o,p,b in s.F: r = (t/.26+p)%1; o.location = (s.A.location.x+b*(.3+.9*r),Y+.1+v*.07*r,.06+2.4*r*(1-r)*abs(b)); o.scale = (max(.001,.036*(1-r)),)*3
def lauf():
    P = _jagd(); L = Rennen(.85); T = Rolltonne(.35); k = Kam(24); D = DA['lauf']; a_ = 58/D; v = lambda t: 10+a_*t; y = lambda t: 34-10*t-a_*t*t/2; ab = lambda t: 5.6+3.4*e(t,.5,D)
    def u(t):
        Y = y(t); s_ = e(t,.35,1.2); L(t,y,v,s_); P(t,Y); T(t,Y-ab(t),v(t)); L.R.K.rotation_euler[2] = .10*sin(t*3); q = e(t,0,D)
        k(mix((-1.9,Y-12.4,1.0),(-1.0,Y-6.0,.95),e(t,.5,D-.3)), mix((.55,Y-3,1.35),(.8,Y,1.5),e(t,.3,1.6)), 27-6*q, .07*sin(t*2.4), .012+.030*q, t)
    return u
def blitz():
    P = _jagd(8); L = Rennen(.35); T = Rolltonne(.6); D = DA['blitz']; tf = .42; v = lambda t: 62; y = lambda t: 9.6+62*(tf-t); B_ = gelenk('Blitzer',None,(-3.05,10.4,0)); zylinder((0,0,.7),.07,1.4,mat('mast',(.05,.055,.07),.4),B_); K = gelenk('BK',B_,(0,0,1.75)); quader((0,0,0),(.60,.55,.92),mat('blitzkasten',(.95,.30,.04),.35),K,.07); [kugel((0,-.27,o),(.15,.06,.15),mat('linse',(.02,.05,.08),.05) if o < 0 else leucht('blitzlicht',(1,.97,.9),30),K) for o in (.20,-.18)]; k = Kam(27)
    def u(t):
        L(t,y,v,1); T(t,y(t)-9,62); P(t,y(t)); K.rotation_euler = (.18*math.exp(-max(0,t-tf)*3)*sin(max(0,t-tf)*20)*(t > tf),0,.5+.9*e(t,tf,tf+.25)); k((-1.35,2.7,1.15), (-.45,11,2.0), 27, .04*sin(t*2.6), .02+stoss(t,tf-.02,.12), t)
    return u
def ueberholt():
    """Sultan zieht vorbei, ohne hinzusehen, und sprüht Rüdiger Parfüm ins Gesicht."""
    P = _jagd(); L = Rennen(1.35); S,g,RA,BL = sultan_faehrt(); D = DA['ueber']; s1 = satz('ueber',1); vv = min(62,170/D); v = lambda t: vv; y = lambda t: 38-vv*t; k = Kam(28); FL = flakon(S.w); rn = random.Random(5); du = [(kugel((0,0,0),1,dunst('parfum',(.62,.30,.95),.75)),i/34,rn.uniform(-1,1),rn.uniform(-1,1)) for i in range(34)]; ts = s1-.10; te = s1+1.0
    def u(t):
        Y = y(t); L(t,y,v,1); P(t,Y); an = e(t,.15,s1-.45); ab = rein(t,te+.10,D+.05); dy = 7.5-7.6*an-13*ab; X = -.45; fahrend(S,g,RA,X+.06*sin(t*3),Y+dy,t,9,.04*sin(t*3)); w = e(t,ts-.35,ts-.1)*(1-e(t,te,te+.25)); S.K.rotation_euler = (-.16,0,-.12-.25*w); H = ((.36,0,1.46),(.66,-.10,1.52),(.98,-.20,1.80)); S.arme[1].setze(armmix(((.36,0,1.46),(.52,-.22,1.24),(.30,-.40,1.26)),H,w)); FL.location = Vector(S.arme[1].ende)+Vector((.03,-.05,.12)); FL.rotation_euler = (0,0,.9); FL.scale = (max(.001,w*1.25),)*3
        tr = e(t,ts+.12,ts+.30)*(1-e(t,te+.35,te+.6)); L.R.K.rotation_euler = (-.22*tr+.05*sin(t*34)*tr,.10*tr,.55*tr)
        for o,p,b,c in du:
            q = (t/.55+p); t0 = (math.floor(q)-p)*.55; r = q%1; auf = ts <= t0 <= te; o.location = mix((X+.98,Y+dy-.35,2.05),(1.35+.35*b,Y-.45+1.3*r*r+.2*c,2.00+.38*c),min(1,r*2.0)); o.scale = (max(.001,(.07+.42*r)*(1-r)**.5) if auf else .001,)*3
        z = e(t,s1-.35,s1-.05)*(1-e(t,D-.45,D-.2)); k(mix((-.35,Y-6.6,1.15),(.55,Y-5.3,1.75),z), mix((.30,Y+.3,1.45),(.50,Y,1.85),z), 26+4*z, .05*sin(t*2.2)-.03*z, .022, t)
    return u
def transporter():
    """Autotransporter, die Rampe zeigt nach +y. Rampenfuß bei y = 0, Kante oben bei y = -9, Höhe 3,3."""
    g = gelenk('Transporter'); o = mat('wagen_o',(.90,.26,.02),.28); m = farbe('metall'); st = mat('stahl',(.36,.38,.42),.35); N = Netze(); w = math.atan2(3.3,9); l = math.hypot(9,3.3)
    for x in (-.78,.78): quader((x,-4.5,1.65),(.62,l,.10),st,g,.01,(w*-1,0,0) if False else (-w,0,0)); [quader((x,-.3-.42*i,.08+.367*.42*i*1.0+.0),(.60,.05,.05),o,g,0,(-w,0,0)) for i in range(20)]
    for y,z in ((-3.4,1.2),(-6,2.1),(-8.8,3.1)): [quader((s*1.12,y,z/2+.35),(.10,.12,z),o,g,.01) for s in (-1,1)]
    quader((0,-7.0,.72),(2.3,8.4,.22),m,g,.03); quader((0,-13.0,1.75),(2.35,2.3,2.5),o,g,.22); quader((0,-14.16,2.15),(2.0,.06,.95),farbe('glas'),g,.05); quader((0,-12.6,3.15),(1.9,1.4,.4),o,g,.15)
    for y in (-4.6,-5.7,-8.6,-13.2): [(zylinder((s*.95,y,.48),.48,.32,mat('gummi',(.02,.02,.022),.8),g,(0,pi/2,0),.06),zylinder((s*1.13,y,.48),.22,.03,m,g,(0,pi/2,0))) for s in (-1,1)]
    A = autos(); c,_ = kopie(A[1]); c.parent = g; c.location = (0,-9.6,.84); weg(A); [quader((s*.9,-.05,.45),(.10,.08,.9),mat('warn%d'%(s>0),(.9,.6,.05),.5),g,.01) for s in ()]; return g
def rampe():
    strasse(); A = autos(); parker(A,[(j,3.35,30-j*7.0,0) for j in (0,1,2,4,5)]+[(j,-3.35,33-j*6.4,pi) for j in (0,1,2)]); weg(A); P = passanten(leute(),GEHER); G = transporter(); G.location = (.2,5.5,0); T = Rolltonne(.2); L = Rennen(.2); D = DA['rampe']; tr = min(1.35,D*.45); k = Kam(24); yT = lambda t: 5.5+34*(tr-t); tl = tr+9/34; v = lambda t: 45*(1-e(t,tr+.05,tr+.75)); st = tr+.75
    yR = lambda t: 5.5+2.2+(22.5*(1-e(t,0,st))**1.0 if t < st else 0)*1.0+max(0,(.4-t))*30; DR = [welle_ring() for _ in range(2)]
    def u(t):
        Y = yT(t); T(t,Y,34); P(t,yR(t))
        if t > tr and t <= tl: h = (5.5-Y)*.367; T.A.location = (.2,Y,.18+h+.05); T.A.rotation_euler = (-.42-.35,.05*sin(t*40),0)
        elif t > tl: d = t-tl; T.A.location = (.2+.4*d,-3.5-6*d,3.55+27*d-3*d*d); T.A.rotation_euler = (-.8-7*d,3*d,2*d)
        if t > tl: [setattr(o,'scale',(.001,)*3) for o,_,_ in T.F]
        for i,o in enumerate(DR): druck(o,t,tl+.06*i,(.2,-3.8-1.4*i,3.8+1.3*i),2.4,.4,(.8,0,0))
        s_ = 1-e(t,st-.45,st-.1); L(t,yR,v,s_); 
        if t > st-.2: a = e(t,st-.1,st+.15); L.R.ort(.2,yR(t),0,0); L.R.renn(0,3,.05*(1-a),.0) if False else None; L.R.w.rotation_euler = (-.10*a*(1-e(t,st+.2,st+.5)),0,0); L.bein(t,0,1); L.R.renn(.0,0,.02); L.R.K.rotation_euler = (-.55*a,0,0); L.R.arme[1].setze(armmix(STEH_R,((.40,0,1.24),(.62,-.18,1.42),(.30,-.46,1.95)),a)); L.R.arme[0].setze(STEH_L)
        q = e(t,tr-.15,tl+.25); auf = e(t,tl+.02,tl+.32)*(1-e(t,tl+.55,tl+.85)); k(mix((-3.7,-8.4,2.2),(-3.7,-7.6,1.8),q), mix(mix(mix((-.4,7,1.7),(-.2,3.5,2.4),q),(.2,-4.6,9.5),auf),(-.3,6.6,1.8),e(t,tl+.55,tl+.85)), 23, -.05+.05*sin(t*2), stoss(t,tr,.05)+stoss(t,tl,.10)+.006, t)
    return u
# ---------------------------------------------------------------- 3 Hoch hinaus
def wolkenfeld(z=-26, n=420, seed=9):
    rnd = random.Random(seed); wk = mat('wolkenkern',(.93,.94,.97),1); netzkopien([(rnd.uniform(-190,190)*q*1.6,-30+340*q,z,*(rnd.uniform(4,10)*(.5+q),)*2,rnd.uniform(2,5)*(.5+q)) for q in [rnd.random()**1.1 for _ in range(n)]],wk,(18,9))
def steckt():
    stadt.licht(); umland(20,True,5,0); F = flieger(); T = gelenk('T'); tonne_r((0,0,-.62),T); T.scale = (1.7,)*3; k = Kam(30); D = DA['steckt']; ti = .62; luftdunst(); H = 150; du = [(kugel((0,0,0),1,dunst('rauch_f',(.30,.28,.30),.55)),i*.11%1,random.Random(i).uniform(-1,1)) for i in range(16)]; DR = welle_ring(); tr = [quader((0,0,0),(.35,.25,.04),farbe('weiss'),None,0) for _ in range(9)]
    def u(t):
        b = math.exp(-max(0,t-ti)*2.6)*sin(max(0,t-ti)*9)*(t > ti); F.location = (0,0,H+.5*b); F.rotation_euler = (.03*b,-.26*b-.05,0); p = F.matrix_basis @ Vector((-7.4,-.2,-.05)); q = min(1,t/ti)
        T.location = Vector((-7.4+3*(1-q),6-6.2*q,H-34*(1-q))) if t < ti else p; T.rotation_euler = (3-9*(1-q),5*(1-q),0) if t < ti else (2.75,-.26*b-.05+.2,.3); druck(DR,t,ti,(-7.4,-.4,H+.2),4.5,.45,(0,0,0))
        for o,c,a in du: r = (t/.8+c)%1; o.location = (-7.4+a*.3,.4+15*r,H+.6+1.0*r); o.scale = (max(.001,(.15+.9*r)*(1-r)**.6*(t > ti)),)*3
        for i,o in enumerate(tr): d = max(0,t-ti); o.location = (-7.4+(i-4)*1.2*d,5*d*(1+i%3),H+(5+i%4)*d-8*d*d) if d else (0,0,-90); o.rotation_euler = (9*d+i,7*d,i)
        z = e(t,ti-.05,D); k(mix((-15,-15,H-3.5),(-11.6,-7.6,H+2.2),z), mix((-3,0,H+.0),(-5.2,.4,H+.4),z), 30, .08*sin(t*1.5)+.05*b, stoss(t,ti,.35)+.02, t)
    return u
def hochhaus_():
    """Glasfassade zeigt nach +y. Rüdiger läuft senkrecht, Sultan fährt daneben im gläsernen Aufzug."""
    stadt.licht(); umland(60,True,5,14); H = 78; N = Netze(); gl = mat('fassade',(.045,.13,.20),.08); quader((0,-7,H/2),(20,14,H),gl,None,0); [N.q((x,.05,H/2),(.16,.22,H),'creme') for x in [-10+2*i for i in range(11)]]; [N.q((0,.04,z),(20,.20,.28),'creme') for z in [3.2*i for i in range(int(H/3.2)+1)]]; rnd = random.Random(3); [N.q((-9+2*i,.012,1.6+3.2*j),(1.7,.02,2.7),'warm') for i in range(10) for j in range(24) if rnd.random() < .12]
    sonne((-.95,0,.45),3.6,(1,.92,.80),.02); N.q((0,-7,H+.4),(20.6,14.6,.8),'grau'); quader((0,34,-.09),(30,66,.1),foto('m_asphalt','asphalt_02',4.0,(1,.98,.97),1.0,1.15,.45,0,False,.92),None,0); [N.q((0,4+5*i,-.03),(.18,2.4,.02),'strich') for i in range(11)]; [N.q((s*8.6,34,-.02),(4,66,.14),'gehweg') for s in (-1,1)]; N.fertig(None,0); A = autos(); parker(A,[(i,(-1)**i*4.6,6+i*4.7,0 if i%2 else pi) for i in range(11)]); weg(A); luftdunst()
    for x in (2.5,5.1): quader((x,.55,H/2),(.12,.12,H),farbe('metall'),None,0)
    C = gelenk('Kabine'); quader((0,0,-.06),(2.4,1.7,.14),farbe('orange'),C,.03); quader((0,0,2.95),(2.4,1.7,.14),farbe('orange'),C,.03); [quader((x,y,1.45),(.08,.08,2.9),farbe('metall'),C,.01) for x in (-1.14,1.14) for y in (-.78,.78)]; S = sultan(1.0); S.w.parent = C; S.w.location = (.05,.0,.02); ha = quader((0,0,0),(.13,.03,.24),mat('dunkel',DUNKEL,.15),S.w,.02)
    R = ruediger(2,.8); R.knie_an(); be = beinrad(R); G = gelenk('Senkrecht'); G.rotation_euler = (-pi/2,0,0); R.w.parent = G; SP = [(netz([(0,0,0)]+[(.7*rn.random()*cos(i*.9),0,.7*rn.random()*sin(i*.9)) for i in range(7)],[(0,i+1,(i+1)%7+1) for i in range(7)],mat('sprung',(.75,.85,.92),.2)),j) for j,rn in enumerate([random.Random(q) for q in range(26)])]; k = Kam(22); D = DA['hoch']; s1 = satz('hoch',1); s2 = satz('hoch',2); ab = D-.55; z0 = 3; vz = (H-1-z0)/ab; F = [(quader((0,0,0),(.12,.02,.16),mat('scherbe',(.7,.85,.95),.05),None,0),i*.071%1,random.Random(i).uniform(-1,1)) for i in range(30)]
    def u(t):
        zR = z0+vz*t; j = max(0,t-ab); X = -1.3; y = .05+9*j-0*j*j; G.location = (X,y+.02,zR if j == 0 else H-1+26*j); R.w.location = (0,0,0); R.w.rotation_euler = (0,0,0); R.renn(t,3.4,.40,.05); be(t,1 if j == 0 else 0,5.3); R.strähne.rotation_euler = (.9,0,0); G.rotation_euler = (-pi/2+.5*min(1,j*4),0,0)
        for o,i in SP: zz = z0+vz*(i+.5)/26*ab; o.location = (X+(.2 if i%2 else -.2),.03,zz); o.scale = (1.6,1,1.6) if zR > zz+.1 else (.001,)*3
        for o,p,b in F: r = (t/.7+p)%1; t0 = t-r*.7; o.location = (X+b*(.3+1.6*r),.3+3*r,z0+vz*max(0,min(t0,ab))-4*r-7*r*r); o.rotation_euler = (9*r,b*9,7*r); o.scale = (1.4*(t < ab+.4),)*3
        zS = zR-1.0-5.5*(1-e(t,s1-.2,s2+.15)); C.location = (3.8,1.15,min(zS if j == 0 else zS,H-1.6)+(0)); S.ort(.05,0,.02,pi-.45); w = e(t,s2+.1,s2+.35); S.arme[0].setze(((-.36,0,1.46),(-.58,-.04,1.2),(-.40,-.22,1.0))); S.arme[1].setze(armmix(((.36,0,1.46),(.60,-.04,1.2),(.40,-.22,1.0)),((.36,0,1.46),(.70,-.20,1.52),(.52,-.62,1.86)),w)); ha.location = Vector(S.arme[1].ende)+Vector((0,-.05,.12)); S.K.rotation_euler = (-.10*w,.12*w,-.35*w)
        q = e(t,0,.6); z = e(t,s2-.15,s2+.15)*(1-e(t,D-.75,D-.5)); up = e(t,D-.75,D-.45); zk = min(zR,H-1); k(mix(mix((-7.0,5.8,zk+3.6),(4.6,6.6,zS+2.4),z),(2.2,8.5,H-1.5),up), mix(mix((-.6,.9,zk-.5),(2.9,1.0,zS+1.65),z),(-1.0,4.2,H+7.5*min(1,.3+j*1.6)),up), 22+5*z, .10*sin(t*1.6)*(1-z), .02+stoss(t,ab,.08), t)
    return u
def reihe12():
    """In der Kabine: Rüdiger geht draußen über die Tragfläche, der Fluggast zieht die Blende zu."""
    m = bau(B.flugzeug); [setattr(o,'hide_render',True) for o in [m.L]+m.L.children_recursive+[m.F.w.parent]+m.F.w.parent.children_recursive+m.GA.children_recursive]; D = DA['flug']; T = gelenk('T',None,(1.75,8.5,1.35)); T.rotation_euler = (2.8,.2,.4); tonne_r((0,0,-.62),T); T.scale = (1.35,)*3
    BL = quader((.40,.84,2.0),(1.95,.03,2.35),mat('blende',(.80,.77,.70),.6),None,.10); kn = quader((.40,.80,.95),(.5,.05,.08),farbe('metall'),None,.02); m.R.knie_an(); W = [(kugel((0,0,0),1,dunst('fetzen',(1,1,1),.35)),i*.17%1,random.Random(i).uniform(-1,1)) for i in range(12)]; bz = D-.95
    def u(t):
        g = e(t,.05,1.15); w = e(t,2.35,D-.4); x = -1.75+1.75*raus(t,.0,1.2)+0*w; ge = t < 1.2 or t > 2.35; x += 1.9*rein(t,2.35,D+.2); dr = pi/2-1.15*e(t,1.05,1.3)*(1-e(t,2.2,2.4)); m.R.ort(x,2.55,.64,dr); m.R.renn(t if ge else 0,1.9,.16,.03); m.R.strähne.rotation_euler = (0,.9+.2*sin(t*40),0); n = .30*max(0,sin((t-1.45)*pi/.45)) if 1.45 < t < 1.90 else 0; m.R.K.rotation_euler = (.05+n,0,0); m.R.w.rotation_euler[1] = .10*sin(t*9)*.4
        if 1.15 < t < 2.3: m.R.arme[1].setze(((.40,0,1.24),(.66,-.10,1.40),(.60+.08*sin(t*14),-.24,1.86)))
        m.A.K.rotation_euler = (-.03+.02*sin(t*3)+.10*n,0,.95-1.0*e(t,2.45,2.65)*(1-e(t,bz-.15,bz))); z = e(t,bz,bz+.28); BL.location = (.40,.84,2.0+2.45*(1-z)); kn.location = (.40,.80,.95+2.45*(1-z)); m.A.arme[1].setze(armmix(((.36,0,1.16),(.60,-.30,1.02),(.50,-.52,1.0)),((.36,0,1.16),(.72,.25,1.55-.35*z),(.98,.55,2.05-.75*z)),e(t,bz-.25,bz-.02)*(1-e(t,D-.25,D))))
        for o,p,b in W: r = (t/.5+p)%1; o.location = (6-12*r,4+3*b,2+1.6*b); o.scale = (1.4,.3,.12)
        q = e(t,0,D); k = m.k; k(mix((-.35,-5.2,2.10),(-.05,-4.1,2.05),q), mix((.0,0,1.92),(.15,0,1.90),q), 34, .03+.015*sin(t*2), .003+stoss(t,bz+.28,.03), t)
    return u
def tritt():
    stadt.licht(); umland(30,True,5,0); F = flieger(); H = 150; F.location = (0,0,H); T = gelenk('T',F); tonne_r((0,0,-.62),T); T.scale = (1.35,)*3; R = ruediger(3,.8); R.w.parent = F; k = Kam(28); D = DA['tritt']; s1 = satz('tritt',1); tk = s1+.62; luftdunst(); DR = [welle_ring() for _ in range(3)]; fz = lambda x: -.42+.093*(abs(x)-1.6); W = [(kugel((0,0,0),1,dunst('fetzen',(1,1,1),.35)),i*.13%1,random.Random(i).uniform(-1,1)) for i in range(16)]; X = -7.4
    def u(t):
        a = e(t,tk-.42,tk-.14); s_ = rein(t,tk-.12,tk); lo = 1-e(t,tk+.5,tk+.8); zi = e(t,.15,.35)*(1-e(t,s1-.35,s1-.1)); w = zi*sin(t*34); R.ort(X+1.32-.10*zi,-.3,fz(X+1.3)+.02,-pi/2); R.beine[1].rotation_euler[0] = .75*a-(.75+1.6)*s_*lo; R.w.rotation_euler[0] = -.16*zi*(1+.3*sin(t*17))+.06*a-.18*s_*lo; R.K.rotation_euler = (.12,0,.35*e(t,s1-.1,s1+.1)*(1-e(t,tk-.3,tk-.1))+.75*e(t,tk+.4,tk+.6)); R.strähne.rotation_euler = (0,-.9+.2*sin(t*40),0)
        gr = [((q.s*.40,0,1.24),(q.s*.52,-.38,1.10),(q.s*.24,-.74,1.0)) for q in R.arme]; fr = [((q.s*.40,0,1.24),(q.s*.72,.05,1.12),(q.s*.92,-.05,1.22+.10*a)) for q in R.arme]; [q.setze(armmix(b,g_,zi)) for q,b,g_ in zip(R.arme,fr,gr)]
        d = max(0,t-tk); T.location = (X-14*d,-.2-4*d,fz(X)+.55+4*d-16*d*d); T.rotation_euler = (2.80+.05*w+3*d,.15+.05*w-11*d,.3); b = math.exp(-d*3)*sin(d*12)*(d > 0); F.rotation_euler = (0,.02*sin(t*2)+.02*w-.14*b,0)
        for i,o in enumerate(DR): druck(o,t,tk+.06*i,(X-1.2*i,-.3,H+fz(X)+.6-.2*i),3.4-.7*i,.42,(0,pi/2,0))
        for o,p,c in W: r = (t/.6+p)%1; o.location = (-8+5*c,-14+30*r,H+2*c+1); o.scale = (.12,1.5,.12)
        q = e(t,tk,tk+.3); k(mix((X+.9,-5.2,H+1.7),(X+2.6,-5.4,H+2.6),q), mix((X+.7,0,H+.95),(X-.9,0,H+.2),q), 27-3*q, -.04+.02*sin(t*2), stoss(t,tk,.22)+.010, t)
    return u
# ---------------------------------------------------------------- 4 Komet, Held, Welle
def erdkugel(R=100):
    """Kugel mit Weltkarte, darüber ein scharfes Stück Europa und Wolken. Rückgabe: Funktion (Länge, Breite, Höhe) -> Ort."""
    ort = lambda l,b,h=0: Vector(((R+h)*cos(math.radians(b))*sin(math.radians(l)),-(R+h)*cos(math.radians(b))*cos(math.radians(l)),(R+h)*sin(math.radians(b))))
    def stueck(l0,l1,b0,b1,nx,ny,h,datei,name):
        v = [tuple(ort(l0+(l1-l0)*i/nx,b0+(b1-b0)*j/ny,h)) for j in range(ny+1) for i in range(nx+1)]; o = netz(v,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],mat(name,(1,1,1),.55)); uv = o.data.uv_layers.new()
        for p in o.data.polygons:
            p.use_smooth = True
            for li in p.loop_indices: q = o.data.loops[li].vertex_index; uv.data[li].uv = ((q%(nx+1))/nx,(q//(nx+1))/ny)
        nt = o.data.materials[0].node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bild(datei); nt.links.new(t.outputs[0],principled(o.data.materials[0]).inputs['Base Color']); return o
    stueck(-180,180,-90,90,180,90,0,'erde_welt.jpg','erdw'); stueck(-20,28,40,66,96,52,.05,'erde_europa.jpg','erde')
    v = kugel((0,0,0),R+.55,planetmat('wolkenh',[(.50,(1,1,1)),(.62,(1,1,1))],2.4,10,1,.1)); m = v.data.materials[0]; nt = m.node_tree; N = next(n for n in nt.nodes if n.type == 'TEX_NOISE'); N.inputs['Scale'].default_value = .075; r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .56; r.color_ramp.elements[1].position = .74; r.color_ramp.elements[1].color = (.8,.8,.8,1); nt.links.new(N.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],principled(m).inputs['Alpha'])
    at = bpy.data.materials.new('atmosphaere'); at.use_nodes = True; nt = at.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); mi = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (.25,.55,1,1); em.inputs[1].default_value = 1.1; lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .22; nt.links.new(lw.outputs['Facing'],mi.inputs[0]); nt.links.new(tr.outputs[0],mi.inputs[1]); nt.links.new(em.outputs[0],mi.inputs[2]); nt.links.new(mi.outputs[0],o_.inputs[0]); kugel((0,0,0),R+2.2,at)
    [setattr(q,'visible_shadow',False) for q in bpy.context.scene.objects if q.type == 'MESH' and q.data.materials and q.data.materials[0].name.startswith(('wolkenh','atmos'))]; return ort
def komet():
    welt((.02,.04,.10),.35,(.002,.004,.012)); sterne(1600,900,4,.7); ort = erdkugel(); so = sonne((0,0,0),5.2,(1,.95,.88),.01); z = ort(3.4,56.2); n = z.normalized(); so.rotation_euler = (-(n+Vector((.75,.1,.35)))).to_track_quat('-Z','Y').to_euler(); D = DA['komet']; ti = D-.62; K = gelenk('Komet'); TT = gelenk('TT',K); tonne_r((0,0,-.62),TT); TT.scale = (2.1,)*3; k = Kam(30); os_ = n.cross(Vector((0,0,1))).normalized()*-1; no = n.cross(os_).normalized(); no = no if no.z > 0 else -no
    A_ = z+n*30+os_*-12+no*9; fl = [(kugel((0,0,0),1,glut(nm,f,s_)),i) for i in range(26) for nm,f,s_ in (((('kg1',(1,.62,.16),3.4),('kg2',(1,.30,.03),2.4),('kg3',(1,.10,.01),1.7))[min(2,i//8)]),)]; EI = [(ring((0,0,0),1,.05,leucht('schaumring',(.85,.95,1),2.2)),q) for q in (0,.10,.22)]; EB = kugel((0,0,0),1,glut('einschlag',(1,.80,.45),26)); qz = n.to_track_quat('Z','Y').to_euler()
    def u(t):
        q = min(1,(t/ti))**1.55; p = A_.lerp(z,q); d = (A_-z).normalized(); s_ = (1-q)*1.0+.10; K.location = p if t < ti else z-n*9; K.scale = (max(.02,s_*1.9),)*3; TT.rotation_euler = (5*t,7*t,t)
        for o,i in fl: r = i/25; o.location = p+d*(2.4*s_*(.2+6.5*r))+Vector((sin(t*60+i*3),cos(t*53+i),sin(t*47+i*2)))*.16*s_; g = s_*(1.75-1.45*r)*(1+.12*sin(t*50+i)); o.scale = (max(.001,g if t < ti else 0),)*3
        f = max(0,t-ti)
        for o,v in EI: r = max(0,f-v); o.location = z+n*.12; o.rotation_euler = qz; o.scale = (max(.001,9.5*r**.7),)*2+(max(.001,.9*(1-r*1.2)),)
        EB.location = z; EB.scale = (max(.001,2.6*math.exp(-((f-.06)/.10)**2) if f else 0),)*3
        zo = e(t,.1,ti+.1); k(mix(z+n*78+os_*-34+no*-6,z+n*30+os_*-7+no*-17,zo), mix(z+n*20+os_*-7,z+n*.5,zo), 32, .05, .06+stoss(t,ti,.5), t)
    return u
def held():
    """Rüdiger fliegt mit der Faust voraus durch die Wolken, dem Komet hinterher, bis ins Wasser."""
    stadt.licht(); w = wasser(); flaeche_(-400,1500,1500,-150,w,.10); rnd = random.Random(12); wk = mat('wolkenkern',(.93,.94,.97),1); du = dunst('wolkenrand',(.95,.96,1.0),.85); G = gelenk('Held'); R = ruediger(3,.8); R.w.parent = G; k = Kam(26); D = DA['held']; WO = [(ballen((0,0,0),rnd.uniform(1.0,2.6),i,14),rnd.uniform(-1,1),rnd.random(),rnd.choice((-1,1))) for i in range(9)]; ST = [(kugel((0,0,0),1,leucht('fahrtwind',(.9,.95,1),1.6)),rnd.uniform(-1,1),rnd.random(),rnd.uniform(-1,1)) for _ in range(40)]; luftdunst(900,(.52,.68,.88),1.0,120); KL = [(kugel((0,0,0),1,glut('kg%d'%(1+i//4),((1,.62,.16),(1,.30,.03),(1,.10,.01))[i//4],(3.4,2.4,1.7)[i//4])),i) for i in range(12)]
    um = [mat('strickflug',PETROL,.85)]; ZI = [netz([(s*.10,.42,.95),(s*.44,.30,.95),(s*.52,.62,.50),(s*.14,.70,.46)],[(0,1,2,3)],um[0],R.w) for s in (-1,1)]
    def u(t):
        G.location = (.15*sin(t*3),0,.12*sin(t*4.3)); G.rotation_euler = (pi/2-.30+.05*sin(t*5),.0,.0); G.rotation_euler = (1.28+.05*sin(t*5),.10*sin(t*2.6),.22); R.w.location = (0,0,-1.0); R.arme[1].setze(((.40,0,1.24),(.44,-.04,1.75),(.30,-.06,2.45))); R.arme[0].setze(((-.40,0,1.24),(-.60,.05,.98),(-.42,-.05,.70))); [setattr(b,'rotation_euler',(.12*sin(t*9+i*2)+.1,0,0)) for i,b in enumerate(R.beine)]; R.K.rotation_euler = (-1.05,0,0); R.strähne.rotation_euler = (1.2+.2*sin(t*40),0,0)
        for o,a,p,s in WO: r = (t/1.25+p)%1; o.location = (s*(4.5+4*abs(a)),-34+70*r,-3+5*a)
        for o,a,p,b in ST: r = (t/.28+p)%1; o.location = (3.6*a+(1.2 if a > 0 else -1.2),-14+26*r,3.0*b); o.scale = (.012,1.3,.012)
        for o,i in KL: r = i/11; o.location = (-1.5-1.6*r+.03*sin(t*50+i),-26+5.0*r,-9.5+5.5*r); o.scale = (.75*(1.2-r)*(1+.12*sin(t*50+i)),)*3
        q = e(t,0,D); w_ = rein(t,D-.35,D); k(mix((-2.4,-5.4,.6),(-1.55,-4.4,.95),q), mix((.0,.2,.25),(.05,-.1,.35),q), 27, .12*sin(t*2.2)-.10, .016+.05*w_, t)
    return u
def _surfer(m, x=0): return m
class See:
    """Meeresoberfläche, die sich je Bild wirklich verformt. hoehe(x, y, t) bekommt numpy-Felder."""
    def __init__(s, hoehe, x=60, y0=-25, y1=170, n=190):
        import numpy as np; s.np = np; u = np.linspace(-1,1,n); X = x*np.sign(u)*abs(u)**1.5; Y = y0+(y1-y0)*np.linspace(0,1,n)**1.35; s.X,s.Y = np.meshgrid(X,Y); s.h = hoehe; w = wasser('see',(.012,.21,.27),.8,.55)
        s.o = netz([(float(a),float(b),0) for a,b in zip(s.X.ravel(),s.Y.ravel())],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)],w); [setattr(q,'use_smooth',True) for q in s.o.data.polygons]; flaeche_(y1-2,1600,1500,-.15,w,.05); [quader((v*(x+399),y0+150,-.35),(800,420,.1),w,None,0) for v in (-1,1)]
    def __call__(s, t): np = s.np; Z = s.h(s.X,s.Y,t); s.o.data.vertices.foreach_set('co',np.stack([s.X,s.Y,Z],-1).ravel().astype('f4')); s.o.data.update(); return lambda x,y: float(s.h(np.array([[float(x)]]),np.array([[float(y)]]),t)[0,0])
def geburt():
    """Der Einschlag drückt das Meer weg, eine Wassersäule steigt auf, und der Ring wächst zur Riesenwelle."""
    import numpy as np; stadt.licht(); D = DA['welle']; s1 = satz('welle',1); M_ = 78.0; RR = lambda t: 3+67*max(0,min(1,t/D))**1.25; HH = lambda t: 1.0+12.5*e(t,.15,D*.95)
    def H(X,Y,t):
        r = np.sqrt(X**2+(Y-M_)**2); d = r-RR(t); h = HH(t); z = np.where(d > 0,np.exp(-(d/(2.2+.30*h))**2),np.exp(-(d/(5+1.1*h))**2))*h*(1+.07*np.sin(X*.35+1)+.05*np.sin(X*.9+t*2)); kr = -4*math.exp(-t*1.6)*np.exp(-(r/5)**2); return z+kr+.16*np.sin(X*.55+t*2.1)*np.cos(Y*.42-t*2.6)+.07*np.sin(X*1.7-t*3+Y)
    SE = See(H); rnd = random.Random(6); gi = mat('gischt',(.86,.93,.97),.55); SA = [(kugel((0,0,0),1,gi),rnd.gauss(0,1),rnd.gauss(0,1),rnd.random(),rnd.uniform(.5,1.7)) for _ in range(110)]; KA = [(kugel((0,0,0),1,gi),rnd.uniform(-1,1),rnd.gauss(0,1),rnd.random(),rnd.uniform(.35,1.1)) for _ in range(230)]; GL = kugel((0,M_,1),1,glut('einschlagglut',(1,.62,.20),18)); RI = [welle_ring() for _ in range(2)]; R = ruediger(3,.6); T = tonne_r((0,0,0)); BO = gelenk('Boje'); ko = zylinder((0,0,.55),.42,1.3,farbe('rot'),BO,(0,0,0),.10); kugel((0,0,1.35),.14,leucht('bojenlicht',(1,.55,.1),12),BO); k = Kam(28); luftdunst(900,(.60,.74,.88),.85,90)
    def u(t):
        h = SE(t)
        for o,a,b,c,g in SA: q = t-.05*abs(a)-.25*c; z = 30*c**.5*q-15*q*q if q > 0 else -9; o.location = (a*(1.3+2.6*max(0,q)),M_+b*(1.3+2*max(0,q)),z); o.scale = (g*(1+.9*max(0,q)),)*3 if z > -2 else (.001,)*3
        for o,a,b,c,g in KA: w = a*.95; r = RR(t)+.9+.5*b-1.2*c; x,y = r*sin(w),M_-r*cos(w); z = h(x,y); k_ = e(t,.5,D*.8)*HH(t)/13.5; o.location = (x,y,z+.15+.25*abs(sin(t*9+c*9))); o.scale = (max(.001,g*k_),)*3
        GL.scale = (max(.001,9*math.exp(-t*5)),)*3
        for i,o in enumerate(RI): o.location = (0,M_,1.5); o.scale = (max(.001,70*max(0,t-.12*i)),)*3
        zx,zy = -.85,3.2; zh = h(zx,zy); R.ort(zx,zy,zh-1.02+.06*sin(t*3),pi-.15+1.5*(1-e(t,.15,.40))*0); R.steh(); R.K.rotation_euler = (-.30*e(t,s1-.3,s1+.3),0,-.9*(e(t,s1+.5,s1+.75)-e(t,s1+1.15,s1+1.4))); [a.setze(((a.s*.40,0,1.24),(a.s*.78,-.12,1.16),(a.s*.95,-.42,1.08+.05*sin(t*5)))) for a in R.arme]; T.location = (.75,3.7,h(.75,3.7)-.28); T.rotation_euler = (.35+.10*sin(t*2.3),.28*sin(t*2.9),.4); BO.location = (3.6,15,h(3.6,15)-.3); BO.rotation_euler = (.18*sin(t*2),.22*sin(t*2.4),0)
        q = e(t,.2,D); k((-.15,-3.4,1.75+.5*q+.5*max(0,zh)), mix((.0,40,6.5),(.0,30,8.5),q), 26, .03*sin(t*2), .05*math.exp(-t*3)+.022*q, t)
    return u
def rauf():
    """Oben auf der Welle: Rüdiger springt aus dem Wasser auf die Tonne, Sultan steht schon da."""
    import numpy as np; stadt.licht(); D = DA['rauf']; s1 = satz('rauf',1); h0 = 12.0
    def H(X,Y,t): d = Y-.4*np.sin(X*.25+t); return np.where(d < 0,np.exp(-(d/4.6)**2),np.exp(-(d/13)**2))*h0*(1+.03*np.sin(X*.5+t*1.3))+.14*np.sin(X*1.1+t*4)*np.cos(Y*.9+t*3)+.25*np.sin(X*.3-t)
    SE = See(H,55,-40,150); rnd = random.Random(7); gi = mat('gischt',(.86,.93,.97),.55); KA = [(kugel((0,0,0),1,gi),rnd.uniform(-20,20),rnd.gauss(0,.6),rnd.random(),rnd.uniform(.06,.24)) for _ in range(420)]; SP = [(kugel((0,0,0),1,gi),rnd.uniform(-1,1),rnd.uniform(.5,1.3),rnd.uniform(-1,1),rnd.uniform(.03,.12)) for _ in range(60)]; SU = gelenk('Surfer'); TO = tonne(); TO.parent = SU; TO.scale = (1.35,)*3; TO.rotation_euler = (pi/2,0,0); TO.location = (0,.95,-.50); R = ruediger(4,.8); S,g,RA,BL = sultan_faehrt(); fl = flaeche((-4,-12,15),(0,-1,13),900,4,(1,.92,.82)); k = Kam(30); ts = .55; luftdunst(900,(.60,.74,.88),.9,90)
    def u(t):
        h = SE(t); ab = rein(t,D-.55,D+.25)
        for o,x,b,c,q in KA: y = b-.5*((t*1.4+c)%1)*2.2; X_ = (x+t*1.5+20)%40-20; o.location = (X_,y,h(X_,y)+.10+.18*abs(sin(t*7+c*9))); o.scale = (q*(1.1-.4*((t*1.4+c)%1)),)*3
        x,y = -.85,-1.25-2.0*ab; z = h(x,y)+.55-.6*ab; sch = .25*math.exp(-max(0,t-ts-.45)*3)*sin(max(0,t-ts-.45)*12)*(t > ts+.45); SU.location = (x,y,z+.12*sin(t*4)); SU.rotation_euler = (-.16-.45*ab,.10*sin(t*2.4)+sch,.16); f = min(1,max(0,(t-ts)/.45)); p = mix((x-1.5,y-.2,z-1.25+.10*sin(t*8)),(x,y+.02,z+.10+.12*sin(t*4)),f); R.ort(p[0],p[1],p[2]+1.35*sin(pi*f),.10); R.steh(); R.w.rotation_euler = (-.5*sin(pi*f),sch*1.3,.10); R.K.rotation_euler = (0,0,.95*e(t,s1-.05,s1+.2)*(1-e(t,D-.4,D-.2))-.30*(1-f)); R.strähne.rotation_euler = (.5+.2*sin(t*30),0,0)
        auf = f*(1-e(t,ts+1.2,ts+1.5)); [a.setze(armmix(((a.s*.40,0,1.24),(a.s*.64,-.02,1.02),(a.s*.46,-.24,.82)),((a.s*.40,0,1.24),(a.s*.76,-.02,1.50),(a.s*.95,-.05,1.72+a.s*.18*sin(t*14))),max(auf,1-f))) for a in R.arme]
        for o,a,b,c,q in SP: r = t-ts-.02; o.location = (x-1.4+a*1.8*r,y-.3+c*1.3*r,z-.5+4.2*b*r-5*r*r) if 0 < r < 1.3 else (0,0,-9); o.scale = (q,)*3
        gx,gy = 1.55,-.55-2.2*ab; g.location = (gx,gy,h(gx,gy)+.10+.10*sin(t*3.4+1)); g.rotation_euler = (-.06-.40*ab,.05*sin(t*2.2),-.16); [setattr(r,'rotation_euler',(-26*t,0,0)) for r in RA]; verschraenkt(S); S.K.rotation_euler = (-.16,0,-.10-.35*e(t,s1+.2,s1+.5)*(1-e(t,D-.5,D-.3)))
        z_ = e(t,s1-.35,s1+.10); k(mix((-1.3,-8.6,h0+.9),(.15,-8.2,h0+1.0),z_)+Vector((0,-1.2*ab,-1.0*ab)) if isinstance(mix((0,0,0),(1,1,1),.5),Vector) else tuple(q+w for q,w in zip(mix((-1.3,-8.6,h0+.9),(.15,-8.2,h0+1.0),z_),(0,-1.2*ab,-1.0*ab))), mix((-1.0,-1,h0+1.15),(.35,-.9,h0+1.35),z_), 31-2*z_, .05*sin(t*2), .010+.05*ab, t)
    return u
def einlauf():
    """Die Riesenwelle bricht in die Innenstadt ein."""
    m = bau(B.welle_); D = DA['einlauf']; G = gelenk('Alles'); eltern(G,[m.W,m.S,m.SG,m.KU]+m.FI); A0 = [(o,o.location.copy(),i) for i,o in enumerate(m.FI)]; S0 = m.S.location.copy(); K0 = m.KU.location.copy(); kr = m.KU.rotation_euler.copy(); th = .95; c = m.c; S_,g_,RA_,BL_ = sultan_faehrt(); g_.parent = G; verschraenkt(S_); S_.K.rotation_euler = (-.16,0,-.10); m.SG.scale = (2.0,1,1)
    def u(t):
        y_ = 30*(1-raus(t,-.5,th)); w2 = rein(t,D-.55,D+.12); G.location = (0,y_-16*w2,.0); m.PA(t,14+y_); b = math.exp(-max(0,t-th)*4)*sin(max(0,t-th)*14)*(t > th); g_.location = (1.45,S0.y-.1,S0.z+.05+.14*sin(t*3.6+1)); g_.rotation_euler = (-.10,.08*sin(t*2.7),-.10); m.S.location = (-1.20+.2*sin(t*2.3),S0.y+.3*b,S0.z+.16*sin(t*4)); m.S.rotation_euler = (-.12+.20*b,-.16+.16*sin(t*2.3+1),.20); m.R.K.rotation_euler = (.12,0,-.28); m.R.w.rotation_euler[1] = .05*sin(t*4); m.W.scale = (1,1,1+.015*sin(t*3)); m.SG.location = (0,0,.12*sin(t*7)); m.KU.location = (K0.x,K0.y,K0.z+.25*sin(t*3)); m.KU.rotation_euler = (kr.x+.10*sin(t*2.7),kr.y,kr.z)
        for o,l,i in A0: q = (t*.8+i*.37)%1; o.location = (l.x+.5*(q-.5),l.y-.9*q,l.z-1+4.2*q*(1-q)); o.rotation_euler = (.1,-1.1+2.2*q,(.2,.4,2.8)[i])
        fl = max(0,t-1.0); m.V_.location = (-.9+1.2*fl,6-1.5*fl,2.6*fl*fl+.8*fl); m.V_.rotation_euler = (0,.3*sin(t*40)*(fl > 0),.4+2.6*e(t,.5,.7)); g = rein(t,.9,2.2); c.location = (1.75+1.2*g,9.4-26*g,.0+.4*abs(sin(t*20))*(t > .9)); c.rotation_euler = (0,0,.12*sin(t*9)*(t > .9))
        k = m.k; k((-.45+.25*e(t,0,D),2.0-.6*e(t,th,D),1.20), mix((.05,14,4.0),(.05,14,5.5),e(t,0,th)), 25, .03+.02*sin(t*2), .02*e(t,.1,th)*(1-e(t,th,th+.15))+.06*w2, t)
    return u
def duell_welle():
    """Kopf an Kopf auf der Welle: Rüdiger auf der Tonne, Sultan ohne Hände und mit verschränkten Armen auf dem Roller."""
    m = bau(B.welle_); S = sultan(1.0); g,RA,BL = roller(); S.w.parent = g; S.w.location = (0,.12,.27); fahrer(S,.05); lenker(S); [setattr(o,'location',(0,300,-50)) for o in (m.KU,m.c)]; D = DA['duell']; s1 = satz('duell',1); S0 = m.S.location.copy(); k = Kam(34); rnd = random.Random(3); SG = netzkopien([(rnd.gauss(0,.8),rnd.gauss(0,.4),rnd.gauss(-.1,.12),q,q,q) for q in [rnd.uniform(.03,.15) for _ in range(420)]],mat('gischt',(.86,.93,.97),.55),(12,7)); FI = [(o,o.location.copy(),i) for i,o in enumerate(m.FI)]
    def u(t):
        a = .55*sin(t*2.0); m.PA(t,14); m.S.location = (-1.35-.2*sin(t*2.6),S0.y-.25*a,S0.z+.16*sin(t*4)); m.S.rotation_euler = (-.12,-.10+.12*sin(t*2.3+1),.12); m.R.K.rotation_euler = (.05,0,1.05*e(t,.35,.6)*(1-e(t,s1+.55,s1+.75))); m.R.w.rotation_euler[1] = .06*sin(t*4); m.SG.location = (-1.4,-.25*a,.12*sin(t*7))
        g.location = (1.45+.15*sin(t*2.2),S0.y-.1+.35*a,S0.z+.05+.14*sin(t*3.6+1)); g.rotation_euler = (-.10,.10+.10*sin(t*2.7),-.10); [setattr(r,'rotation_euler',(-30*t,0,0)) for r in RA]; SG.location = (1.45,S0.y-.1+.35*a,S0.z+.0); vs = e(t,s1-.15,s1+.15); S.K.rotation_euler = (-.16*vs,0,-.55*e(t,.5,.75)*(1-vs)-.10*vs); verschraenkt(S,vs,(((-.36,0,1.46),(-.52,-.22,1.24),(-.30,-.40,1.26)),((.36,0,1.46),(.52,-.22,1.24),(.30,-.40,1.26))))
        for o,l,i in FI: q = (t*.8+i*.37)%1; o.location = (l.x*1.5+.5*(q-.5),l.y-.9*q,l.z-1+4.2*q*(1-q)); o.rotation_euler = (.1,-1.1+2.2*q,(.2,.4,2.8)[i])
        z = e(t,s1-.15,s1+.1); k(mix((-.2,4.6,3.2),(.75,6.8,4.7),z), mix((.05,12.6,4.95),(1.05,12.6,5.30),z), 31+4*z, .05*sin(t*2), .014, t)
    return u
def ankunft():
    """Die Welle rollt durch die Vorstadt, läuft aus und setzt Rüdiger mit der Tonne genau auf seinen Platz."""
    gasse(); m = bau(B.welle_) if False else None; D = DA['ankunft']; th = satz('ankunft')+1.0; G = gelenk('Welle'); rnd = random.Random(4); w = wasser('wellenwand',(.015,.24,.29),.8,.55); gi = mat('gischt',(.86,.93,.97),.55); xs = [-5.2+.4*i for i in range(27)]; pr = [(-9,.02),(-6,.12),(-3.6,.6),(-1.8,1.8),(-.6,3.4),(.4,4.4),(2,4.7),(6,4.2),(14,3.6),(60,3.0)]; pf = [mix(pr[i],pr[i+1],j/5) for i in range(len(pr)-1) for j in range(5)]; n = len(xs); o = netz([(y+.5*sin(x*.5)*(z > .1)+.2*sin(x*1.3+z),x,z*(1+.08*sin(x*.6+1))) for y,z in pf for x in xs],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(pf)-1) for i in range(n-1)],w,G); [setattr(p,'use_smooth',True) for p in o.data.polygons]
    P = []
    for _ in range(3000): x = rnd.uniform(-5.4,5.4); q = rnd.random(); y,z = mix((-7,.1),(.8,4.6),q**.7); r = rnd.uniform(.06,.32)*(1.1-.5*q); P.append((y+.5*sin(x*.5)+rnd.gauss(0,.3),x,z+rnd.gauss(0,.15),r,r,r*.85))
    netzkopien(P,gi,(12,7)).parent = G; WA = quader((0,0,0),(60,9,.02),wasser('pfuetze',(.05,.10,.12),2,.15),None,0)
    SU = gelenk('Surfer'); TK = gelenk('TK',SU); tonne_r((0,0,0),TK); R = ruediger(4,.7); S,g,RA,BL = sultan_faehrt(); tonne_b(.75,-2.5,.05); k = Kam(26); H = handtuch(); FI = [(fisch(None,(0,0,-9),1.0),x,y,a) for x,y,a in ((-3.2,-3.3,.4),(.2,-4.4,2.0),(-2.2,-5.0,-.6))]
    def u(t):
        q = raus(t,-.25,th); G.location = (62*(1-q)**1.15+8.5+4*e(t,th-.5,th+.6),-6.4,-4.6*e(t,th-.75,th+.25)); WA.location = (20*(1-q),-6.6,.02-.20*e(t,th+.4,D)); X = PL[0]+44*(1-raus(t,-.25,th)); an = e(t,th-.40,th-.02); z = .05+3.1*(1-e(t,th-.85,th-.10)); y = -6.2+(PL[1]+6.2)*e(t,th-.6,th-.05); w = math.exp(-max(0,t-th)*7)*sin(max(0,t-th)*26)*(t > th)
        SU.location = (X,y,z); SU.rotation_euler = (0,.0,-1.2*(1-an)); TK.rotation_euler = (pi/2*(1-an)+.12*w,.06*w,0); TK.location = (0,.75*(1-an),-.15*(1-an)); hp = sin(pi*e(t,th-.45,th+.05)); R.ort(X-1.05*an,y+.05,z+(.42*(1-an))+.75*hp,-1.2*(1-an)+.12*an); R.steh(); wi = e(t,th+.15,th+.35); R.K.rotation_euler = (.04,0,.95*e(t,th+.3,th+.5)*(1-e(t,D-1.0,D-.8))); [a.setze(armmix(((a.s*.40,0,1.24),(a.s*.70,-.02,1.20),(a.s*.90,-.10,1.35)),((a.s*.40,0,1.24),(a.s*.60,-.24,1.0),(a.s*.12,-.60+a.s*.06*sin(t*24)*(t < th+1.1),1.04)),wi)) for a in R.arme]
        qs = raus(t,.05,th+.35); xs_ = 1.75+46*(1-qs); g.location = (xs_,-6.8+(4.4)*e(t,th-.3,th+.3),.05+2.6*(1-e(t,th-.6,th+.05))); g.rotation_euler = (0,0,-1.3*(1-e(t,th-.1,th+.35))+.1); [setattr(r,'rotation_euler',(-30*qs,0,0)) for r in RA]; S.K.rotation_euler = (.30*e(t,th+.7,th+.9),0,-.75*e(t,th+.4,th+.6)); 
        f = max(0,t-th+.2); H.location = (PL[0]-1.5-9*f,-3-1*f,1.2+5.5*f+.4*sin(f*9)); H.rotation_euler = (3*f,2*f+.4*sin(f*8),f); H.scale = (1,1,1) if f else (.001,)*3
        for i,(o,x,yy,a) in enumerate(FI): h = abs(sin(t*8+i*1.3)); r = t > th-.2; o.location = (x,yy,.12+.28*h if r else -9); o.rotation_euler = (1.3,.6*sin(t*15+i),a)
        z_ = e(t,th-.6,th+.1); k(mix((-3.4,-10.6,2.0),(-.15,-9.6,1.60),z_), mix((9,-4.6,2.4),(-.05,-2.4,1.18),e(t,th-.9,th)), 24+3*z_, .05*(1-z_), .035*(1-e(t,th-.4,th))+stoss(t,th,.09), t)
    return u
# ---------------------------------------------------------------- 5 Pointe und Vorschau
def altpapier():
    gasse(); D = DA['alt']; s1 = satz('alt',1); T = tonne_r((PL[0],PL[1],.05)); TB = tonne_b(.75,-2.55,.05); R = ruediger(4,.3); R.ort(-2.05,-2.6,.05,.30); R.steh(); S = sultan(1.0); S.ort(1.75,-2.35,.05,-.25); W = muellwagen('ALTPAPIER'); W.rotation_euler[2] = -pi/2; quader((0,-.05,2.86),(1.95,.10,.56),farbe('creme'),W,.03); q = gelenk('Seite',W,(-1.16,3.2,2.2)); quader((0,0,0),(.06,3.9,1.2),farbe('creme'),q,.03); schrift('ALTPAPIER',(-.04,0,0),.72,mat('blau_schrift',(.02,.14,.40),.5),q,(pi/2,0,-pi/2)); q2 = gelenk('Seite2',W,(1.16,3.2,2.2)); quader((0,0,0),(.06,3.9,1.2),farbe('creme'),q2,.03); schrift('ALTPAPIER',(.04,0,0),.72,mat('blau_schrift',(.02,.14,.40),.5),q2,(pi/2,0,pi/2))
    A_ = statist((1,.25,.02),(.42,.38,.34),dick=1.18,hose=(.80,.20,.02)); weste(A_.w,1.18); helm(A_.K); KA = gelenk('Kalender',S.w); quader((0,0,0),(.60,.02,.72),farbe('weiss'),KA,.01); quader((0,-.012,.27),(.60,.02,.16),mat('blau_schrift',(.02,.14,.40),.5),KA,.005); schrift('RÜDIGER',(0,-.026,.27),.115,farbe('weiss'),KA); schrift('PAPIER',(0,-.014,.05),.15,mat('blau_schrift',(.02,.14,.40),.5),KA); AK = gelenk('Aufkleber',KA,(0,-.03,.13)); quader((0,0,-.08),(.56,.012,.17),mat('klebe',(1,.80,.10),.5),AK,.004); schrift('RESTMÜLL',(0,-.009,-.08),.105,mat('dunkel',DUNKEL,.15),AK); [quader((-.22+.11*(i%5),-.012,-.12-.09*(i//5)),(.08,.01,.06),farbe('orange' if i == 7 else 'grau'),KA,0) for i in range(15)]; k = Kam(27); BL_ = [quader((0,0,0),(.21,.29,.006),farbe('weiss'),None,0) for _ in range(9)]; ta = .95; tl = ta+1.35
    def u(t):
        qa = raus(t,-.5,ta); we = rein(t,s1+.3,D+.9); W.location = (3.3+16*(1-qa),-5.6,0); w = math.exp(-max(0,t-ta)*6)*sin(max(0,t-ta)*20)*(t > ta); W.rotation_euler = (0,.012*w,-pi/2)
        gx = e(t,ta-.1,ta+.35); wg = e(t,tl+.25,tl+.6); A_.ort(3.2-2.45*gx+3.5*wg,-4.6+.75*gx-1.0*wg,.02,-pi/2*(1-gx)+pi*gx*(1-wg)+pi*.5*wg*1.0); geh(A_,t,2.2) if gx < 1 or wg > 0 else None
        h = e(t,ta+.35,ta+.7)*(1-e(t,tl,tl+.25)); TB.location = (.75,-2.55-.35*h,.05+1.0*h); TB.rotation_euler = (-1.9*h,0,.05); [a.setze(armmix(((a.s*.42,0,1.16),(a.s*.62,-.10,.95),(a.s*.52,-.22,.75)),((a.s*.42,0,1.16),(a.s*.66,-.34,1.18),(a.s*.38,-.62,1.36+.3*h)),e(t,ta+.2,ta+.4)*(1-e(t,tl,tl+.25)))) for a in A_.arme]
        for i,o in enumerate(BL_): r = max(0,t-ta-.6-.05*i); o.location = (.75+.12*(i%3-1),-3.4-.8*r,1.6+1.2*r-5*r*r) if 0 < r < .7 else (0,0,-9); o.rotation_euler = (5*r+i,3*r,i)
        R.K.rotation_euler = (.0+.42*e(t,tl+.1,tl+.35)*(1-e(t,s1+.6,s1+.8)),0,.75*e(t,ta,ta+.3)*(1-e(t,tl,tl+.2))-.2+1.0*e(t,s1+.7,s1+.95)); R.strähne.rotation_euler = (0,1.2*e(t,tl+.1,tl+.3),0); T.rotation_euler = (0,0,0)
        ka = e(t,s1-.10,s1+.20); hu = sin(t*5)*.02; S.arme[1].setze(armmix(((.36,0,1.46),(.60,-.04,1.2),(.46,-.18,.98)),((.36,0,1.46),(.62,-.24,1.36),(.44,-.58,1.52)),ka)); S.arme[0].setze(((-.36,0,1.46),(-.62,-.02,1.2),(-.36,-.24,1.06))); KA.location = mix((.30,.30,1.0),(.42,-.72,1.80+hu),ka); KA.scale = (max(.001,ka),)*3; KA.rotation_euler = (-.05,.06*sin(t*3),0); tk = s1+1.05; af = max(0,t-tk-.35); AK.rotation_euler = (-1.5*e(t,tk,tk+.35)-4*af,.5*af,.8*af); AK.location = (.10*af,-.03-.9*af,.13+.3*af-4.0*af*af); S.K.rotation_euler = (-.13*ka,0,-.35+.20*ka); z = e(t,s1-.25,s1+.15)
        k(mix((-4.2,-10.6,2.3),(-1.0,-7.3,1.70),z), mix(mix((3.6,-4.2,2.0),(.6,-3.0,1.7),e(t,1.05,1.75)),(.95,-2.4,1.55),z), 21+6*z, .0, .010*(t < ta)+stoss(t,ta,.04)+.003, t)
    return u
def ende(titel='BRÖTCHEN', unter='NOCH 3 MINUTEN', leiter_=False):
    """Vorschau: neuer Zettel. Anderer Bildfilter kommt beim Zusammensetzen."""
    gasse(); R = ruediger(4,.3); R.ort(-1.75,-2.6,.05,.10); R.arme[0].setze(STEH_L); D = DA['ende']; s1 = satz('ende')+1.0 if leiter_ else satz('ende',1); Z = gelenk('Zettel'); quader((0,0,0),(1.0,.02,.74),farbe('weiss'),Z,.01); [schrift(tx,(0,-.016,h),g,m_,Z) for tx,h,g,m_ in ((titel,.13,min(.21,1.45/len(titel)),mat('dunkel',DUNKEL,.15)),(unter,-.15,.125,farbe('rot')))]; from szenen import gisela; k = Kam(30); S,g,RA,BL = sultan_faehrt(); BT = gelenk('Tüte',g,(.62,-.42,1.02)); quader((0,0,0),(.40,.26,.52),mat('tuete',(.62,.42,.22),.9),BT,.03); [kugel((x,0,.30),(.11,.10,.09),mat('broetchen',(.72,.40,.12),.7),BT) for x in (-.09,.09)]
    if leiter_: BT.scale = (.001,)*3
    if leiter_ is True: LE = gelenk('Klauleiter',g,(.42,.1,1.62)); [quader((0,0,z),(.07,3.4,.09),farbe('holz'),LE,.01) for z in (-.22,.22)]; [quader((0,-1.5+.33*i,0),(.05,.06,.40),farbe('holz'),LE,.01) for i in range(10)]
    def u(t):
        h = raus(t,.15,.45); Z.location = mix((-3.6,-4.4,.6),(-1.05,-3.75,1.05),h); Z.rotation_euler = (-.10+.05*sin(t*3),.10-.6*(1-h),.10); R.K.rotation_euler = (.30*e(t,.4,.6)*(1-e(t,s1+.9,s1+1.1)),0,.35*(1-e(t,s1+.9,s1+1.1))); R.arme[1].setze(armmix(STEH_R,((.40,0,1.24),(.62,-.40,1.00),(.42,-.88,.92)),h)); x = 7-14*e(t,s1-.1,s1+1.9); fahrend(S,g,RA,x,-1.75,t,6,-pi/2 if False else 0); g.rotation_euler = (0,0,-pi/2); g.location.z = .05; S.K.rotation_euler = (0,0,.9); lenker(S,.8); q = e(t,0,D); k(mix((-1.5,-8.4,1.65),(-1.35,-7.2,1.60),q), mix((-1.35,-2.5,1.50),(-1.35,-2.5,1.50),q), 30, .02, .003, t)
    return u
BAU = {'start':start,'sultan':auftritt,'platz':platz,'wette':wette,'rad':rad,'knopf':knopf,'stoss':stossen,'lauf':lauf,'blitz':blitz,'ueber':ueberholt,'rampe':rampe,'steckt':steckt,'ham2':ham2,'hoch':hochhaus_,'flug':reihe12,'tritt':tritt,'komet':komet,'held':held,'welle':geburt,'rauf':rauf,'einlauf':einlauf,'duell':duell_welle,'ankunft':ankunft,'alt':altpapier,'ende':ende,'ham3':ham3}
SCHNITTE = [(n,a,b,BAU[n]) for n,a,b in PLAN['schnitt'] if n in BAU]
if __name__ == '__main__': werkzeug.haupt(SCHNITTE)
