"""Folge 1 in Bewegung. Aufruf: python folge_01_film.py <Ausgabe> <Höhe> <Samples> <jedes n-te Bild> <alle|a:b|Liste> [Teil/Teile]
Der Schnittplan kommt aus ton/plan_folge_01.json (siehe film_plan.py)."""
import json
import folge_01_bilder as B
from folge_01_bilder import *
from types import SimpleNamespace as NS
PLAN = json.load(open(pathlib.Path(__file__).parent.parent/'ton/plan_folge_01.json')); DA = {n:b-a for n,a,b in PLAN['schnitt']}; B.FILM = True
def bau(f): return NS(**f())
def satz(n, k=0): a = next(a for m,a,b in PLAN['schnitt'] if m == n); return [q[1] for q in PLAN['saetze'] if q[0] == n][k]-a
def eltern(p, L):
    for o in L: o.parent = p
def ploppt(t, a, h=.18): return max(.001, e(t,a,a+.12)*(1+h*sin(min(1,max(0,(t-a-.05)/.35))*pi*2)*math.exp(-max(0,t-a)*5)))
def ruck(t, zeiten): return sum(raus(t,z,z+.11) for z in zeiten)
SCHULTER = lambda s: (s*.40,0,1.24)
def beine_trab(R, t, f, a=.7): [setattr(b,'rotation_euler',((1 if i else -1)*a*sin(2*pi*f*t),0,0)) for i,b in enumerate(R.beine)]

def start():
    m = bau(B.start); D = DA['start']; z2 = satz('start',2)
    def u(t):
        z = raus(t,0,.75); q = e(t,.9,D); m.k(mix(mix((-3.6,-13.5,3.4),(-2.45,-6.7,1.35),z),(-1.75,-4.6,1.35),q), mix((-1.12,1,1.9),(-1.22,0,1.55),q), 30, .05*(1-z), .004, t)
        m.R.K.rotation_euler = (.03*sin(t*2)-.10*e(t,1.6,1.8)+.10*e(t,2.2,2.4),0,.12+.55*e(t,.8,1.0)-.75*e(t,1.7,1.95)+.35*e(t,z2,z2+.25)); m.R.w.scale = (1,1,1+.008*sin(t*3.3)); m.R.arme[1].setze(armmix(GRIFF,((.40,0,1.24),(.62,-.10,1.12),(.84,-.12,1.24)),.5*abs(sin(t*9))*e(t,2.9,3.1)*(1-e(t,3.6,3.8))))
        f = max(0,t-2.95); m.V_.location = (-.76+.9*f*f,-.31-.8*f,1.235+.05*abs(sin(t*9))*(t < 2.95)+2.6*f+1.4*f*f); m.V_.rotation_euler = (-.5*min(1,f*4),.35*sin(t*42)*(f > 0),-.5+.7*(int(t*2.2)%2)*(f == 0)+1.2*min(1,f*2))
        m.T.rotation_euler = (.02*sin(t*38)*e(t,2.9,3.1)*(1-e(t,3.6,3.8)),0,0)
    return u
def rad():
    m = bau(B.rad); D = DA['rad']; g0 = m.R.w.location.copy(); s1 = satz('rad',1)
    def u(t):
        p = sum(math.exp(-((t-c)/.13)**2) for c in (.18,.62,1.05,1.42)); w = p*sin(t*46); m.A.rotation_euler = (-.10-.05*p,.13+.035*w,.35+.05*w); m.A.location = (-1.05+.012*w,-.45-.03*p,.03+.02*p)
        m.R.w.location = (g0.x+.01*w,g0.y-.10*p,g0.z); m.R.w.rotation_euler = (.10*p,.015*w,.05); m.R.K.rotation_euler = (.42+.10*p-.30*e(t,s1-.1,s1+.1)+.34*e(t,s1+.55,s1+.75),0,.05+.25*e(t,s1-.1,s1+.1)-.45*e(t,s1+.55,s1+.75))
        q = e(t,0,D); m.k(mix((-2.35,-3.3,.42),(-1.98,-2.15,.30),q), mix((-1.0,.1,1.05),(-1.05,.0,.80),q), 24, .05+.02*sin(t*2), .02*p, t)
    return u
def bahn(p, P):
    """Weiche Kurve durch Punkte (Zeit, Ort)."""
    i = max(0,max(k for k in range(len(P)-1) if P[k][0] <= p)); (t0,a),(t1,b) = P[i],P[i+1]; h = t1-t0; u = (p-t0)/h; tan = lambda k: [0]*3 if False else [(P[min(len(P)-1,k+1)][1][j]-P[max(0,k-1)][1][j])/(P[min(len(P)-1,k+1)][0]-P[max(0,k-1)][0]) for j in range(3)]; A, B_ = tan(i),tan(i+1)
    return tuple((2*u**3-3*u*u+1)*a[j]+(u**3-2*u*u+u)*h*A[j]+(3*u*u-2*u**3)*b[j]+(u**3-u*u)*h*B_[j] for j in range(3))
