"""Folge 2: Rüdiger holt Brötchen. Aufruf wie folge_01.py. Zeiten folgen dem Textentwurf und werden an die fertige Stimme angepasst."""
from szenen import *
def brezel(e, ort, s=1):
    m = mat('brezel',(.45,.17,.04),.35); [ring((ort[0]+x*s,ort[1],ort[2]+z*s),r*s,.075*s,m,e,(pi/2,0,0)) for x,z,r in ((-.22,.08,.24),(.22,.08,.24),(0,-.20,.24))]
def laden(eltern=None):
    """Bäckerei, Vorderseite bei y=-2."""
    g = gelenk('Baeckerei',eltern); quader((0,0,1.75),(5,4,3.5),mat('backwand',(.90,.62,.36),.85),g,.08); quader((0,0,3.62),(5.4,4.4,.28),mat('backdach',(.42,.16,.08),.8),g,.08); quader((0,-2.02,.22),(5.05,.1,.44),mat('sockel',(.30,.14,.12),.9),g,.02)
    quader((-.95,-2.03,1.45),(2.5,.12,1.75),mat('rahmen',(.85,.80,.70),.6),g,.04); quader((-.95,-2.09,1.45),(2.28,.08,1.53),leucht('fensterwarm',(1,.62,.28),1.5),g,.01); quader((1.55,-2.04,1.15),(1.15,.14,2.2),mat('rahmen',(.85,.80,.70),.6),g,.04); quader((1.55,-2.12,1.15),(.95,.08,2.0),mat('tuer',PETROL,.4),g,.03); quader((1.55,-2.17,1.5),(.6,.04,.8),leucht('fensterwarm',(1,.62,.28),1.5),g,.01)
    for i in range(8): quader((-2.05+i*.316,-2.36,2.42),(.316,.72,.06),mat('mark%d'%(i%2),(ORANGE,CREME)[i%2],.7),g,.01,(.45,0,0))
    for i in range(7): kugel((-1.85+i*.30,-2.20,.92),(.13,.09,.09),mat('broetchen',(.62,.28,.07),.5),g)
    quader((0,-2.12,3.05),(3.6,.10,.62),mat('kittel',AUBERGINE,.8),g,.05); schrift('BÄCKEREI',(0,-2.19,3.04),.52,mat('schildtext',CREME,.6),g,tiefe=.01); quader((0,-.9,4.0),(.14,.14,.8),mat('griff',(.05,.05,.06),.3),g); brezel(g,(0,-1.0,4.75),1.7); return g
def buerostuhl(e=None):
    g = gelenk('Stuhl',e); m = mat('stuhl',(.03,.05,.09),.7); c = mat('chrom',(.5,.5,.52),.2); quader((0,0,.55),(.86,.80,.14),m,g,.06); quader((0,.44,1.05),(.78,.12,.95),m,g,.06); zylinder((0,0,.32),.05,.42,c,g)
    for i in range(5): w = i*2*pi/5; quader((.20*cos(w),.20*sin(w),.14),(.42,.07,.05),c,g,.01,(0,0,w)); kugel((.40*cos(w),.40*sin(w),.065),.065,mat('griff',(.05,.05,.06),.3),g)
    return g
def stuhlfahrer(knoepfe, dreh=0):
    """Rüdiger auf dem Stuhl, beide an einem Gelenk. Blickrichtung -y."""
    g = gelenk('Fahrer'); buerostuhl(g); R = ruediger(knoepfe,.3+knoepfe*.1); R.w.parent = g; R.w.location = (0,-.02,.16); sitzen(R,-1.35); [a.setze(((a.s*.40,0,1.24),(a.s*.62,-.10,.98),(a.s*.42,-.42,.82))) for a in R.arme]; g.rotation_euler[2] = dreh; return g, R
