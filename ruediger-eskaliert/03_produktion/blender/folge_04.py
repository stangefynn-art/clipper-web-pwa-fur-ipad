"""Folge 4: Rüdiger mäht den Rasen. Aufruf wie folge_01.py."""
from szenen import *
def halme(x0, x1, y0, y1, n, h=.5, m=None, e=None, seed=1, z=0):
    """Gras als ein Netz aus Dreiecken."""
    random.seed(seed); v, f = [], []
    for i in range(n): x, y, w, l = random.uniform(x0,x1), random.uniform(y0,y1), random.uniform(0,pi), h*random.uniform(.6,1.2); b = .03+.02*h; q = len(v); v += [(x-b*cos(w),y-b*sin(w),z),(x+b*cos(w),y+b*sin(w),z),(x+random.uniform(-.25,.25)*l,y+random.uniform(-.25,.25)*l,z+l)]; f.append((q,q+1,q+2))
    return netz(v,f,m or mat('halm',(.16,.40,.05),.8),e)
def maeher(dues=False):
    """Rasenmäher, fährt nach -y, Griff bei y=+1.0, z=1.05."""
    g = gelenk('Maeher'); r = mat('knopf',ORANGE,.22); d = mat('griff',(.05,.05,.06),.3); c = mat('chrom',(.5,.5,.52),.2); quader((0,0,.34),(.92,1.0,.30),r,g,.10); zylinder((0,-.05,.60),.26,.28,mat('motor',(.16,.17,.20),.4),g,bevel=.04); zylinder((0,-.05,.77),.14,.08,c,g); Ra = []
    for sx in (-1,1):
        for y in (-.38,.38): Ra.append(zylinder((sx*.50,y,.19),.19,.12,d,g,(0,pi/2,0),.02)); zylinder((sx*.565,y,.19),.09,.02,mat('schild',CREME,.6),g,(0,pi/2,0))
    [schlauch([(s*.34,.42,.42),(s*.33,.75,.80),(s*.30,1.02,1.08)],.028,c,g) for s in (-1,1)]; schlauch([(-.31,1.02,1.08),(0,1.06,1.10),(.31,1.02,1.08)],.036,d,g); F = []
    if dues:
        for i,(x,z) in enumerate(((-.32,.62),(.32,.62),(-.32,.95),(.32,.95))): zylinder((x,.42,z),.12,.55,mat('duese',(.35,.38,.42),.25),g,(pi/2,0,0),.02); zylinder((x,.10,z),.14,.10,mat('kittel',AUBERGINE,.8),g,(pi/2,0,0),.02); F.append(flammen(g,(x,.75,z),(0,1,.05),10,1.3,.10,.11))
    return g, Ra, lambda t, an=1: [f(t+i*.13,an) for i,f in enumerate(F)]
def griffarme(R, dy=-.62, z=1.08, zug=0): [a.setze(((a.s*.40,0,1.24),(a.s*.58,-.22-zug*.2,1.10),(a.s*.30,dy,z))) for a in R.arme]
def fliegt(R, t):
    """Rüdiger hängt waagerecht am Mäher, der ihn zieht."""
    R.w.rotation_euler = (1.05+.05*sin(t*9),.06*sin(t*7),0); [b.__setattr__('rotation_euler',(-.35+.35*sin(t*11+i*2),0,.15*sin(t*8+i))) for i,b in enumerate(R.beine)]; [a.setze(((a.s*.40,0,1.24),(a.s*.46,-.10,1.62),(a.s*.26,-.12,2.02))) for a in R.arme]; R.K.rotation_euler = (-.85,0,.06*sin(t*13)); R.strähne.rotation_euler = (.6*sin(t*25),0,0)