def nahe(name, ort, dreh, n0, kulisse):
    """Nahaufnahme für Rüdigers Satz: drei harte Rucke auf das Gesicht."""
    def f():
        m = kulisse(); a = satz(name); R0 = ruediger(n0,.25); R0.ort(*ort,dreh); knopf_ = name == 'knopf'; R1 = ruediger(n0+1,.25) if knopf_ else R0; R1.ort(*ort,dreh); k = Kam(45,None); x,y,z = ort; c,s_ = cos(dreh),sin(dreh); K = KNOPF_Z[n0]; vor = lambda d,h,q=0: (x+s_*d+c*q,y-c*d+s_*q,z+h)
        def u(t):
            zu = knopf_ and t > .50
            if knopf_: R0.zeige(not zu); R1.zeige(zu)
            for R in (R0,R1):
                R.K.rotation_euler = (.42*(1-e(t,a-.30,a-.05)) if knopf_ else -.62*(1-e(t,a-.32,a-.08)),.02*sin(t*2),.0); R.K.scale = (1,1,1+.030*abs(sin((t-a)*17))*(a < t < a+1.0))
                if knopf_: h = ((.30,-.62,K-.03),(.075,-.60,K+.0)); q = e(t,.15,.48); g = mix(*h,q); w = e(t,.60,.80); R.arme[1].setze(((.40,0,1.24),mix((.72,-.34,.95),(.60,-.06,1.0),w),mix(g,(.60,-.16,.74),w)))
            st = ruck(t,(a,a+.30,a+.62)); ge = z+1.86; m_ = e(t,a-.32,a-.06) if knopf_ else 1
            p0, z0 = vor(1.55,K+.22,-.18), vor(.4,K,.0); p1, z1 = vor(4.3-.72*st,1.92,-.25+.08*st), vor(0,1.72+.04*st); k(mix(p0,p1,m_),mix(z0,z1,m_),42+7*st*m_,.03+.018*st,.012*math.exp(-((t-a)%.31)*14)*(t > a),t)
        return u
    return f
def _gartentor(): B.siedlung(); T = tonne((-.72,-.30,.03)); umland(48,True,7,30); luftdunst(); return T
knopf = nahe('knopf',(-1.72,-.35,.03),.10,0,_gartentor)
def _ende(): m = bau(B.ende); m.R.zeige(False); luftdunst(); return m
def _stadt():
    strasse(); verkehr(); PA = passanten(leute(),GEHER); PA(.2,9); return [klorolle((x,y,0),a,1.0,1.3,i) for i,(x,y,a) in enumerate(((-1.3,10.4,.4),(1.5,9.6,-.5),(-.9,12.5,1.2),(2.2,13,.1)))]
_h2 = nahe('ham2',(.2,8.6,0),0,1,_stadt)
def ham2():
    u0 = _h2(); G = [(o,o.location.copy(),i*.83) for i,o in enumerate([o for o in bpy.context.scene.objects if o.name.startswith('Rolle')])]
    def u(t):
        u0(t)
        for o,l,p in G: o.location = (l.x+.25*sin(t*3+p),l.y,.5+(4.2-2.3*t+p*1.7)%5.0); o.rotation_euler[2] = p+t*1.4
    return u
ham3 = nahe('ham3',(-1.95,-2.2,.05),.45,4,_ende)
def gaerten():
    m = bau(B.gaerten); D = DA['gaerten']; X = m.X; rnd = random.Random(5); y = lambda t: 39.5-9.6*t; w0 = m.F.w.parent; LA = []
    for q in (13.4,18,23,28,34):
        t0 = (39.5-.55-q)/9.6; von, bis = (X-1.0 if q == 13.4 else X-.85), X+.85; n = int((bis-von)/.17)+1
        for i in range(n): LA.append((quader((0,0,0),(.10,.035,.82),farbe('creme'),None,.008),von+.08+i*.17,q,t0,rnd.uniform(-3.2,3.2),rnd.uniform(-7,-2),rnd.uniform(3,7.5),rnd.uniform(-9,9),rnd.uniform(-9,9)))
    tg = (39.5-12.4)/9.6
    def u(t):
        m.L(t,y); Y = y(t)
        for o,x,q,t0,vx,vy,vz,ra,rb in LA: d = max(0,t-t0); zz = .46+vz*d-6.5*d*d; o.location = (x+vx*d,q+vy*d,max(.06,zz)); o.rotation_euler = (ra*min(d,1.1),rb*min(d,1.1),0)
        s_ = e(t,tg-.05,tg+.40); w0.rotation_euler[2] = .25+3.1*s_; m.F.K.rotation_euler[2] = .35-.5*e(t,tg-.7,tg-.1); m.F.arme[1].setze(((.40,0,1.16),(.62,-.22,1.04+.05*sin(t*8)),(.32,-.56,1.14+.10*max(0,sin(t*8)))))
        b = stoss(min((t-q[3]) for q in LA if t >= q[3]) if any(t >= q[3] for q in LA) else 9,0,.07); fr = e(t,tg-.15,tg+.55); yk = max(3.4,Y-6.3)
        m.k(mix((-.35,yk,1.62),(-1.3,4.0,1.45),fr), mix((X-.35,Y+1,1.55),(.15,12,1.35),fr), 27+9*fr, -.05+.09*sin(t*2.3), .014+b, t)
    return u