def stadtband(seed=4, y=8.5, haeuser=True):
    W = gelenk('Stadt'); random.seed(seed); fs = [(.80,.42,.24),(.85,.66,.38),(.10,.34,.38),(.55,.22,.20),(.80,.48,.30)]; x = -14; i = 0
    while x < 100: b = random.uniform(3,4.4); hochhaus(x+b/2,y,b,random.uniform(4,8),fs[i%5],W); x += b+.3; i += 1
    [quader((-14+j*3,2.4,.012),(1.5,.14,.01),mat('strich',(.85,.80,.68),.7),W,0) for j in range(38)]; quader((44,5.4,.08),(130,2.2,.16),mat('gehweg',(.42,.36,.32),.9),W,.02); baeume([(-11+j*7.3,5.4,.95) for j in range(15)],W); return W
def ampel():
    tag(); boden((.075,.075,.09),'asphalt'); quader((0,1.6,.05),(40,3.2,.12),mat('gehweg',(.42,.36,.32),.9),None,.03); [quader((-1.6+i*.8,-3.2,.012),(.45,4.4,.01),mat('strich',(.85,.80,.68),.7),None,0) for i in range(5)]; [haus(-6.4+6.4*i,9.5,[(.80,.42,.24),(.85,.66,.38),(.55,.22,.20)][i],4.4) for i in range(3)]
    zylinder((1.25,.35,1.6),.06,3.2,mat('griff',(.05,.05,.06),.3)); quader((1.25,.25,2.75),(.42,.30,.92),mat('griff',(.05,.05,.06),.3),None,.05); rot = kugel((1.25,.08,2.97),(.15,.06,.15),leucht('ampelrot',(1,.05,.02),6)); kugel((1.25,.08,2.54),(.15,.06,.15),mat('ampelaus',(.02,.10,.04),.3)); R = ruediger(0,.15); V = taube((-.95,-.12,.11),.1); B = gelenk('Ballen'); st = mat('stroh',(.45,.28,.09),1); random.seed(2)
    for i in range(16): ring((0,0,0),.30+random.uniform(-.04,.04),.014,st,B,(random.uniform(0,3),random.uniform(0,3),0))
    k = Kam(33)
    def u(t):
        R.ort(.05,.15,.11,0); R.steh(); R.K.rotation_euler = (0,0,.75*(e(t,.5,.7)-e(t,1.2,1.4))-.75*(e(t,1.6,1.8)-e(t,2.4,2.6))); V.rotation_euler[2] = .1+.8*e(t,.55,.6)-1.6*e(t,1.65,1.7)+.8*e(t,2.45,2.5); B.location = (-4.2+2.7*t,-2.0,.32+.22*abs(sin(t*5))); B.rotation_euler = (0,t*8,0); k((0,-7.4+.5*e(t,0,3.3),1.5), (.10,0,1.62), 34, 0, 0, t)
    return u
def lager():
    welt((.80,.82,.86),.9); flaeche((0,-2,6),(0,3,0),500,6,(1,.93,.84)); boden((.50,.42,.34),'lagerboden')
def sofa(e, x, y, farbe=(.05,.20,.34), dreh=0):
    g = gelenk('Sofa',e,(x,y,0)); m = mat('sofa'+str(farbe),farbe,.85); quader((0,0,.32),(1.7,.85,.40),m,g,.10); quader((0,.38,.72),(1.7,.24,.75),m,g,.10); [quader((s*.86,0,.50),(.22,.90,.55),m,g,.08) for s in (-1,1)]; g.rotation_euler[2] = dreh; quader((.55,-.46,.70),(.26,.02,.18),mat('papier',(.95,.87,.68),.9),g,.004); return g