def grashaufen(m=None): return halme(-1.0,1.6,-.2,.75,900,.42,m)
def nickt():
    vorgarten(); licht_tag(); grashaufen(); g, Ra, _ = maeher(); g.location = (.75,-.75,.05); g.rotation_euler[2] = -.55; R = ruediger(0,.15); se = mat('seil',CREME,.7); S = schlauch([(0,0,0),(.1,.1,.1),(.2,.2,.2)],.012,se); k = Kam(35)
    def u(t):
        R.ort(-.35,-.15,.04,.45); R.steh(); R.K.rotation_euler = (.42*(e(t,.4,.6)-e(t,.85,1.05)),0,.25); z = max(raus(t,1.5,1.62)-e(t,1.7,1.9), raus(t,2.05,2.17)-e(t,2.25,2.45), raus(t,2.6,2.72)-e(t,2.9,3.1)); q = e(t,1.15,1.45); R.arme[1].setze(armmix(STEH_R,((.40,0,1.24),mix((.60,-.32,1.0),(.75,.05,1.30),z),mix((.52,-.62,.92),(.62,-.10,1.42),z)),q)); R.arme[0].setze(STEH_L); R.w.rotation_euler = (0,.10*z,0); bpy.context.view_layer.update(); h = R.w.matrix_world @ R.arme[1].ende; m = Vector((.72,-.78,.80))
        for p,c in zip(S.data.splines[0].bezier_points,(m,(m+h)/2-Vector((0,0,.10*(1-z))),h if q > .9 else m+Vector((0,0,.05)))): p.co = c; p.handle_left_type = p.handle_right_type = 'AUTO'
        g.rotation_euler[1] = .05*z*sin(t*60); k((.15,-5.7+.4*e(t,0,3.3),1.5), (.15,0,1.28), 34, .02*sin(t*2), stoss(t,1.6,.02)+stoss(t,2.15,.02), t)
    return u
def duesen():
    vorgarten(); licht_tag(); grashaufen(); g, Ra, F = maeher(True); g.rotation_euler[2] = pi/2; R = ruediger(1,.45); k = Kam(32)
    def u(t):
        an = e(t,.75,1.05); z = .03*sin(t*55)*an; g.location = (.25+z,-.70,.05+.03*abs(sin(t*47))*an); F(t,.001+an*1.0); R.ort(-1.15+z,-.70,.04,pi/2); R.steh(); griffarme(R,-.40,1.06); R.K.rotation_euler = (0,0,-.75*e(t,.3,.5)+.75*e(t,1.9,2.1)); R.strähne.rotation_euler = (0,.5*an*sin(t*37),0); k((-.6+.9*e(t,0,3),-6.0+.8*an,1.15), (-.35,-.5,1.12), 33, .08*an*sin(t*3), .006+.022*an, t)
    return u
def ab():
    vorgarten(); licht_tag(); H = grashaufen(); K_ = halme(-1.0,1.6,-.2,.75,500,.06,None,None,2); g, Ra, F = maeher(True); R = ruediger(1,.7); St = staub(26,(.20,.42,.08)); k = Kam(30)
    def u(t):
        w = 5.6*t; r = .8; E = 2.55
        if t < E: x, y, d = .3+r*cos(w), -.35+.55*sin(w), w; g.rotation_euler[2] = d+pi
        else: q = t-E; x, y = .05+3.2*q+2.2*q*q, -.85-.3*q; g.rotation_euler[2] = pi/2
        a = g.rotation_euler[2]; g.location = (x,y,.05+.04*abs(sin(t*30))); F(t); hx, hy = x-1.02*sin(a), y+1.02*cos(a)
        fliegt(R,t); R.w.rotation_euler[2] = a; L = 1.95; R.w.location = (hx-L*sin(a)*.98,hy+L*cos(a)*.98,.35+.10*sin(t*8)); H.scale = (1,1,max(.05,1-e(t,.0,2.4)))
        for o,ph,u_,s in St: p = (ph+t*1.9)%1; o.location = (x+u_*.7,y+u_*.5,.2+1.8*p*(1.3-p)); o.rotation_euler = (t*9,ph*9,0); o.scale = (max(.001,s*.5*(1-p)),max(.001,s*.12),max(.001,s*.5*(1-p)))
        z = e(t,2.4,3.4); k(mix((.2,-8.2,2.7),(1.0,-7.4,1.5),z), mix((.3,0,.9),(1.7,0,1.0),z), 30, .06*sin(t*4), .016, t)
    return u