def blitz():
    m = bau(B.blitz); D = DA['blitz']; tf = satz('blitz')+.62; y = lambda t: 9.6+12.5*(tf-t)
    def u(t):
        m.L(t,y); Y = y(t); m.PA(t,Y); m.L.R.K.rotation_euler[2] += -.30*e(t,tf-.5,tf-.2); w = sin(t*9); m.F.arme[1].setze(((.40,0,1.16),(.66,-.06,1.32),(.62+.16*w,-.20,1.74-.05*abs(w)))); m.F.K.rotation_euler[2] = .25+.35*e(t,tf-.9,tf-.3)-1.2*e(t,tf+.05,tf+.4)
        q = e(t,0,tf); yk = min(Y-7.2,1000); m.k(mix((-.9,yk,1.30),(-1.35,2.7,1.15),e(t,tf-.9,tf-.1)), mix((.2,Y,1.70),(-.45,11,2.0),e(t,tf-.9,tf-.1)), 27, .04*sin(t*2.6), .016*(t < tf), t)
    return u
def pause():
    m = bau(B.pause); D = DA['pause']; s1 = satz('pause',1); a0 = m.A_; ba = a0.K.children[-1]; br = [c for c in a0.w.children if c.name.startswith('Brot')][0]; y = lambda t: 9+15*(s1-.15-t)
    def u(t):
        m.PA(t,30); m.L(t,y); c = sin(t*11); ba.scale = (.13*(1+.22*c),.11*(1+.15*c),.12*(1+.22*c)); a0.K.rotation_euler = (.05+.025*c,0,.50+.35*e(t,s1-.1,s1+.15)*(1-e(t,s1+.75,s1+.95))-1.15*e(t,s1+.0,s1+.2)*(1-e(t,s1+.75,s1+.95))); f = e(t,D-.42,D-.18)
        m.K.rotation_euler = (.10+.42*f+.05*sin(max(0,t-D+.2)*40)*f,.16+.02*sin(t*1.5),-.10); m.V_.rotation_euler[2] = .5-2.0*e(t,s1-.35,s1-.2); g = max(0,t-s1+.12); m.V_.location = (-.35+.7*g,6.6-.6*g,3.2*g*g+1.0*g); m.V_.rotation_euler[1] = .3*sin(t*40)*(g > 0)
        q = e(t,0,D); m.k(mix((-.05,1.9,1.45),(.35,3.1,1.45),q), mix((.35,8,1.95),(.62,8,1.85),q), 30, .02, stoss(t,s1-.1,.05), t)
    return u
def schanze():
    m = bau(B.schanze); D = DA['schanze']; s1 = satz('schanze',1); TA = [([c for c in F.w.children if c.name.startswith('Tafel')][0]) for F in m.D]; Z0 = [t_.location.z for t_ in TA]; an = (s1-.55,s1-.35,s1+.10)
    def u(t):
        p = min(1,t/(D*.97)); m.E_.location = bahn(p,((0,(7.5,56,16.5)),(.30,(4.2,31,13.5)),(.56,(.75,12.2,6.1)),(.80,(.10,8.6,5.5)),(1,(-1.6,-4.5,6.2)))); q = p; m.E_.rotation_euler = (.10+.07*sin(t*4),.10*sin(t*2.7),-.28+.2*sin(t*1.7)); beine_trab(m.R,t,2.6,.45); m.R.strähne.rotation_euler = (.8+.25*sin(t*31),0,0)
        for i,(F,T_,z) in enumerate(zip(m.D,TA,Z0)):
            F.K.rotation_euler = (-.38*e(t,0,.3)+.30*e(t,an[i]-.2,an[i]),.0,.22-.10*i+(-.35*q)); h = ploppt(t,an[i],.10); T_.location.z = z-1.5*(1-min(1.06,h))
        w = e(t,s1,s1+.15)*sin(t*16); m.D[2].arme[1].setze(((.38,0,1.16),(.62,.05,1.45),(.74+.10*w,.15,1.86+.06*w)))
        m.kamera_((-.95+.35*e(t,0,D),.6-.5*e(t,0,D),1.35), mix((1.6,8.0,5.0),(.15,8,3.85),e(t,.2,s1-.3)), 25+3*e(t,s1-.4,s1+.2), .03+.03*sin(t*1.8), .005, t)
    return u