def moebelhaus():
    lager(); G = gelenk('Gang'); [sofa(G,s*2.0,2+j*2.5,dreh=-s*pi/2) for j in range(13) for s in (-1,1)]; ro = mat('knopf',ORANGE,.22)
    for j in range(16): netz([(-.28,2+j*2.2,.012),(.28,2+j*2.2,.012),(0,1.5+j*2.2,.012)],[(0,1,2)],ro,G); quader((0,2.4+j*2.2,.008),(.20,.75,.008),ro,G,0)
    for j in range(7): quader((0,6+j*5,3.7),(2.0,.08,.55),mat('kittel',AUBERGINE,.8),G,.04); schrift(('SOFAS','NOCH MEHR SOFAS','FAST AUSGANG','WIEDER SOFAS','AUSGANG*','* NICHT HIER','SOFAS')[j],(0,5.94+j*5,3.7),.25,mat('schildtext',CREME,.6),G)
    R = ruediger(1,.3); V = taube((1.9,0,.72),.3); V.parent = G; V.location = (1.9,7,.55); k = Kam(28)
    def u(t): G.location.y = -9*t; R.ort(.10*sin(t*2),.2,.02,0); R.trab(t,4.6,.24); R.K.rotation_euler[2] = .6*sin(t*2.6); k((.5*sin(t*1.3),-5.6,1.5+.2*sin(t)), (0,2,1.65), 28, .05*sin(t*2), .012, t)
    return u
def teelichter():
    lager(); [sofa(None,-2.2+2.2*i,3.2) for i in range(3)]; R = ruediger(1,.35); w = mat('wachs',(.90,.84,.74),.5); a = mat('chrom',(.5,.5,.52),.2); f = leucht('f1',(1,.62,.12),7); T_ = gelenk('Stapel'); L = []
    for z,n in enumerate((5,4,4,3,2,1)):
        for i in range(n): x = (i-(n-1)/2)*.21; zylinder((x,0,z*.115),.095,.09,a,T_); zylinder((x,0,z*.115+.03),.085,.07,w,T_); L.append(kugel((x,0,z*.115+.11),(.018,.018,.035),f,T_)) if z == 5 or i in (0,n-1) else None
    flaeche((0,-1.4,1.3),(0,0,1.6),30,.4,(1,.55,.2)); k = Kam(38,2.2)
    def u(t):
        R.ort(0,0,.02,0); R.steh(); T_.location = (0,-.68,.88); T_.rotation_euler = (0,.05*sin(t*7),0); [q.setze(((q.s*.40,0,1.24),(q.s*.64,-.25,.95),(q.s*.36,-.66,.86))) for q in R.arme]; R.K.rotation_euler = (.35*e(t,.35,.55)-.35*e(t,1.1,1.25),0,0)
        for i,o in enumerate(L): o.scale = (.018,.018,.035*(1+.25*sin(t*23+i*2)))
        k((.2-.3*t*.3,-4.4+.4*e(t,0,1.8),1.55), (0,0,1.42), 38, 0, stoss(t,.02,.08), t, (0,-.5,1.5))
    return u