def hecken():
    tag(); boden(); W = gelenk('Garten'); random.seed(3); la = [mat('laub%d'%i,c,.9) for i,c in enumerate(((.10,.26,.05),(.16,.34,.05),(.07,.21,.07)))]; X = [4.5+6*i for i in range(4)]; Bl = []
    [haus(-8+7*i,16,[(.80,.42,.24),(.85,.66,.38),(.10,.34,.38),(.55,.22,.20)][i%4],4.4) for i in range(5)]
    def silh(y, z): return (abs(y) < .55 and z < 1.0) or ((y-.0)**2/.36+(z-1.55)**2/.42 < 1) or (abs(y) < 1.0 and 1.0 < z < 1.4)
    M = [([],[]) for _ in la]
    for x in X:
        for j in range(-9,10):
            for z in (.25,.72,1.19,1.66,2.13,2.5):
                y = j*.44; c = (j+int(z*7))%3
                if silh(y,z): Bl.append((quader((x+random.uniform(-.05,.05),y,z),(.62,.56,.56),la[c],W,.09),x)); continue
                v, f = M[c]; q = len(v); n = random.uniform(-.09,.09); v += [(x+n+a*.32,y+b*.28,z+d*.28) for a in (-1,1) for b in (-1,1) for d in (-1,1)]; f += [tuple(q+i for i in p) for p in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
    for (v,f),m in zip(M,la): o = netz(v,f,m,W); o.data.shade_flat(); b = o.modifiers.new('b','BEVEL'); b.width = .07; b.segments = 2
    g, Ra, F = maeher(True); R = ruediger(1,.7); v = 13.0; L0 = [(o,o.location.copy(),x,Vector((random.uniform(3,8),random.uniform(-4,4),random.uniform(1,5)))) for o,x in Bl]; k = Kam(27)
    def u(t):
        x = -1+v*t; g.location = (x,0,.03+.05*abs(sin(t*25))); g.rotation_euler = (0,0,pi/2); F(t); fliegt(R,t); R.w.rotation_euler[2] = pi/2; R.w.location = (x-2.95,0,.45+.08*sin(t*8))
        for o,p,hx,d in L0: q = max(0,t-(hx-.5+1)/v); o.location = p+d*q+Vector((0,0,-4.9*q*q)); o.rotation_euler = d*q
        z = e(t,1.9,2.6); h = 1-e(t,.7,1.65); k((31.0-1.5*z,1.9*(1-z),2.5-.8*z+3.6*h), (21-5*h,0,1.45), 27, .04*sin(t*3), stoss(t,1.72,.16)+.006, t)
    return u
def golf():
    tag(); boden((.17,.42,.06),'gruen'); random.seed(8); [kugel((random.uniform(-26,26),30+random.uniform(0,9),0),(random.uniform(5,9),4,random.uniform(1.5,3.2)),mat('huegel%d'%(i%2),((.10,.30,.05),(.13,.36,.06))[i%2],.9)) for i in range(9)]; [baeume([(x,y,1.5)]) for x,y in ((-7,18),(6.5,16),(11,20),(-12,22))]; kugel((2.6,6,-.10),(1.7,1.1,.16),mat('sand',(.80,.66,.42),1)); 
    P = gelenk('Fahne',None,(1.45,2.2,0)); zylinder((0,0,1.3),.03,2.6,mat('schild',CREME,.6),P); netz([(0,0,2.6),(.85,0,2.32),(0,0,2.02)],[(0,1,2)],mat('knopf',ORANGE,.22),P); schrift('9',(.24,-.03,2.32),.34,mat('tinte',AUBERGINE,.6),P); G = statist((.92,.62,.62),(.62,.62,.66),haarform='muetze',dick=1.1,hose=(.75,.66,.45)); Sl = zylinder((0,0,0),.02,1.3,mat('chrom',(.5,.5,.52),.2)); B = kugel((0,0,0),(.06,.06,.06),mat('weiss2',(.93,.92,.88),.3)); sp = [netz([(-1,0,.012),(1,0,.012),(1,1,.012),(-1,1,.012)],[(0,1,2,3)],mat('spur%d'%i,((.26,.56,.10),(.22,.50,.08))[i%2],.95)) for i in range(5)]; g, Ra, F = maeher(True); R = ruediger(1,.8); k = Kam(32)
    def u(t):
        G.ort(-.75,.2,0,.35); G.steh(); s = .5*sin(t*3) if t < .8 else 0; G.arme[0].setze(((-.38,0,1.16),(-.48,-.30,.95),(-.05+s*.3,-.52,.85))); G.arme[1].setze(((.38,0,1.16),(.48,-.30,.95),(.05+s*.3,-.52,.85))); G.K.rotation_euler = (.15*(1-e(t,.7,.9)),0,mix((-.2,0,0),(.9,0,0),e(t,.7,1.1)-e(t,1.6,2.0)*1.4)[0]); Sl.location = (-.55+s*.4,-.35,.55); Sl.rotation_euler = (.25,-.25-s,0)
        d = (t-.65)/.95; i = 0; y = 3.6 if d < 1 else 5.4; x = -11+22*(d if d < 1 else 1-(d-1)); r = 1 if d < 1 else -1; g.location = (x,y,.03); g.rotation_euler[2] = r*pi/2; F(t); fliegt(R,t); R.w.rotation_euler[2] = r*pi/2; R.w.location = (x-r*2.95,y,.45)
        for i,o in enumerate(sp[:2]): yy = (3.05,4.85)[i]; l = max(0,min(1,d-i)); o.scale = (max(.001,11*l),1.1,1); o.location = ((-11+11*l) if i == 0 else (11-11*l),yy,.002*i)
        [setattr(o,'location',(0,-60,0)) for o in sp[2:]]; P.rotation_euler = (0,.35*sin(t*11)*math.exp(-max(0,t-1.0)*1.2)*(t>1.0),0); B.location = (-.25,-.30,.06); k((.1,-6.2+.4*e(t,0,3),1.75), (.05,0,1.45), 31, 0, .012*(1 if .7<t<2.5 else 0), t)
    return u
def schaf(e=None):
    g = gelenk('Schaf',e); w = mat('wolle',(.86,.82,.74),1); d = mat('schafkopf',(.10,.07,.06),.6); random.seed(6); [kugel((.42*sin(a)*cos(b),.62*cos(a),.78+.36*sin(a)*sin(b)),.24,w,g) for a in (.35,.95,1.57,2.2,2.8) for b in [i*pi/4 for i in range(8)]]; [zylinder((x,y,.22),.065,.46,d,g) for x in (-.24,.24) for y in (-.35,.35)]; K = gelenk('Kopf',g,(0,-.72,1.02)); kugel((0,-.05,0),(.21,.27,.24),d,K); [kugel((x,.06,.20),.13,w,K) for x in (-.13,0,.13)]; [kugel((s*.25,.03,.05),(.12,.05,.06),d,K) for s in (-1,1)]
    for s in (-1,1): kugel((s*.10,-.25,.07),(.062,.05,.075),mat('weiss',(.9,.88,.84),.12),K); kugel((s*.10,-.293,.06),(.026,.02,.034),mat('dunkel',DUNKEL,.05),K)
    M = kugel((0,-.27,-.11),(.10,.06,.045),mat('maul',(.45,.25,.22),.6),K); return g, K, M
def schafblick():
    tag(); boden((.24,.50,.09),'kurzrasen'); [haus(-9+6*i,17,[(.80,.42,.24),(.85,.66,.38),(.10,.34,.38),(.55,.22,.20)][i],4) for i in range(4)]; g, K, M = schaf(); g.rotation_euler[2] = -.5; g.location = (.1,.2,0); quader((-.19,-.70,.60),(.62,.04,.36),mat('papier',(.95,.87,.68),.9),None,.02,(0,0,-.42)); s1 = schrift('RASEN-\nPFLEGE',(-.20,-.735,.60),.135,mat('tinte',AUBERGINE,.6),None,(pi/2,0,-.42)); H = schlauch([(0,-.30,-.12),(.10,-.40,-.10),(.20,-.44,-.16)],.016,mat('halm',(.16,.40,.05),.8),K); Mb = gelenk('fern',None); k = Kam(38,2.8)
    F = mat('koffer',(.35,.14,.06),.5); quader((1.05,-.1,.28),(.75,.30,.52),F,None,.05); schlauch([(.90,-.1,.56),(1.05,-.1,.68),(1.20,-.1,.56)],.025,F)
    def u(t): c = sin(t*13)*(1 if t < 1.7 else 0); M.location = (.02*c,-.27,-.11+.012*c); H.rotation_euler = (.15*c,0,.1*c); K.rotation_euler = (.0,.05*c*.3,mix((.0,0,0),(.55,0,0),e(t,.3,1.5))[0]-.25*e(t,2.2,2.5)); k((.35-.2*t*.3,-4.3+.4*e(t,0,3.3),1.15), (.15,0,.86), 38, 0, 0, t, (0,-.5,1))
    return u
def stadion(schiri=False):
    def bau():
        tag(); boden((.13,.40,.06),'platz'); [quader((-24+j*4,10,.003),(2,40,.004),mat('streif',(.18,.50,.08),.9),None,0) for j in range(13)]; li = mat('strich',(.85,.80,.68),.7); quader((0,-.9,.008),(60,.12,.006),li,None,0); ring((0,9,.01),4,.06,li,None); quader((0,9,.008),(.12,30,.006),li,None,0)
        for j in range(5): quader((0,25+j*1.6,.7+j*1.1),(60,1.6,1.4),mat('tribuene',(.42,.42,.46),.9),None,.02)
        random.seed(3); v = {i:[[],[]] for i in range(5)}
        for j in range(5):
            for i in range(95):
                a, b = v[random.randint(0,4)]; x = -28+i*.6+random.uniform(-.1,.1); y, z, q = 24.4+j*1.6, 1.75+j*1.1, len(a); a += [(x-.2,y,z-.4),(x+.2,y,z-.4),(x+.2,y,z+.25),(x,y,z+.5),(x-.2,y,z+.25)]; b.append((q,q+1,q+2,q+3,q+4))
        [netz(a,b,mat('fan%d'%i,((.80,.30,.10),(.05,.30,.36),(.85,.66,.38),(.55,.22,.40),(.75,.72,.66))[i],.8)) for i,(a,b) in v.items()]; k = Kam(30)
        if schiri:
            S = statist((.92,.78,.06),(.10,.05,.03),dick=.95,hose=(.03,.03,.04)); Fa = gelenk('Fahne'); zylinder((0,0,.30),.018,.75,mat('griff',(.05,.05,.06),.3),Fa); quader((.24,0,.52),(.46,.015,.34),mat('knopf',ORANGE,.22),Fa,0); quader((0,-.9,.004),(60,1.7,.006),mat('kahl',(.30,.20,.10),1),None,0); B = kugel((1.1,-.3,.15),.15,mat('weiss2',(.93,.92,.88),.3))
            def u(t):
                S.ort(0,0,0,0); S.steh(); q = raus(t,.35,.5); S.arme[1].setze(((.36,0,1.16),mix((.55,-.05,.94),(.60,-.05,1.45),q),mix((.52,-.18,.74),(.58,-.10,1.88),q))); h = S.arme[1].ende; Fa.location = h; Fa.rotation_euler = (0,1.6*(1-q)+.05*sin(t*20)*math.exp(-max(0,t-.5)*4),0); S.K.rotation_euler = (-.08*q,0,0); k((-.1,-5.3+.7*e(t,.3,2),1.25), (.12,0,1.5), 36, 0, stoss(t,.5,.03), t)
            return u
        Sp = []
        for i in range(7): f = ((.80,.12,.05),(.90,.86,.78))[i%2]; s = statist(f,[(.10,.05,.03),(.55,.30,.10),(.30,.13,.05)][i%3],dick=.8,hose=(.9,.88,.82) if i%2 else (.05,.06,.12)); Sp.append((s,(-2.6+i*1.35)*1.0+random.uniform(-.2,.2),2.0+(i%3)*1.4,random.uniform(0,1)))
        g, Ra, F = maeher(True); R = ruediger(1,.8); B = kugel((0,0,0),.16,mat('weiss2',(.93,.92,.88),.3)); sp = quader((0,1.2,.006),(2,1.5,.006),mat('kahl',(.30,.20,.10),1),None,0)
        def u(t):
            x = -9+6.2*t; g.location = (x,1.2,.03+.04*abs(sin(t*27))); g.rotation_euler[2] = pi/2; F(t); fliegt(R,t); R.w.rotation_euler[2] = pi/2; R.w.location = (x-2.95,1.2,.45); sp.location.x = x-30; sp.scale = (30,1,1)
            for i,(s,dx,y,ph) in enumerate(Sp): s.ort(x+3.0+dx*.42+.3*sin(t*3+ph*6),y-1.8+(.0 if i%3 else -.2),0,pi/2); s.trab(t+ph,4.4,.22); s.arme[0].setze(((-.36*.8,0,1.16),(-.5,-.1,1.45),(-.42+.1*sin(t*16),-.15,1.9))); s.arme[1].setze(((.36*.8,0,1.16),(.5,-.1,1.45),(.42+.1*sin(t*16+1),-.15,1.9)))
            B.location = (x+5.2,-.4,.16+.5*abs(sin(t*6))); k((x-.2+1.0*e(t,0,3.5),-12.2,2.3), (x+.75,1,1.35), 30, .05*sin(t*3), .014, t)
        return u
    return bau
def kahl():
    welt((1,.80,.60),1.1,(.10,.40,.85)); sonne((.85,.1,-.5)); boden((.15,.36,.06),'wiese'); random.seed(9)
    def bahn(x, w, m): n = 24; netz([(x*(1-.0)+.9*sin(j*.35)+s*w/2,-6+j*6,.02) for j in range(n) for s in (-1,1)],[(2*j,2*j+1,2*j+3,2*j+2) for j in range(n-1)],m)
    bahn(0,2.6,mat('kahl',(.30,.20,.10),1)); halme(-14,-1.9,-1,34,2600,.65,None,None,3); halme(1.9,14,-1,34,2600,.65,None,None,4); [kugel((random.uniform(-60,60),95+random.uniform(0,20),-2),(18,9,random.uniform(5,9)),mat('huegel%d'%(i%2),((.10,.30,.05),(.13,.36,.06))[i%2],.9)) for i in range(9)]; [haus(s*(8+i*3),24+i*9,(.80,.42,.24) if s>0 else (.85,.66,.38),4) for i in range(3) for s in (-1,1)]
    R = ruediger(1,.8); g, Ra, F = maeher(True); U = gelenk('Uhr',None,(.95,-1.15,.95)); quader((0,0,0),(.52,.10,.52),mat('schild',CREME,.6),U,.06); [quader((.19*cos(a),-.055,.19*sin(a)),(.03,.02,.03),mat('tinte',AUBERGINE,.6),U,0) for a in (0,pi/4,pi/2,3*pi/4,pi)]; Z = quader((0,-.06,0),(.03,.02,.34),mat('knopf',ORANGE,.22),U,0); schrift('LEER',(-.12,-.062,-.13),.075,mat('tinte',AUBERGINE,.6),U); k = Kam(32)
    def u(t): g.location = (.05,-.9,.03+.02*abs(sin(t*30))); g.rotation_euler[2] = 0; F(t,.55+.45*sin(t*17)); R.ort(.05,.72,.0,0); R.steh(); griffarme(R,-.52,1.06); R.w.location.z = .02; R.K.rotation_euler = (0,0,.9*(e(t,.3,.6)-e(t,1.3,1.6))); U.location = (.92,-1.0,.92); U.rotation_euler = (0,.03*sin(t*30),0); Z.rotation_euler = (0,-1.05+.06*sin(t*25),0); k((.1+.5*e(t,0,3),-6.4,2.2+.6*e(t,0,3)), (.05,0,1.35), 32, 0, .005, t)
    return u
def streifen():
    welt((.55,.72,.90),1.0,(.20,.45,.80)); sonne((.55,-.35,-.6),4.5); P = [(x*1.0,y) for x,y in DE_]; netz([(-40,-40,-.4),(40,-40,-.4),(40,40,-.4),(-40,40,-.4)],[(0,1,2,3)],mat('meer',(.03,.16,.30),.25)); n = len(P); netz([(x*1.03,y*1.03,-.02) for x,y in P]+[(x*1.05,y*1.05,-.4) for x,y in P],[tuple(range(n-1,-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat('strandland',(.55,.45,.25),.95)).data.shade_flat(); B = []; h = .36
    def kanten(y):
        X = sorted((x2-x1)*(y-y1)/(y2-y1)+x1 for (x1,y1),(x2,y2) in zip(P,P[1:]+P[:1]) if (y1>y) != (y2>y)); return (X[0],X[-1]) if len(X) > 1 else None
    y = max(p[1] for p in P)-.02
    while y > min(p[1] for p in P)+.05:
        a, b = kanten(y), kanten(max(y-h,min(p[1] for p in P)+.02))
        if a and b: B.append((netz([(0,0,0),(1,0,0),(1,0,0),(0,0,0)],[(0,1,2,3)],mat('bahn%d'%(len(B)%2),((.13,.42,.05),(.28,.62,.11))[len(B)%2],.95)),a,b,y))
        y -= h
    random.seed(2); [quader((x,y_,.07),(.09,.09,.10),mat('minihaus%d'%(i%3),((.80,.42,.24),(.85,.80,.70),(.55,.22,.20))[i%3],.8),None,.01) for i in range(90) for x,y_ in [(random.uniform(-2.5,2.7),random.uniform(-3.4,4.4))] if drin(x,y_,P)]; M = kugel((0,0,0),(.12,.08,.09),mat('knopf',ORANGE,.22)); W = [(kugel((0,0,0),(.55,.30,.12),mat('wolke2',(.95,.95,.97),1)),random.uniform(-5,5),random.uniform(-5,5)) for _ in range(9)]; k = Kam(34); nB = len(B)
    def u(t):
        f = e(t,.05,3.1)*nB
        for i,(o,a,b,y) in enumerate(B):
            q = max(0,min(1,f-i)); d = o.data.vertices
            if i%2: xa, xb = a[1]-(a[1]-a[0])*q, b[1]-(b[1]-b[0])*q; pts = ((xa,y),(a[1],y),(b[1],y-h),(xb,y-h))
            else: xa, xb = a[0]+(a[1]-a[0])*q, b[0]+(b[1]-b[0])*q; pts = ((a[0],y),(xa,y),(xb,y-h),(b[0],y-h))
            for w,p in zip(d,pts): w.co = (p[0],p[1],.01)
            o.data.update(); o.hide_render = q <= .001
            if 0 < q < 1: M.location = ((xa+xb)/2,y-h/2,.09)
        for o,x,y in W: o.location = (x+t*.25,y,1.6)
        k((.1,-7.6+.6*e(t,0,4),11.0), (0,.45,0), 30, .04*sin(t*.8), 0, t)
    return u
from folge_03 import DE as DE_
def drin(x, y, P): from folge_03 import innen; return innen(x,y,P)
def ruhe():
    vorgarten(); licht_tag(); g, Ra, F = maeher(True); g.location = (.95,-1.0,.05); g.rotation_euler[2] = -.45; R = ruediger(2,.2); V = taube((-1.05,-.55,.05),.55); random.seed(4); m = mat('halm',(.16,.40,.05),.8); [schlauch([(0,-.40+.0,0),(random.uniform(-.1,.1),-.52,random.uniform(-.05,.1)),(random.uniform(-.2,.2),-.60,random.uniform(-.1,.15))],.012,m,R.K).__setattr__('location',(random.uniform(-.3,.3),0,random.uniform(0,.3))) for _ in range(7)]; St = staub(8,(.5,.5,.5)); k = Kam(35)
    def u(t):
        R.ort(-.1,-.1,.04,.05); R.steh(); R.w.scale = (1+.006*sin(t*2.2),)*3; h = max(0,sin((t-1.75)*22))*(1.75<t<2.05); V.location = (-1.05,-.55-.05*h,.05+.03*h); V.rotation_euler = (.35*h,0,.55); R.K.rotation_euler = (0,0,-.65*(e(t,2.15,2.35)))
        for o,ph,u_,s in St: p = (ph+t*.4)%1; o.location = (.95+u_*.2,-.8,.9+p*1.2); o.scale = (max(.001,s*.8*sin(p*pi)),)*3
        k((-.05,-6.4+.3*e(t,0,3.3),1.5), (.0,0,1.38), 34, 0, 0, t)
    return u
def falsch():
    """Schwenk: links der gemähte Garten von Frühauf, rechts Rüdigers Wiese."""
    tag(); boden((.24,.54,.09),'kurzrasen'); [quader((-9+j*1.0,2,.004),(.5,8,.004),mat('bahn1',(.28,.62,.11),.95),None,0) for j in range(10)]; haus(-5.2,8.5,(.90,.90,.88),5,4.6,(.10,.12,.16)); haus(4.6,8.5,(.80,.42,.24),5,4.6); halme(.55,9,-1.6,5.2,5200,1.05,None,None,5); z = mat('zaun',(.86,.78,.64),.7); [quader((.25,-2.0+i*.30,.48),(.05,.17,.92),z,None,.02) for i in range(26)]; quader((.29,2,.65),(.05,8,.09),z,None,.01); quader((2.7,-1.75,1.35),(1.2,.05,.62),mat('schild',CREME,.6),None,.03); zylinder((2.7,-1.70,.6),.04,1.2,z); schrift('RÜDIGERS\nRASEN',(2.7,-1.785,1.35),.24,mat('tinte',AUBERGINE,.6)); R = ruediger(2,.3); Fr = fruehauf(); V = taube((2.35,-1.75,1.66),-.2); k = Kam(32)
    def u(t):
        R.ort(-1.25,-.9,0,.25); R.steh(); q = e(t,.9,2.0); R.K.rotation_euler = (0,0,.25+.65*q); Fr.ort(-2.55,.0,0,.45); Fr.arme[1].setze(((.25,0,1.82),(.52,-.15,2.0),(.55+.12*sin(t*9),-.25,2.35))); Fr.K.rotation_euler = (0,.06*sin(t*5),.1); k(mix((-1.6,-7.0,1.7),(2.0,-7.6,1.75),q), mix((-1.65,0,1.55),(1.8,0,1.35),q), 33, 0, 0, t)
    return u
SCHNITTE = plan([('01',7,auftrag('MITTAGSRUHE\nAB 12:00',.24,None,None,7)),('02',7,nickt),('K1',2,ritual(1,.95)),('03',3,zoom(1)),('04',7,duesen),('05',8,ab),('06',6,hecken),('07',7,golf),('08',9,schafblick),('09',8,stadion()),('10',5,stadion(True)),('11',9,kahl),('K2',2,ritual(2,.95)),('12',3,zoom(2)),('13',9,streifen),('14',9,ruhe),('15',10,falsch),('16',15,schluss('GURKENGLAS!\n2 MINUTEN',.24,15))])
ORT = {'01':'VORGARTEN','02':'VORGARTEN','04':'VORGARTEN','05':'VORGARTEN','06':'NACHBARSCHAFT','07':'GOLFPLATZ','08':'WEIDE','09':'STADION','10':'STADION','11':'IRGENDWO','13':'DEUTSCHLAND','14':'VORGARTEN','15':'VORGARTEN','16':'VORGARTEN'}
if __name__ == '__main__': haupt(SCHNITTE)