def wolke():
    m = bau(B.wolke); D = DA['wolke']; KL = [(o,o.location.copy(),i*1.7,1.0+(i*37%10)/14) for i,o in enumerate(m.KL)]; T0 = m.T.location.copy(); r0 = m.T.rotation_euler.copy(); s1 = satz('wolke',1)
    def u(t):
        f = min(1,t/.38); wk = math.exp(-max(0,t-.38)*5)*sin(max(0,t-.38)*22); m.T.location = (T0.x+2.5*(1-f),T0.y-1.5*(1-f),T0.z+9*(1-f)**1.2-.25*wk); m.T.rotation_euler = (r0.x+3*(1-f)+.10*wk,r0.y+.05*wk,r0.z); m.g.scale = (1.35*(1+.07*wk),1.35*(1+.07*wk),1.35*(1-.14*wk)); m.PA(t,60)
        d = max(0,t-.75); fa = e(t,.75,1.2)
        for o,l,p,v in KL: fall = 3.0*v*(t-.85)-.45*(p/1.7%9); z = 27.2-(fall%10.5) if fall > 0 else -60; o.location = (l.x+.30*sin(t*2.2+p),l.y+.2*sin(t*1.7+p),z); o.rotation_euler = (.12*sin(t*3+p),.10*sin(t*2.4+p),p+.9*t*(1 if v > 1.3 else -1))
        q = e(t,s1-.4,D); m.k(mix((-1.5,-5.0,32.6),(.2,-2.4,33.4),q), mix((.40,6.2,28.4),(.25,7.0,24.6),q), 27, .04+.03*sin(t), stoss(t,.38,.10)+.004, t)
    return u
def leiterbild():
    m = bau(B.leiterbild); D = DA['leiter']; m.L.rotation_euler = (0,0,0); auf = .95
    def u(t):
        m.PA(t,9); h = min(1,.012+.05*int(min(t,.5)/.125)*.25+.98*rein(t,.45,auf)); m.L.scale = (1,1,max(.012,h)); c = max(0,t-auf-.10); z = .02+1.15*c+1.35*c*c; m.R.ort(.45,8.62,z,pi); f = 3.0; s_ = sin(2*pi*f*c); beine_trab(m.R,c,f,.55*(c > 0)); up = e(t,auf-.6,auf)
        m.R.arme[0].setze(((-.40,0,1.24),(-.58,-.24,1.36),(-.28,-.52,1.56+.24*s_))); m.R.arme[1].setze(((.40,0,1.24),(.60,-.24,1.30),(.28,-.52,1.56-.24*s_))); m.R.w.rotation_euler[1] = .05*s_; m.R.K.rotation_euler = (-.45*up+.45*e(t,auf,auf+.2),0,-1.15*e(t,auf+.45,auf+.7)*(1-e(t,D-.7,D-.45)))
        zz = mix((.35,9.0,1.7),(.40,9.0,6.4),e(t,.45,auf)); q = e(t,auf+.1,D); m.k(mix((-.55,3.4,1.0),(-.15,2.6,.70),q), mix(zz,(.45,9.0,max(5.4,z+3.6)),q), 23, .02+.03*sin(t*1.3), stoss(t,auf,.10)+.004, t)
    return u