def bergab(politesse=False):
    def bau():
        welt((1,.80,.60),1.1,(.10,.40,.85)); sonne((.85,.1,-.5)); boden((.075,.075,.09),'asphalt'); W = stadtband(4+politesse); g, R = stuhlfahrer(1,pi/2); F = flammen(g,(0,.42,.05),(0,1,.18),20,1.5,.12,.07); k = Kam(31)
        if politesse:
            P = statist((.03,.07,.20),(.10,.05,.03),haarform='muetze',dick=.95); quader((0,-.02,1.05),(.8,.80,.09),mat('weste',(.90,.75,.05),.6),P.w,.03); B = gelenk('Block'); quader((0,0,0),(.24,.03,.32),mat('papier',(.95,.87,.68),.9),B,.006)
        def u(t):
            v = 13 if politesse else 24; W.location.x = -v*t; ru = .02*sin(t*40)+.02*sin(t*57); g.location = (-.55 if politesse else .15*sin(t*1.8),0,.02+abs(ru)); g.rotation_euler = (.05*sin(t*9),0,pi/2+.05*sin(t*3)); F(t,.45 if politesse else 1); R.strähne.rotation_euler = (.5+.15*sin(t*30),0,0)
            if politesse:
                P.ort(.95,-.55,0,-pi/2+pi); P.w.rotation_euler[2] = pi/2; P.trab(t,4.2,.16,False); s = .05*sin(t*22)*(t<1.7); P.K.rotation_euler[2] = -1.3*(1-e(t,1.8,2.0))*1.0; P.K.rotation_euler[2] = -.7; P.arme[0].setze(((-.36,0,1.16),(-.5,-.30,.98),(-.12,-.50,1.02))); P.arme[1].setze(((.36,0,1.16),(.5,-.30,1.0),(.10+s,-.52,1.14+s))); q = e(t,1.8,2.05); B.location = mix((.95+.62,-.50,1.10+.08*abs(sin(t*13))),(.05,-.55,1.32),q); B.rotation_euler = (.4,0,pi/2-.9*q)
                R.K.rotation_euler = (0,0,-.35-.55*e(t,1.9,2.1)); z = .04*sin(t*30)*(2.2<t<2.9); R.arme[0].setze(((-.40,0,1.24),(-.6,-.1,.98),(-.42,-.42,.82))); R.arme[1].setze(armmix(((.40,0,1.24),(.62,-.10,.98),(.42,-.42,.82)),((.40,0,1.24),(.72,-.35,1.12),(.50+z,-.62,1.16+z)),e(t,1.95,2.15))); k((.25,-6.2,1.35), (.18,0,1.18), 33, .10, .006, t)
            else: R.K.rotation_euler = (-.05,0,-.45*(e(t,1.5,1.7)-e(t,2.6,2.8))); k((-.9+1.7*e(t,0,3.6),-6.0+.7*e(t,.5,3.3),.95), (.0,0,1.15), 29, .24+.03*sin(t*2), .016, t)
        return u
    return bau
def waschstrasse():
    welt((.18,.24,.32),.8,(.05,.10,.18)); flaeche((0,-4,4.5),(0,1,1),420,3,(.7,.9,1)); flaeche((0,14,3),(0,0,1.4),700,4,(1,.8,.55)); boden((.12,.16,.20),'nassboden').data.materials[0].node_tree.nodes; G = gelenk('Tunnel'); cr = mat('chrom',(.5,.5,.52),.2)
    for j in range(9): y = j*3.2; [quader((s*2.1,y,1.9),(.22,.22,3.8),cr,G,.03) for s in (-1,1)]; quader((0,y,3.8),(4.4,.22,.22),mat('knopf',ORANGE,.22),G,.03)
    random.seed(6); Bu = []
    for j in range(6):
        for s in (-1,1):
            b = gelenk('Buerste',G,(s*1.35,2.4+j*4.2,0)); zylinder((0,0,1.7),.10,3.3,cr,b)
            buerste(b,170,mat('borste%d'%(j%2),((.75,.08,.05),PETROL)[j%2],.8))
            Bu.append((b,s))
    g, R = stuhlfahrer(1); m = mat('schaum',(.92,.96,.98),.35); Sc = [(kugel((0,0,0),(1,1,1),m,g),random.uniform(-.5,.5),random.uniform(-.45,.3),random.uniform(.9,2.4),random.uniform(.07,.18)) for _ in range(30)]; Bl = [(kugel((0,0,0),(1,1,1),m),random.uniform(-1.8,1.8),random.uniform(0,6),random.random(),random.uniform(.04,.13)) for _ in range(45)]; k = Kam(28)
    def u(t):
        G.location.y = 3-8.5*t; g.location = (.12*sin(t*5),.3,.02); g.rotation_euler = (0,.05*sin(t*7),.25*sin(t*4)); [setattr(b,'rotation_euler',(0,0,s*t*11)) for b,s in Bu]; q = e(t,.2,1.0)
        for i,(o,x,y,z,s) in enumerate(Sc): o.location = (x*1.05,-.38+y*.5,z); o.scale = (max(.001,s*q*(1+.2*sin(t*9+i))),)*3
        for o,x,y,ph,s in Bl: o.location = (x+.2*sin(t*3+ph*6),y-1.5,.2+((ph+t*.5)%1)*3.4); o.scale = (s,)*3
        R.K.rotation_euler = (0,0,.12*sin(t*9)); k((.3*sin(t*2),-4.7,1.45), (0,1,1.6), 27, .06*sin(t*3), .014, t)
    return u