def flugzeug():
    m = bau(B.flugzeug); D = DA['flug']; s1 = satz('flug',1); g = m.F.w.parent
    def u(t):
        an = raus(t,.10,.75); weg_ = rein(t,s1+.55,D+.1); z = -2.7+3.32*an+3.8*weg_; kl = 1 if (t < .8 or t > s1+.5) else 0; m.R.ort(-.02,2.35,z,pi/2-.25); s_ = sin(t*20)*kl; [q.setze(((q.s*.40,0,1.24),(q.s*.50,-.30,1.42),(q.s*.22,-.60,1.62+.20*q.s*(s_ if kl else 1)))) for q in m.R.arme]; beine_trab(m.R,t,3.2,.5*kl)
        n = .30*max(0,sin((t-1.25)*pi/.35)) if 1.25 < t < 1.60 else 0; m.R.K.rotation_euler = (.16+n,0,-1.05*e(t,.75,.95)*(1-e(t,s1+.4,s1+.6)))
        d = e(t,s1-.55,s1-.10); g.rotation_euler[2] = pi*2-.35-(pi+.20)*d; na = e(t,s1+.25,D-.1); wa = .10*sin(t*13)*(t > s1); g.location = (1.02-.42*na+wa*.4,3.35-1.30*na,.74); g.rotation_euler[1] = .05*wa/.1*.5; w = sin(t*10); m.F.arme[1].setze(((.40,0,1.16),(.66,-.06,1.32),(.62+.12*w,-.20,1.74)))
        m.GW.scale = (ploppt(t,1.05,.35),)*3; m.A.K.rotation_euler = (-.03+.04*sin(t*3),0,.95-.55*e(t,1.0,1.2)*(1-e(t,1.6,1.8))+.0); m.GA.rotation_euler = (0,.06*sin(t*9),0)
        q = e(t,s1-.1,D); m.k(mix((-.35,-5.2,2.10),(.18,-3.5,2.02),q), mix((-.05,0,1.92),(.42,0,1.88),q), 36, .03+.015*sin(t*2), .003+stoss(t,s1+.3,.0), t)
    return u
def tritt():
    m = bau(B.wolke); D = DA['tritt']; [setattr(o,'location',(0,0,-300)) for o in m.KL]; R = ruediger(3,.5); L = leiter(160); L.location = (-1.95,4.9,-8); L.rotation_euler = (0,0,-pi/2); T0 = m.T.location.copy(); r0 = m.T.rotation_euler.copy(); tk = satz('tritt')+.55
    def u(t):
        a = e(t,tk-.42,tk-.14); s_ = rein(t,tk-.12,tk); z = raus(t,tk,tk+.12)*(1-e(t,tk+.35,tk+.6)); R.ort(-1.35,4.75,29.35,pi/2); R.beine[1].rotation_euler[0] = .75*a-(.75+1.55)*max(s_,0)*(1-e(t,tk+.4,tk+.65)); R.w.rotation_euler[0] = .06*a-.16*s_*(1-e(t,tk+.4,tk+.65)); R.K.rotation_euler = (.12,0,-.75*(1-e(t,.1,.3))-.95*e(t,tk+.28,tk+.45)); [q.setze(((q.s*.40,0,1.24),(q.s*.72,.05,1.12),(q.s*.92,-.05,1.22+.10*a))) for q in R.arme]
        d = max(0,t-tk); m.T.location = (T0.x+7.0*d,T0.y-2.6*d,T0.z+2.2*d-9*d*d); m.T.rotation_euler = (r0.x+3*d,r0.y+9*d,r0.z+2*d); m.g.scale = (1.35,1.35,1.35*(1-.10*math.exp(-d*6)*sin(d*20)))
        m.k(mix((.1,-2.2,31.4),(.45,-1.7,31.2),e(t,0,D)), mix((-.40,5,30.45),(.10,5,30.35),e(t,tk,tk+.25)), 33, -.04, stoss(t,tk,.12)+.003, t)
    return u