def schild():
    welt((1,.86,.66),1.0,(.16,.45,.82)); sonne((.9,.1,.5),5); flaeche((0,-2.6,2.8),(0,.5,1.4),70,2,(1,.7,.4)); boden((.075,.075,.09),'asphalt'); W = gelenk('Str'); [haus(s*5.6,8+i*6.2,[(.80,.42,.24),(.85,.66,.38),(.10,.34,.38)][(i+(s>0))%3],3.6,3.8) for i in range(6) for s in (-1,1)]; [quader((0,2+j*3,.012),(.14,1.5,.012),mat('strich',(.85,.80,.68),.7),None,0) for j in range(15)]
    r = mat('rahmenholz',(.30,.12,.05),.6); [quader((s*1.25,.4,1.7),(.22,.16,3.4),r,None,.03) for s in (-1,1)]; [quader((0,.4,z),(2.7,.16,h),r,None,.03) for z,h in ((3.2,.3),(.45,.9))]; S = gelenk('Schild',None,(0,.18,2.35)); quader((0,0,0),(1.35,.05,.52),mat('papier',(.95,.87,.68),.9),S,.03); schrift('GEÖFFNET',(0,-.03,0),.27,mat('gruen',(.02,.30,.10),.6),S); schrift('GESCHLOSSEN',(0,.03,0),.20,mat('rotext',(.65,.05,.02),.6),S,(pi/2,0,pi)); schlauch([(-.5,.18,2.61),(0,.18,2.95),(.5,.18,2.61)],.015,mat('griff',(.05,.05,.06),.3))
    Ar = Arm(((.95,-1.6,1.2),(1.05,-.9,1.7),(.75,-.05,2.2)),mat('weisskittel',(.90,.88,.84),.8),mat('weisskittel',(.90,.88,.84),.8),mat('haut_g',(.88,.56,.42),.42,sss=.1),None,1.1); g, R = stuhlfahrer(1); F = flammen(g,(0,.5,.2),(0,1,.3),24,1.6,.25,.16); [kugel((-1+i*.34,.05,.98),(.16,.12,.11),mat('broetchen',(.62,.28,.07),.5)) for i in range(7)]; quader((0,.02,.84),(2.5,.6,.08),r,None,.02); k = Kam(35)
    def u(t):
        d = pi*e(t,1.0,2.9); S.rotation_euler = (0,0,d if t < 2.9 else pi); Ar.setze(((.95,-1.6,1.2),(1.10,-.9,1.7),(.70*cos(d*.55)+.02,-.02-.40*sin(d),2.25))); q = min(1,t/3.3); y = 46*(1-q)**1.35+2.3; g.location = (.25*sin(t*3),y,.02+.04*abs(sin(t*25))); F(t); k((.0,-3.7+.3*q,1.65), (0,2,1.75), 34, 0, .04*e(t,2.3,3.3), t)
    return u