def nordsee():
    m = bau(B.nordsee); D = DA['nordsee']; W = gelenk('Alles'); c = (m.cx,m.cy); KB = gelenk('Krone',W,(c[0],c[1],0)); ti = .50; tw = D-1.05
    for o in (m.KR,m.SP): o.parent = KB; o.location = (-c[0],-c[1],0)
    RO = [(1.0,-1.2,.5),(.6,2.2,-.3),(1.2,.4,2.2),(.9,-.8,1.0)]; T0 = m.T.location.copy(); FI = [(o,o.location.copy()) for o in m.FI]; K0 = m.KU.location.copy(); kr = m.KU.rotation_euler.copy(); MO = [(o,o.location.copy(),o.rotation_euler[2]) for o in m.MO]; eltern(W,[m.KU]+m.FI); gl = glut('kometglut',(1,.38,.06),14); FL = [(kugel((0,0,0),1,gl),i) for i in range(16)]; quader((0,400,-2.6),(3000,790,.2),m.sa,None,0)
    NA = [(fisch(None,(0,0,-9),1.3),x,y_,p) for x,y_,p in ((-1.6,10.6,0),(.6,12.5,1.2),(2.6,11.4,2.3),(-3.5,14,3.0))]
    def u(t):
        q = min(1,t/ti); an = raus(t,ti,ti+.75); f = max(0,t-ti); g = rein(t,tw,D+.05); KB.scale = (.30+.70*an+.02*sin(t*5),)*2+(max(.004,an*(1+.02*sin(t*7))),); W.location = (70*g,40*g,26*g+4*e(t,tw-.3,D)); W.rotation_euler = (0,.22*g,0)
        B0 = (c[0]+7*(1-q),c[1]-4,33*(1-q)); m.T.location = B0 if t < ti else (c[0]-.6,c[1]-12.2,2+18.5*an+(-3*max(0,f-.8)**2)); m.T.rotation_euler = (pi-.5+6*t,.45+3*t,.3); m.T.parent = None
        if g > 0: m.T.location = (m.T.location.x+70*g,m.T.location.y+40*g,m.T.location.z+26*g)
        for o,i in FL: r_ = .5+i*.55; o.location = (B0[0]+7*r_*.115,B0[1],B0[2]+33*r_*.05+.1*sin(t*60+i)); o.scale = ((1.7-.09*i)*(1+.15*sin(t*50+i*2)) if t < ti else .001,)*3
        for i,(o,l) in enumerate(FI): h = raus(t,ti+.05*i,ti+.9); o.location = (c[0]+(l.x-c[0])*h,l.y+6*(1-h),l.z*h-3*(1-h)); o.rotation_euler = (.2,RO[i][1]*(1+t*2),RO[i][2])
        h = raus(t,ti+.05,ti+.8); m.KU.location = (K0.x,K0.y+3*(1-h),.6+(K0.z-.6)*h); m.KU.rotation_euler = (kr.x*h+.1*sin(t*5),kr.y*h,kr.z)
        for i,(o,l,a) in enumerate(MO): o.location = (l.x+(1 if i else -1)*3.4*f,l.y-1.0*f,l.z+.12*sin(t*9+i)+1.8*f); o.rotation_euler = (0,.35*sin(t*22+i),a)
        m.ME.location.z = .04*sin(t*2)-3.4*e(t,tw-.05,tw+.45); m.BR.location = (0,.25*sin(t*1.6)-1.0*e(t,ti,ti+.4)+30*g,-1.5*e(t,tw,tw+.4))
        for o,x,y_,p in NA: s_ = max(0,t-tw-.35); o.location = (x,y_,-2.35+.35*abs(sin(t*9+p)) if s_ else -30); o.rotation_euler = (1.3,.5*sin(t*18+p),p)
        m.An.K.rotation_euler = (-.05-.42*raus(t,ti,ti+.4)+.35*e(t,tw+.2,tw+.45),0,-.8*e(t,tw,tw+.3)*(1-e(t,tw+.5,tw+.75)))
        m.k(mix((.25,-1.9,1.55),(.25,-1.2,1.55),e(t,0,D)), mix((.35,12,5.6),(.35,12,6.1),an) if t < tw else mix((.35,12,6.1),(.35,12,3.4),e(t,tw+.1,D-.2)), 24, .03, stoss(t,ti,.32)+.006, t)
    return u
def russland():
    m = bau(B.russland); D = DA['russland']; bk = [c for c in m.BA_.children if c.name.startswith('BK')][0]; ei = [c for c in m.BA_.children if c.name.startswith('Eis')][0]; e0 = ei.location.copy(); K0 = m.KU.location.copy(); s2 = satz('russland',2); ts = .55; M0 = m.MO.location.copy()
    def u(t):
        h = raus(t,ts-.22,ts); wk = math.exp(-max(0,t-ts)*6)*sin(max(0,t-ts)*28)*(t > ts); m.SC.location = (.22,1.30,2.4*(1-h)); m.SC.rotation_euler = (0,.07*wk,.02*wk); hh = 2.4*(1-h); m.F.arme[1].setze(((.42,0,1.16),(.72,-.18,1.02+.5*min(1,hh)),(.66,-.42,1.12+.6*min(1,hh))))
        zi = .012*sin(t*55); m.F.w.rotation_euler[1] = zi; m.F.K.rotation_euler = (.06*e(t,ts,ts+.1)*(1-e(t,ts+.2,ts+.4)),zi*2,-.0+.75*e(t,1.5,1.75)*(1-e(t,s2-.6,s2-.35)))
        l_ = e((t-.3)%1.5,.0,.35)*(1-e((t-.3)%1.5,.75,1.05)); ei.location = mix(tuple(e0),(.10,-.72,1.18),l_*(t < s2)); bk.rotation_euler = (.10*l_+.05*sin(t*22)*l_-.12*e(t,s2,s2+.15),0,-.15+.0*t-.25*e(t,s2,s2+.2)); 
        m.KU.location = (K0.x+.9*t,K0.y,K0.z+.12*sin(t*2.4)); m.KU.rotation_euler = (.05*sin(t*1.9),.07*sin(t*2.4+1),.9); m.ME.location = (.4*sin(t),-.25+.22*sin(t*1.8),.035*sin(t*1.8)); m.SF.location = (.5*sin(t*.8)-.3*t,-.2*t,-1.0*t); m.MO.location = (M0.x+1.1*t-1.5,M0.y,M0.z+.15*sin(t*5)); m.MO.rotation_euler = (0,.28*sin(t*17),1.4)
        q = e(t,.2,D); r_ = e(t,s2-.25,s2+.15); m.k(mix(mix((-.30,-4.3,2.50),(.05,-3.3,2.25),q),(.75,-2.7,2.15),r_), mix((.15,5,2.05),(1.55,4.2,1.75),r_), 26+7*r_, -.02, stoss(t,ts,.05)+.003, t)
    return u
def welle_():
    m = bau(B.welle_); D = DA['welle']; G = gelenk('Alles'); eltern(G,[m.W,m.S,m.SG,m.KU]+m.FI); A0 = [(o,o.location.copy(),i) for i,o in enumerate(m.FI)]; S0 = m.S.location.copy(); K0 = m.KU.location.copy(); kr = m.KU.rotation_euler.copy(); s1 = satz('welle',1); th = s1-.15; c = m.c
    def u(t):
        y_ = 34*(1-raus(t,0,th)); w2 = rein(t,s1+.95,D+.12); G.location = (0,y_-19.5*w2,.0); m.PA(t,14+y_); b = math.exp(-max(0,t-th)*4)*sin(max(0,t-th)*14)*(t > th)
        m.S.location = (.05+.55*sin(t*2.3)*(1-e(t,th-.4,th)),S0.y+.3*b,S0.z+.16*sin(t*4)); m.S.rotation_euler = (-.12+.20*b,-.16+.16*sin(t*2.3+1),.20); m.R.K.rotation_euler = (.12,0,-.28+1.05*e(t,th-.1,th+.12)*(1-e(t,s1+.75,s1+.95))); m.R.w.rotation_euler[1] = .05*sin(t*4)
        m.W.scale = (1,1,1+.015*sin(t*3)); m.SG.location = (0,0,.12*sin(t*7)); m.KU.location = (K0.x,K0.y,K0.z+.25*sin(t*3)); m.KU.rotation_euler = (kr.x+.10*sin(t*2.7),kr.y,kr.z)
        for o,l,i in A0: q = (t*.8+i*.37)%1; o.location = (l.x+.5*(q-.5),l.y-.9*q,l.z-1+4.2*q*(1-q)); o.rotation_euler = (.1,-1.1+2.2*q,(.2,.4,2.8)[i])
        v = e(t,th+.05,s1+1.0); c.location = (1.75-4.9*v,9.4-7.0*v**1.3,0); c.rotation_euler[2] = -.75*sin(min(1,v*1.2)*pi)**.8 if 0 < v < 1 else 0; fl = max(0,t-1.0); m.V_.location = (-.9+1.2*fl,6-1.5*fl,2.6*fl*fl+.8*fl); m.V_.rotation_euler = (0,.3*sin(t*40)*(fl > 0),.4+2.6*e(t,.5,.7))
        m.k((-.45+.25*e(t,0,D),2.0-.6*e(t,th,D),1.20), mix((.05,14,4.0),(.05,14,5.5),e(t,0,th)), 25, .03+.02*sin(t*2), .02*e(t,.1,th)*(1-e(t,th,th+.15))+.06*w2, t)
    return u
def wal():
    m = bau(B.wal); D = DA['wal']; s1, s2 = satz('wal',1), satz('wal',2); MI = [(o,o.location.copy(),o.scale.copy(),i) for i,o in enumerate(m.MI)]; tb = s1-.35
    def u(t):
        p = (tb < t < s2-.05); z = .02*sin(t*60)*p; m.wl.scale = (1.30*(1+.012*sin(t*3)+z),1.30,1.30*(1+.02*sin(t*3)-z)); q = (t*1.15)%1.6; m.SP.scale = (1,1,1); a = e(q,0,.18)*(1-e(q,.75,1.1)); m.SP.location = (.35*(1-max(.02,a)),3.6*(1-max(.02,a)),3.30*(1-max(.02,a))); m.SP.scale = (max(.02,a),)*3
        for o,l,s_,i in MI: r_ = raus(t,tb+.03*i,tb+.9+.03*i); o.location = (l.x,l.y-.5*r_,l.z*r_+.12*sin(t*2+i)); o.scale = tuple(max(.001,v*r_*(1+.10*sin(t*3+i))) for v in s_)
        m.G_.K.rotation_euler = (.05,0,.75*(1-e(t,s1+.05,s1+.3))-.55*e(t,s1+.05,s1+.3)); m.G_.w.scale = (.9,.9,.9*(1+.006*sin(t*4))); z_ = e(t,s2-.25,s2+.05); m.R.arme[1].setze(armmix(((.40,0,1.24),(.60,-.06,1.0),(.60,-.16,.74)),((.40,0,1.24),(.72,.18,1.20),(.98,.42,1.38)),z_*(1+.08*sin(max(0,t-s2)*18)*math.exp(-max(0,t-s2)*5)))); m.R.K.rotation_euler = (.02,0,.10+.55*e(t,s1+.45,s1+.7)*(1-e(t,s2+.4,s2+.65)))
        for i,(o,a_) in enumerate(m.FI): h = abs(sin(t*7+i*1.3)); o.location.z = .14+.22*h*(1-e(t,D*.6,D)); o.rotation_euler = (1.3,.6*sin(t*14+i),a_)
        q = e(t,0,.9); m.k(mix((-.45,-12.0,3.4),(-.45,-9.6+.8*e(t,.9,D),2.30),q), (-.15,1,2.12), 28, .02, .012*p+.003, t)
    return u