def aufprall():
    welt((1,.80,.60),1.1,(.10,.40,.85)); sonne((.85,.1,-.5)); boden((.075,.075,.09),'asphalt'); [haus(-9+6*i,14,[(.80,.42,.24),(.10,.34,.38),(.55,.22,.20),(.85,.66,.38)][i],4.4) for i in range(4)]; quader((0,1,.04),(40,5,.10),mat('gehweg',(.42,.36,.32),.9),None,.02); L = laden(); g, R = stuhlfahrer(2,pi/2); F = flammen(g,(0,.42,.05),(0,1,.18),26,2.4,.2,.13); random.seed(3); Tr = []
    for i in range(34): o = quader((-2.4+random.uniform(-.2,.2),random.uniform(-1.8,.2),random.uniform(.2,2.8)),(random.uniform(.12,.4),)*2+(random.uniform(.08,.2),),mat('backwand',(.90,.62,.36),.85) if i%2 else mat('gehweg',(.42,.36,.32),.9),None,.02); Tr.append((o,.52,(random.uniform(-1,.3),-.5,.4)))
    br = [quader((0,0,0),(.24,.16,.14),mat('broetchen',(.62,.28,.07),.5),None,.06) for _ in range(12)]; [setattr(o,'location',(random.uniform(-2,1),-2.3,1.3)) for o in br]; Tr += [(o,.55,(random.uniform(-.6,.6),-.7,.5)) for o in br]; f = truemmer(Tr,2,3.2); k = Kam(28)
    def u(t):
        F(t,1 if t<.6 else .3); q = t/.52; g.location = ((-13*(1-q)-2.75) if t<.52 else -2.75+3.0*max(0,t-.52)**1.6,-1.0,.02); g.rotation_euler = (0,0,pi/2); f(t); d = sin((t-.52)*30)*math.exp(-(t-.52)*4) if t>.52 else 0; m = max(0,t-.52); L.location = (3.0*m**1.6,0,.10*abs(d)); L.rotation_euler = (0,.07*d+.02*min(1,m*2),0); L.scale = (1-.10*max(0,d),1,1+.06*d)
        z = e(t,0,.55); v = 2.7*m**1.6; k(mix((-3.2,-9.5,1.6),(-.4+v,-10.4,2.4),z), mix((-3.6,0,1.4),(-.4+v,0,2.0),z), 29, .06*z, stoss(t,.52,.30), t)
    return u
def rutscht():
    welt((1,.80,.60),1.1,(.10,.40,.85)); sonne((.85,.1,-.5)); boden((.075,.075,.09),'asphalt'); W = stadtband(9,11.5); L = laden(); R = ruediger(2,.6); R.w.parent = L; St = staub(40); random.seed(8); Sch = [(quader((0,0,0),(random.uniform(.8,1.5),random.uniform(1.2,2.2),.22),mat('platte',(.11,.11,.13),.9),None,.04),random.random(),random.uniform(-2.2,.6)) for _ in range(14)]; V = taube((0,0,0),.4); V.parent = L; V.location = (-1.7,-1.2,3.78); V.scale = (1.6,)*3; k = Kam(29)
    def u(t):
        W.location.x = -15*t; L.location = (0,0,.18+.07*abs(sin(t*9))); L.rotation_euler = (.02*sin(t*7),.05*sin(t*4.3),.10*sin(t*1.7)); R.ort(1.55,-2.45,.05,.25); R.steh(); [a.setze(((a.s*.40,0,1.24),(a.s*.66,-.05,1.15),(a.s*.62,.05,1.45))) for a in R.arme]; R.K.rotation_euler = (0,.05*sin(t*5),.4*sin(t*1.8))
        for o,ph,y in Sch: q = (ph+t*1.5)%1; o.location = (3.1+1.9*sin(q*pi)*(1-q)-q*1.6,y,-.1+1.5*sin(q*pi)*(1-q*.5)); o.rotation_euler = (0,-1.5*q+.3,ph)
        for o,ph,u_,s in St: q = (ph+t*1.3)%1; o.location = (2.7-7.5*q,-2.0+u_*1.3,.2+1.5*q*(1.2-q)); o.scale = (max(.001,s*1.6*sin(q*pi)),)*3
        k((-1.5+3*e(t,0,4.2),-11.0,2.1), (.1,0,2.05), 30, .22+.04*sin(t*1.6), .03, t)
    return u