def altpapier():
    m = bau(B.altpapier); D = DA['altpapier']; s1 = satz('altpapier'); ta = s1+.05
    def u(t):
        q = raus(t,-.35,ta); st = math.exp(-max(0,t-ta)*6)*sin(max(0,t-ta)*20)*(t > ta); m.W.location = (2.2+15*(1-q)-.10*st,-5.4,0); m.W.rotation_euler = (.0,.012*st,-pi/2); w = sin(t*9)*(t < ta); g = e(t,s1+.55,s1+.75); k_ = .35*sin((t-s1-.6)*15)*g
        m.A_.K.rotation_euler = (0,0,.35+k_); m.A_.arme[0].setze(((-.42,0,1.16),(-.72,-.14,1.06+.10*w),(-.74,-.36,1.40+.22*w-.35*g))); m.A_.arme[1].setze(((.42,0,1.16),(.72,-.14,1.06+.10*w),(.74,-.36,1.40+.22*w-.35*g)))
        m.R.K.rotation_euler = (.03+.22*e(t,s1+1.15,s1+1.35),0,-.45+1.30*(1-e(t,.75,1.0))*e(t,.0,.15)*0-1.15*e(t,.10,.35)*(1-e(t,s1+.75,s1+1.0))); m.k(mix((-6.7,-4.9,1.85),(-5.6,-4.6,1.70),e(t,0,D)), (1.5,-4.35,1.72), 25, .02+.01*sin(t*2), .012*(t < ta)+stoss(t,ta,.05), t)
    return u
def ende():
    m = bau(B.ende); D = DA['ende']; s1 = satz('ende',1); s2 = satz('ende',2); G = gelenk('Zieh'); g0 = m.F.w.location.copy(); Z = m.q; z0 = Z.location.copy()
    def u(t):
        p = ploppt(t,.12,.10); m.F.w.location = (g0.x,g0.y,g0.z-2.6*(1-min(1.05,p))); ac = e(t,s1-.75,s1-.55)*(1-e(t,s1-.10,s1+.10)); m.F.arme[1].setze(((.40,0,1.16+.06*ac),(.70,-.10,1.20),(.86,-.25,1.30+.30*ac))); m.F.K.rotation_euler = (.05,.10*ac,-.45+.12*sin(t*2)); m.F.w.scale = (.98,.98,.98*(1+.02*ac)); m.t.location.z = 1.12+.015*sin(t*6)
        h = e(t,s1-.10,s1+.20); m.R.arme[1].setze(armmix(((.40,0,1.24),(.60,-.06,1.0),(.60,-.16,.74)),((.40,0,1.24),(.66,-.22,1.04),(.40,-.62,1.22)),h)); Z.location = mix((.55,-.25,.52),tuple(z0),h); m.R.K.rotation_euler = (.10*(1-e(t,s2,s2+.25))+.10*h*(1-e(t,s2,s2+.25)),0,.95*(1-h)*e(t,.35,.55)+.25*h-.70*e(t,s2,s2+.25))
        q = e(t,0,D); zi = .012*e(t,s2,s2+.5); m.k(mix((-1.0,-7.6,1.60),(-1.15,-6.3,1.62),q), mix((-.85,1,1.62),(-1.0,0,1.60),q), 28, .02, zi+.002, t)
    return u
BAU = {'start':start,'rad':rad,'knopf':knopf,'gaerten':gaerten,'blitz':blitz,'pause':pause,'schanze':schanze,'wolke':wolke,'ham2':ham2,'leiter':leiterbild,'flug':flugzeug,'tritt':tritt,'nordsee':nordsee,'russland':russland,'welle':welle_,'wal':wal,'altpapier':altpapier,'ende':ende,'ham3':ham3}
SCHNITTE = [(n,a,b,BAU[n]) for n,a,b in PLAN['schnitt']]
if __name__ == '__main__': werkzeug.haupt(SCHNITTE)