def schlange():
    """Innen: Die Kundin bleibt stehen, der Raum rutscht."""
    welt((1,.78,.55),.55); flaeche((0,-3.5,4),(0,0,1.2),260,2.5,(1,.80,.55)); X = gelenk('Raum'); boden((.42,.20,.10),'dielen'); quader((0,2.6,2.2),(9,.2,4.6),mat('backwand',(.90,.62,.36),.85),None,.02); [quader((0,2.35,z),(4.2,.45,.09),mat('rahmenholz',(.30,.12,.05),.6),None,.02) for z in (1.9,2.6,3.3)]
    random.seed(4); Br = [(kugel((0,0,0),(.19,.14,.13),mat('broetchen',(.62,.28,.07),.5)),-1.7+.42*i,z) for z in (2.06,2.76,3.46) for i in range(9)]; quader((0,1.25,.55),(4.4,.8,1.1),mat('theke',PETROL,.6),None,.05); quader((0,1.15,1.12),(4.6,1.0,.08),mat('papier',(.95,.87,.68),.9),None,.02); To = []
    for i,f in enumerate(((.85,.30,.30),(.92,.84,.72),(.35,.14,.06))):
        g = gelenk('Torte'); zylinder((0,0,.16),.30,.32,mat('torte%d'%i,f,.6),g,bevel=.05); [kugel((.21*cos(a),.21*sin(a),.36),.05,mat('kirsche',(.60,.02,.03),.2),g) for a in [j*pi/3 for j in range(6)]]; To.append(g)
    K_ = statist((.55,.20,.36),(.55,.30,.10),haarform='bob',dick=1.0); A = statist((.20,.36,.18),(.30,.13,.05),dick=1.1); C = statist((.80,.50,.20),(.62,.62,.66),haarform='muetze',dick=1.05); Ta = gelenk('Tasche',None,(0,0,0)); quader((0,0,0),(.34,.14,.30),mat('tasche',ORANGE,.5),Ta,.04); k = Kam(31)
    def u(t):
        n = .30*sin(t*2.1); 
        for i,(o,x,z) in enumerate(Br): o.location = (x+.55*sin(t*2.1-.25)*1.0,2.25,z)
        for i,g in enumerate(To): g.location = (-1.35+i*1.35+1.15*sin(t*2.1-.3),1.05,1.16); g.rotation_euler[2] = t*1.3
        for j,(F,x,y) in enumerate(((A,-1.15,.1),(K_,0,-.35),(C,1.15,.1))): F.ort(x+(.0 if F is K_ else .22*sin(t*2.1)),y,0,.0 if F is K_ else .3*(-1)**j); F.w.rotation_euler[1] = -(.10 if F is K_ else .34)*sin(t*2.1)
        K_.K.rotation_euler = (.12*e(t,1.6,1.8)-.12*e(t,2.4,2.6),.10*sin(t*2.1),.35*(e(t,.5,.7)-e(t,1.2,1.4))); K_.arme[0].setze(((-.36,0,1.16),(-.52,-.25,.98),(-.18,-.46,.92))); K_.arme[1].setze(((.36,0,1.16),(.52,-.25,.98),(.18,-.46,.92))); Ta.location = (0,-.92,.80); Ta.rotation_euler = (0,-.25*sin(t*2.1),0); k((0,-6.0+.4*e(t,0,3.6),1.65), (0,0,1.62), 32, n, .012, t)
    return u
def daheim():
    vorgarten(); licht_tag(); L = laden(); L.scale = (.62,)*3; L.location = (2.55,3.4,.05); L.rotation_euler = (0,.06,-.18); R = ruediger(2,.8); T_ = gelenk('Tuete'); quader((0,0,0),(.34,.20,.46),mat('tuete',(.70,.48,.26),.9),T_,.03); schrift('2',(0,-.11,0),.26,mat('tinte',AUBERGINE,.6),T_); St = staub(18); V = taube((1.7,3.0,2.62),-.3); V.scale = (1.2,)*3; K_ = statist((.55,.20,.36),(.55,.30,.10),haarform='bob'); K_.ort(3.3,1.55,.05,-.1); K_.w.scale = (.8,)*3; k = Kam(33)
    def u(t):
        q = raus(t,0,.22); L.location.z = .05+2.2*(1-q); d = sin((t-.2)*20)*math.exp(-(t-.2)*5) if t>.2 else 0; L.scale = (.62*(1+.06*d),.62,.62*(1-.09*d)); R.ort(-.15,-.2,.04,.10); R.steh(); R.arme[0].setze(STEH_L); R.arme[1].setze(((.40,0,1.24),(.62,-.30,1.05),(.55,-.62,1.10))); T_.location = (.55,-.40-.35,1.02); T_.rotation_euler = (0,.06*sin(t*6)*math.exp(-t),0); R.K.rotation_euler = (0,0,.55*(e(t,1.3,1.5)-e(t,2.2,2.4)))
        for i,(o,ph,u_,s) in enumerate(St): p = min(1,t/1.4); o.location = (2.5+u_*3.2*(.6+.6*p),1.7,.2+ph*.9*p); o.scale = (max(.001,s*1.7*(1-p)*(t>.15)),)*3
        k((.25,-7.6+.8*e(t,.2,3),1.7), (.75,0,1.62), 32, 0, stoss(t,.20,.16), t)
    return u
def eingefroren():
    vorgarten(); licht_tag(); L = laden(); L.scale = (.62,)*3; L.location = (2.55,3.4,.05); L.rotation_euler = (0,.06,-.18); R = ruediger(2,.4); R.ort(-.1,.1,.04,.05); Z = gelenk('Beutel'); quader((0,0,0),(1.35,.16,1.25),mat('eis',(.55,.78,.90),.25),Z,.07); quader((0,0,.68),(1.35,.10,.14),mat('klebe2',PETROL,.4),Z,.02); random.seed(1); [kugel((-.42+.28*(i%4),-.10,-.38+.26*(i//4)),(.15,.09,.12),mat('broetchen',(.62,.28,.07),.5),Z) for i in range(12)]; quader((0,-.17,.38),(.95,.02,.30),mat('papier',(.95,.87,.68),.9),Z,.01); schrift('BRÖTCHEN 2019',(0,-.185,.38),.125,mat('tinte',AUBERGINE,.6),Z); hand(Z,-.75,-.30); k = Kam(38,2.4)
    def u(t):
        q = raus(t,.35,.62); Z.location = mix((-2.0,-2.4,-.8),(-.10,-2.5,1.28),q); Z.rotation_euler = (0,-.5*(1-q)+.05*sin(t*8)*math.exp(-t),0); R.K.rotation_euler = (.25*e(t,.8,1.0),0,-.15); R.strähne.rotation_euler = (0,-1.2*e(t,1.3,1.9),0); k((0,-5.7+.35*e(t,.6,3),1.45), (.05,0,1.5), 38, 0, stoss(t,.60,.08), t, (0,-2.6+2.6*(t<.4),1.5))
    return u
SCHNITTE = plan([('01',7,auftrag('BRÖTCHEN!\n3 MINUTEN',takte=7)),('02',8,ampel),('K1',2,ritual(1,.95)),('03',3,zoom(1)),('04',7,moebelhaus),('05',5,teelichter),('06',9,bergab()),('07',10,bergab(True)),('08',6,waschstrasse),('09',8,schild),('K2',2,ritual(2,.95)),('10',3,zoom(2)),('11',5,aufprall),('12',10,rutscht),('13',10,schlange),('14',8,daheim),('15',9,eingefroren),('16',14,schluss('BIRNE!\nFLUR\n4 MINUTEN',takte=14))])
ORT = {'01':'VORGARTEN','02':'KREUZUNG','04':'MÖBELHAUS','05':'MÖBELHAUS','06':'BERGSTRASSE','07':'BERGSTRASSE','08':'WASCHANLAGE','09':'BÄCKEREI','11':'BÄCKEREI','12':'BERGSTRASSE','13':'BÄCKEREI, INNEN','14':'VORGARTEN','15':'VORGARTEN','16':'VORGARTEN'}
if __name__ == '__main__': haupt(SCHNITTE)
