"""Folge 1: Rüdiger bringt den Müll raus. Alle Einstellungen, Schnitte auf dem Musiktakt (126,95 BPM).
Aufruf: python folge_01.py <Ausgabeordner> <Höhe> <Samples> <Schrittweite> <Bildliste z.B. 0:1438 oder alle> [Teil/Teile]
Vorhandene Bilder werden übersprungen, ein Abbruch lässt sich also einfach fortsetzen."""
import sys, os, pathlib, time; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from bausteine import *
FPS = 24
T = lambda b: 0 if b == 0 else .36+.47263*b
sin, cos, pi = math.sin, math.cos, math.pi
def e(t, a, b): x = min(1, max(0, (t-a)/(b-a))); return x*x*(3-2*x)          # weich
def raus(t, a, b): x = min(1, max(0, (t-a)/(b-a))); return 1-(1-x)**3           # schnell los, weich an
def rein(t, a, b): x = min(1, max(0, (t-a)/(b-a))); return x**3
def mix(a, b, q): return tuple(x+(y-x)*q for x, y in zip(a, b))
class Kam:
    def __init__(s, brenn=35, blende=None): s.o = kamera((0,-5,1), (0,0,1), brenn, blende); s.c = s.o.data
    def __call__(s, ort, ziel, brenn=None, rolle=0, wackel=0, t=0, fokus=None):
        w = Vector((sin(t*71)+sin(t*113), sin(t*97), sin(t*83)+sin(t*131)))*wackel; s.o.location = Vector(ort)+w; r = (Vector(ziel)+w*.6-s.o.location).to_track_quat('-Z','Y').to_matrix().to_euler(); s.o.rotation_euler = r
        if rolle: s.o.rotation_euler.rotate_axis('Z', rolle)
        if brenn: s.c.lens = brenn
        if s.c.dof.use_dof: s.c.dof.focus_distance = (Vector(fokus or ziel)-s.o.location).length
STEH_R = ((.40,0,1.24),(.60,-.06,1.0),(.60,-.16,.74)); STEH_L = tuple((-x,y,z) for x,y,z in STEH_R)
GRIFF = ((.40,0,1.24),(.62,-.02,1.08),(.80,-.02,1.10))
def armmix(a, b, q): return tuple(mix(x, y, q) for x, y in zip(a, b))
def stoss(t, t0, a=.12): return a*math.exp(-(t-t0)*7) if t >= t0 else 0

# 1 Rüdiger trabt aus dem Haus an die Tonne
def s01():
    vorgarten(); licht_tag(); R = ruediger(0,.1); tonne((1.22,.05,.04)); V = taube((1.12,.02,1.255), -.5); k = Kam(37, 2.4)
    def u(t):
        q = raus(t, 0, 1.25); R.ort(-1+1.0*e(t,.55,1.2), 5.4-5.4*q, .04, 0)
        if t < 1.25: R.trab(t)
        else: R.steh(); R.w.scale = (1+.09*sin((t-1.25)*20)*math.exp(-(t-1.25)*6), 1, 1-.10*sin((t-1.25)*20)*math.exp(-(t-1.25)*6)); R.arme[1].setze(armmix(STEH_R, GRIFF, raus(t,1.25,1.5))); R.arme[0].setze(STEH_L); R.K.rotation_euler = (0,0,.35*e(t,1.4,1.6)-.35*e(t,1.9,2.1))
        V.location.z = 1.255+.10*max(0, sin((t-1.25)*12))*(1 if 1.25<t<1.52 else 0); V.rotation_euler[2] = -.5+(.5 if t>1.6 else 0)
        z = e(t, 0, 2.2); k(mix((.7,-6.6,.85),(.1,-4.7,1.35), z), mix((.0,1,1.2),(.32,0,1.42), z), 37, 0, stoss(t,1.25,.05), t, (R.w.location.x,R.w.location.y-.4,1.6))
    return u
# 2 Giselas Zettel knallt in die Kamera
def s02():
    vorgarten(); licht_tag(); R = ruediger(0,.1,arm_r=GRIFF); tonne((1.22,.05,.04)); Z = zettel('TONNE AN\nDIE STRASSE!\n8:00', .27); h = mat('haut_g',(.88,.56,.42),.42,sss=.1); kugel((-.80,-.03,-.42), (.17,.15,.17), h, Z); kugel((-.60,-.06,-.30), (.13,.06,.06), h, Z); schlauch([(-.9,.02,-.5),(-1.5,.2,-1.3),(-1.8,.3,-2.2)], .2, mat('kittel',AUBERGINE,.8), Z); k = Kam(38, 2.0)
    def u(t):
        q = raus(t, .0, .28); Z.location = mix((.4,-2.4,-1.2),(.03,-2.55,1.46), q); Z.rotation_euler = (0, .5*(1-q)-.05+.035*sin(t*9)*math.exp(-t), .1*(1-q)); k((0,-5.75+.5*e(t,.3,2),1.45), (.06,0,1.42), 38, .03*sin(t*2), stoss(t,.26,.09), t, (0,-2.6,1.5)); R.K.rotation_euler = (0,0,.2*sin(t*3))
    return u
# 3 Das Rad klemmt
def s03():
    vorgarten(); licht_tag(); R = ruediger(0,.1); B = tonne((1.22,.05,.04)); k = Kam(35, 2.8); R.ort(.28,.05,.04,.0)
    def u(t):
        r = sin(t*34)*(1 if (t%.42)<.27 else .1); B.rotation_euler = (.0,.05*r,.02*r); B.location.x = 1.22+.02*r; R.w.rotation_euler = (0,-.10-.05*r,0); R.arme[1].setze(((.40,0,1.24),(.55,-.10,1.08),(.66+.02*r,-.03,1.12))); R.arme[0].setze(((-.40,0,1.24),(-.2,-.5,1.12),(.42+.02*r,-.40,1.12))); R.beine[1].rotation_euler[0] = .25; R.beine[0].rotation_euler[0] = -.35
        R.K.rotation_euler = (.1,0,.35); q = e(t,0,.95); k(mix((3.5,-1.5,.55),(2.9,-1.0,.30),q), mix((1.0,.15,.75),(1.35,.25,.40),q), 27, .08, .008, t, (1.5,.27,.2))
    return u
def s03b():
    vorgarten(); licht_tag(); R = ruediger(0,.15,blick=(.5,-.35)); tonne((1.22,.05,.04)); k = Kam(44, 1.8)
    def u(t): R.K.rotation_euler = (.12*raus(t,0,.2),0,.28); k((-.3+.2*t,-2.5,1.7), (.05,0,1.82), 46, -.05, 0, t, (0,-.45,1.9))
    return u
# 4 Catchphrase: Zoom in drei Rucken
def s04():
    vorgarten(); licht_tag(); R = ruediger(0,.3,brauen=.1); tonne((1.22,.05,.04)); k = Kam(44, 1.6)
    def u(t):
        q = raus(t,.10,.20)*.33+raus(t,.42,.52)*.30+raus(t,.78,.90)*.9; R.K.rotation_euler = (-.04+.10*raus(t,.78,.9),.05*sin(t*5),.03); R.strähne.rotation_euler = (0,.35*sin(t*30)*math.exp(-abs(t-.85)*6),0); R.w.scale = (1,1,1-.03*sin(max(0,t-.8)*25)*math.exp(-max(0,t-.8)*5)); k((-.10*q,-2.7+.50*q,1.76+.06*q), (0,0,1.86+.05*q), 42+7*q, .04*(-1)**int(t/.35)*(1-q*.4), stoss(t,.80,.03), t, (0,-.45,1.9))
    return u
# Ritual: Knopf k
ORTE = {1:((.95,.62,.36),(.25,.50,.80)),2:((.70,.45,.36),(.30,.25,.42)),3:((.62,.72,.85),(.12,.35,.75)),4:((.01,.015,.05),(.03,.08,.22)),5:((.01,.01,.04),(.10,.03,.16)),6:((.10,.02,.0),(.02,.0,.03))}
def ritual(n, dauer):
    def bau():
        a, b = ORTE[n]; welt(a, .9 if n < 4 else 1.4, b); sonne((.9,-.2,-.6), 5.2 if n < 4 else 4); flaeche((2.4,-1.2,2.2), (0,-.4,1), 60, 1.5, (1,.55,.25) if n not in (4,5) else (.4,.6,1)); 
        if n > 3: sterne(500, 40)
        z = KNOPF_Z[n-1]; A = ruediger(n-1, n/6); C = ruediger(n, n/6); k = Kam(50, 2.0); p = dauer*.52; r = r_glatt(z)
        def u(t):
            zu = t >= p; A.zeige(not zu); C.zeige(zu); q = raus(t, 0, p*.75)-rein(t, p+.07, dauer+.05); druck = .05*max(0, 1-abs(t-p)/.09)
            for F in (A, C):
                F.arme[1].setze(((.40,0,1.24), mix((.75,-.35,.85),(.55,-.52,z+.03),q), mix((.85,-.7,.55),(.20,-r-.155+druck,z+.0),q))); F.arme[0].setze(((-.40,0,1.24),(-.62,-.1,.98),(-.62,-.2,.7)))
                d = sin((t-p)*38)*math.exp(-(t-p)*9) if zu else 0; F.w.scale = (1+.035*d,1+.035*d,1-.03*d); F.K.rotation_euler = (.12,0,0)
            s = (-1)**n; k((s*(.30-.25*t),-1.95+.42*raus(t,p-.05,p+.10),z+.22-.12*t), (0.02,-.4,z+.03), 44, s*(.10-.10*t), stoss(t,p,.022), t, (0,-r-.02,z))
        return u
    return bau
# 5 Durch vier Zäune
def s05():
    random.seed(2); welt((1,.86,.68),1.15,(.10,.42,.86)); sonne((.8,.25,.5)); bpy.ops.mesh.primitive_plane_add(size=160); fertig(bpy.context.object, mat('rasen',(.12,.30,.045),.95,'gras')); quader((0,30,.01),(1.5,90,.05),mat('gehweg',(.42,.36,.32),.9),bevel=0)
    B = tonne(); F = flammen(B, (0,-.35,.45), (0,-1,.05), 30, 2.4, .32, .26); BR = 15.0; pos = lambda t: -1.5+BR*t; tr = []; Zf = [(.92,.80,.60),(.85,.30,.12),(.02,.30,.34),(.92,.80,.60)]
    for i, y in enumerate((5.5,14,23,32)):
        m = mat('zaun%d'%i, Zf[i], .7); t0 = (y-pos(0)-.3)/BR
        for j in range(-13,14):
            x = j*.34; loch = abs(x) < .45; o = quader((x,y,.86 if not loch else .62),(.30,.07,1.7 if not loch else 1.24), m, bevel=.03)
            if loch: tr.append((o, t0, (.25*j,1.6,.5))); quader((x,y,1.5),(.30,.07,.42), m, bevel=.03)
        for h in (.35,1.42): 
            for s in (-1,1): quader((s*2.6,y+.06,h),(4.1,.06,.12), m, bevel=.02)
    for i, (x,y) in enumerate(((-6.5,8),(6.5,11),(-6.5,17),(6.8,20),(-6.5,27),(6.5,30),(-6.5,38),(6.5,42),(0,58))): haus(x,y,[(.80,.42,.24),(.85,.66,.38),(.55,.22,.20),(.35,.50,.52)][i%4], 4.4)
    for i in range(16):
        x = random.choice((-1,1))*random.uniform(2.2,3.6); kugel((x,random.uniform(2,44),.4), random.uniform(.4,.7), mat('laub0',(.10,.26,.05),.9))
    D = truemmer(tr, 4, 9); k = Kam(28)
    G = ruediger(1,.2); 
    def u(t):
        y = pos(t); B.location = (.10*sin(t*19),y,.03+.09*abs(sin(t*23))); B.rotation_euler = (-.16,.10*sin(t*17),.06*sin(t*13)); F(t); D(t); G.ort(.95,y-1.0-.0*t,0,pi+.0); G.trab(t,4.2); n = sum(stoss(t,(q-1.2)/BR,.10) for q in (5.5,14,23,32))
        k((-.75+.4*sin(t*2.2),y-5.6+.9*sin(t*2),2.15+.35*sin(t*3)), (.15,y+3.5,.75), 27, .10*sin(t*3.1), n+.02, t)
    return u
# 7 Mitfahrt durch die Stadt
def s07():
    random.seed(8); welt((1,.80,.60),1.1,(.10,.40,.85)); sonne((.85,.1,-.5)); bpy.ops.mesh.primitive_plane_add(size=260); fertig(bpy.context.object, mat('asphalt',(.075,.075,.09),.75)); W = gelenk('Stadt'); x = -14
    fs = [(.75,.30,.18),(.85,.62,.34),(.10,.34,.38),(.55,.24,.36),(.80,.48,.30),(.36,.40,.55)]
    i = 0
    while x < 112: b = random.uniform(3,4.6); hochhaus(x+b/2, 8.2, b, random.uniform(6,12), fs[i%6], W); x += b+.25; i += 1
    for j in range(42): quader((-14+j*3,2.4,.012),(1.5,.14,.01), mat('strich',(.85,.80,.68),.7), W, 0)
    quader((50,5.3,.08),(140,2.4,.16), mat('gehweg',(.42,.36,.32),.9), W, .02)
    for j in range(22): X = -10+j*5.6; zylinder((X,4.4,1.8),.06,3.6,mat('laterne',(.03,.05,.06),.4),W); kugel((X,4.4,3.65),.2,mat('lampe',(.95,.85,.6),.3),W)
    for j in range(9):   # parkende Autos ohne Vorbild
        X = -4+j*12.5; m = mat('auto%d'%(j%3),((.75,.16,.05),(.90,.78,.55),(.03,.28,.33))[j%3],.25); quader((X,3.5,.55),(2.6,1.2,.55),m,W,.2); quader((X+.1,3.5,1.0),(1.4,1.05,.55),mat('glas',(.03,.09,.14),.08),W,.2)
        for s in (-.8,.8): zylinder((X+s,2.92,.3),.3,.16,mat('dunkel',DUNKEL,.15),W,(pi/2,0,0),.04)
    zylinder((62.2,2.0,.9),.10,1.8,mat('laterne',(.03,.05,.06),.4),W); quader((62.2,1.95,2.0),(.75,.6,.95),mat('blitzer',ORANGE,.4),W,.06); kugel((62.2,1.70,2.12),.15,mat('glas',(.03,.09,.14),.08),W); kugel((62.2,1.70,1.80),.10,mat('knopf',ORANGE,.22),W)
    R = ruediger(2,.35); B = tonne(); F = flammen(B,(0,0.42,.2),(0,1,.25),34,2.6,.30,.22); k = Kam(30)
    def u(t):
        W.location.x = -26*t; B.location = (1.05+.35*sin(t*2.4),0,.05+.07*abs(sin(t*21))); B.rotation_euler = (.0,-.0,pi/2); B.rotation_euler[0] = -.22+.06*sin(t*25); F(t)
        R.ort(-1.05+.3*sin(t*1.7+1),-.15,0,pi/2); R.trab(t,4.4,.24); R.K.rotation_euler[2] += -.35*e(t,1.5,1.8)+.35*e(t,2.5,2.7)
        k((-.9+1.5*e(t,0,3.3),-6.4+.8*e(t,.5,3),1.0+.5*sin(t*1.4)), (.05,0,1.15), 30, .07*sin(t*2), .012, t)
    return u
# 8 Ruhe 1: Pause im Müllauto
def s08():
    welt((1,.86,.68),1.0,(.2,.5,.9)); sonne((.7,.3,2.6),4); flaeche((0,-3,2.6),(0,0,1.5),110,2.5,(1,.85,.68)); inn = mat('kabine',(.03,.17,.19),.7); po = mat('polster',(.16,.05,.13),.85)
    for x,z,b,h in ((0,.55,5,1.5),(0,4.15,5,.7),(-2.05,2.5,.8,2.6),(2.05,2.5,.8,2.6)): quader((x,.95,z),(b,.12,h),inn,bevel=.04)
    quader((0,.50,1.0),(3,.3,1.5),po,bevel=.12); quader((0,-.75,.55),(3.6,.7,.35),mat('brett',(.05,.03,.05),.6),bevel=.1); schlauch([(1.15,.88,3.8),(1.15,.80,3.5)],.012,po); L = kugel((1.15,.78,3.36),(.13,.03,.17),mat('duft',(.10,.40,.08),.7))
    bpy.ops.mesh.primitive_plane_add(size=80,location=(0,40,.0)); fertig(bpy.context.object, mat('asphalt',(.075,.075,.09),.75)); [haus(-9+6.2*i,15,[(.80,.42,.24),(.85,.66,.38),(.55,.22,.20)][i%3],4.6) for i in range(4)]
    A = statist((.95,.26,.03),(.95,.26,.03),haarform='muetze',dick=1.15); C = statist((.95,.26,.03),(.30,.16,.08),haut=(.42,.21,.11),haarform='kurz',dick=1.0,groesse=1.04); A.w.location = (-.66,-.05,.30); C.w.location = (.66,-.05,.26); BR = mat('brot',(.60,.32,.12),.9); W2 = mat('kaese',(.95,.65,.15),.6); br = []
    for F in (A,C): g = gelenk('Brot'); quader((0,0,.03),(.34,.2,.06),BR,g,.025); quader((0,0,-.03),(.34,.2,.06),BR,g,.025); quader((0,0,0),(.36,.22,.02),W2,g,.004); br.append(g)
    B = tonne(); Fl = flammen(B,(0,0,.5),(1,0,.1),40,3.2,.42,.34); R = ruediger(2,.35); k = Kam(36)
    def u(t):
        for i,F in enumerate((A,C)):
            z = .03*abs(sin(t*9+i)); s = e((t+i*.9)%2.2,.2,.45)-e((t+i*.9)%2.2,.9,1.15)
            if i == 0 and t > 1.55: s = 0
            h = mix((.10,-.62,1.12),(.03,-.60,1.47),s); 
            for a in F.arme: a.setze(((a.s*.38,0,1.16),(a.s*.56,-.35,.98),(a.s*.17+.0,h[1]+.05,h[2])))
            br[i].location = Vector(F.w.location)+Vector((0,h[1]-.06,h[2]+.05)); br[i].rotation_euler = (.5,0,0); F.K.rotation_euler = (.05*sin(t*9+i),0,0)
        A.K.rotation_euler = (0,0,2.0*e(t,1.45,1.62)-2.0*e(t,2.05,2.2)-.55*e(t,2.35,2.5)); C.K.rotation_euler[2] = .10*sin(t*16)*(e(t,3.35,3.4)-e(t,3.95,4.0))
        B.location = (6-13*max(0,t-1.0),3.2,2.75+.2*sin(t*8)); B.rotation_euler = (0,-9*t,0) if False else (0,.5,0); Fl(t); R.ort(6-6.5*max(0,t-1.60),3.2,1.35,-pi/2); R.trab(t,4.2); L.rotation_euler = (0,.25*sin(t*4)+stoss(t,1.3,.6)*sin(t*20),0); k((0,-4.9+.5*e(t,0,4.2),2.25), (0,0,2.18), 36, 0, stoss(t,1.38,.035), t)
    return u
# 10 Rampe, Wolken, steckt fest
def wolke(x,y,z,s,seed=0):
    random.seed(seed); g = gelenk('Wolke',None,(x,y,z)); m = mat('wolke',(.95,.93,.92),1); [kugel((random.uniform(-1.3,1.3)*s,random.uniform(-.5,.5)*s,random.uniform(-.25,.35)*s), random.uniform(.45,.8)*s, m, g) for _ in range(11)]; return g
def s10():
    welt((.85,.90,.95),1.1,(.06,.34,.85)); sonne((.8,-.2,-.6)); bpy.ops.mesh.primitive_plane_add(size=160); fertig(bpy.context.object, mat('rasen',(.12,.30,.045),.95,'gras')); kugel((1.5,9,-3.4),(9,6,5.2),mat('huegel',(.15,.36,.05),.95,'gras')); [haus(-7+4.7*i,17+i%2*2,[(.80,.42,.24),(.85,.66,.38)][i%2],3) for i in range(4)]
    W = wolke(.4,6,13,1.7,3); [wolke(x,y,z,s,i) for i,(x,y,z,s) in enumerate(((-4.6,11,10.5,1.2),(5,12,12,1.3),(-3.4,9,16.5,1.4),(5.5,9,17,1.2)))]; B = tonne(); F = flammen(B,(0,0,.05),(0,0,-1),40,4.0,.38,.34); k = Kam(27)
    def u(t):
        q = raus(t,.10,.85); d = 1 if t < .72 else 0; B.location = mix((-3.2,5.4,.4),(.4,5.2,12.3),q); B.rotation_euler = (0,.7*(1-q)+.12*sin((t-.8)*26)*math.exp(-max(0,t-.8)*2.2)*(t>.8),3*(1-q)); B.scale = (1.5,)*3; F(t, 1-.6*e(t,.8,1.2)); s = sin((t-.75)*22)*math.exp(-(t-.75)*3.5) if t>.75 else 0; W.scale = (1+.16*s,1+.16*s,1-.18*s)
        z = e(t,.08,.75); k(mix((-.6,-7,1.0),(-.3,-5.5,8.2),z), mix((-1.0,6,2.2),(.4,5.6,12.6),z), 30, .14*sin(t*2.2), stoss(t,.76,.16)+.015, t)
    return u
# 11 Klappleiter bis über die Wolken
def leiter(n=260, h=.34, b=.30):
    g = gelenk('Leiter'); m = mat('leiter',(.80,.62,.36),.35); v, f = [], []
    def q(x0,x1,y0,y1,z0,z1):
        k = len(v); v.extend([(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)]); f.extend([(k,k+1,k+3,k+2),(k+4,k+6,k+7,k+5),(k,k+4,k+5,k+1),(k+2,k+3,k+7,k+6),(k,k+2,k+6,k+4),(k+1,k+5,k+7,k+3)])
    for s in (-1,1): q(s*b-.03,s*b+.03,-.03,.03,0,n*h)
    for i in range(n): q(-b,b,-.022,.022,i*h+.15,i*h+.20)
    o = netz(v,f,m,g); o.data.shade_flat(); [quader((0,0,i*h*8),(.72,.10,.14),mat('knopf',ORANGE,.22),g,.02) for i in range(n//8)]; return g
def s11():
    bg = welt((1,.86,.68),1.15,(.10,.42,.86)); vorg = None; sonne((.8,-.2,-.6)); bpy.ops.mesh.primitive_plane_add(size=160); fertig(bpy.context.object, mat('rasen',(.12,.30,.045),.95,'gras')); [haus(-7.5+5*i,14,[(.80,.42,.24),(.85,.66,.38),(.55,.22,.20)][i%3],3.6) for i in range(4)]; random.seed(3)
    [wolke(random.uniform(-6,6),random.uniform(5,11),z,random.uniform(1,1.7),i) for i,z in enumerate((9,12,14.5,17,20,25,30,36,42,49,56))]; st = sterne(1100,120); stm = st.data.materials[0].node_tree.nodes['Emission'] if 'Emission' in st.data.materials[0].node_tree.nodes else next(n for n in st.data.materials[0].node_tree.nodes if n.type=='EMISSION'); ramp = next(n for n in bg.id_data.nodes if n.type=='VALTORGB').color_ramp.elements
    R = ruediger(3,.5); L = leiter(); k = Kam(30)
    def u(t):
        h = 1.2+.6*int(t/.12) if t < .72 else 5+rein(t,.72,2.6)*75+(t-.72)*6; L.location = (.55,-.70,h-88.4); kl = t > 1.25; zc = 0 if not kl else rein(t,1.25,2.95)*62+(t-1.25)*3
        if not kl: R.ort(0,0,0,0); R.steh(); r = .06*sin(t*52); [a.setze(((a.s*.40,0,1.24),(a.s*.52,-.35,1.0),(a.s*.26+.50,-.52,1.0+.18*sin(t*26+a.s)))) for a in R.arme]; R.K.rotation_euler = (-.55*e(t,.5,.8),0,0)
        else: R.ort(.55,-1.26,zc+.2,pi); R.trab(t,5,.0,False); [a.setze(((a.s*.40,0,1.24),(a.s*.48,-.25,1.45),(a.s*.22,-.42,1.65+.22*sin(t*32+a.s)))) for a in R.arme]
        c = max(0, zc-.3*e(t,1.25,1.7)); d = .30*e(zc,14,50); ramp[0].color = (*mix((1,.86,.68),(.02,.05,.16),d),1); ramp[1].color = (*mix((.10,.42,.86),(.002,.003,.012),d),1); stm.inputs[1].default_value = 0
        z = 1.3+c+.0*h; k(mix((.9,-6.2,1.0+c),(1.9,-6.4,-.3+c),e(t,1.0,1.7)), (.35,0,1.5+c+1.6*e(t,.5,.9)-.9*e(t,1.3,2)), 29, .12*sin(t*1.8), .012+.02*e(t,1.3,2), t)
    return u
# 15 Ruhe 2: Ebbe
def s15():
    welt((1,.80,.62),1.1,(.22,.48,.78)); sonne((1.0,.15,.5),4.8); bpy.ops.mesh.primitive_plane_add(size=300); fertig(bpy.context.object, mat('sand',(.62,.42,.22),.95,'gras')); wm = mat('wasser',(.015,.20,.26),.08); Wz = quader((0,81,-.42),(200,160,1.0),wm,bevel=.25); nass = quader((0,60,.004),(200,122,.01),mat('nass',(.30,.19,.10),.35),bevel=0)
    A = statist((.90,.62,.08),(.90,.62,.08),haarform='muetze',dick=1.05); A.w.location = (-.25,0,.05); quader((-.25,.18,.42),(.8,.7,.08),mat('kittel',AUBERGINE,.8),bevel=.02); quader((-.25,.52,.85),(.8,.07,.8),mat('kittel',AUBERGINE,.8),bevel=.02)
    for x in (-.6,.1): zylinder((x,-.1,.2),.03,.42,mat('griff',(.05,.05,.06),.3)); zylinder((x,.5,.2),.03,.42,mat('griff',(.05,.05,.06),.3))
    A.w.rotation_euler[2] = .25
    for b in A.beine: b.rotation_euler[0] = -1.2
    buch = gelenk('Kalender',None,(-.35,-.70,1.13)); [quader((s*.16,0,0),(.32,.44,.02),mat('papier',(.95,.87,.68),.9),buch,.004,(0,-s*.25,0)) for s in (-1,1)]; buch.rotation_euler = (.75,0,.2); st = zylinder((0,0,0),.017,.34,mat('knopf',ORANGE,.22),rot=(.5,.3,0))
    rute = schlauch([(.45,.3,.4),(.9,2.0,1.9),(1.15,3.4,2.3)],[.022,.014,.006],mat('stamm',(.13,.055,.03),.9)); schw = kugel((1.15,3.6,.2),(.09,.09,.09),mat('knopf',ORANGE,.22)); quader((.45,.3,.3),(.05,.05,.6),mat('griff',(.05,.05,.06),.3))
    boot = gelenk('Boot',None,(2.4,10.5,.35)); kugel((0,0,0),(1.3,.55,.42),mat('rot',(.62,.09,.04),.5),boot); zylinder((0,0,1.3),.045,2.4,mat('stamm',(.13,.055,.03),.9),boot); netz([(0.05,0,.55),(1.1,0,.6),(.05,0,2.4)],[(0,1,2)],mat('segel',(.92,.86,.74),.9),boot); V = taube((1.35,1.0,.0),-.6); V.scale = (1.4,)*3; fi = [(kugel((x,y,.08),(.22,.08,.06),mat('fisch',(.35,.50,.58),.2)),i) for i,(x,y) in enumerate(((1.6,4.2),(.7,6),(2.3,7),(-1.2,5)))]
    k = Kam(34)
    def u(t):
        q = rein(t,.45,1.35); Wz.location.y = 81+95*q; Wz.location.z = -.42+.03*sin(t*4)-.25*q; w = sin(t*4)*.05*(1-q); boot.rotation_euler = (0,w+1.05*e(t,1.0,1.35)+.07*sin((t-1.35)*18)*math.exp(-(t-1.35)*4)*(t>1.35),0); boot.location.z = .35-.05*e(t,1,1.3); schw.location = (1.15,3.6,.55+.04*sin(t*5)-.45*e(t,.6,.8))
        for o,i in fi: s = (t>.9); o.scale = (.22,.08,.06) if s else (.001,)*3; o.location.z = .07+.30*max(0,sin((t-.9)*9+i*1.7))*s; o.rotation_euler = (0,.7*sin(t*17+i),i)
        A.K.rotation_euler = (.25-.30*e(t,1.45,1.6)+.38*e(t,2.0,2.15),0,-.35+.9*(e(t,1.45,1.6)-e(t,2.0,2.15))); s = .05*sin(t*34)*(2.25<t<2.75 or 2.85<t<3.2); A.arme[0].setze(((-.36,0,1.16),(-.5,-.30,.98),(-.24,-.55,.98))); h = (.16+s,-.58,1.05+.5*s); A.arme[1].setze(((.36,0,1.16),(.52,-.32,1.02),h)); st.location = Vector((-.25,0,.05))+Vector((h[0]-.02,h[1]-.16,h[2]+.09))
        V.rotation_euler = (0,0,-.6+.9*e(t,1.6,1.7)); k((.15,-4.7+.3*e(t,0,3.3),1.75), (.35,3,1.55), 33)
    return u
def haendig(i): g = kugel((0,0,0),(.17,.17,.17),mat('laub0',(.10,.26,.05),.9)); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return g
# 9 Skischanze: Die Tonne rast auf die Kamera zu und hebt ab
def berge(): [netz([(x-r,y,-1),(x,y-r,-1),(x+r,y,-1),(x,y+r,-1),(x,y,h)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat('berg',(.34,.40,.50),.95)) and netz([(x-r*.36,y,h*.64-.36),(x,y-r*.37,h*.64-.36),(x+r*.36,y,h*.64-.36),(x,y+r*.36,h*.64-.36),(x,y,h+.12)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat('schnee',(.90,.93,.97),.8)) for x,y,r,h in ((-20,62,15,21),(3,72,18,27),(24,60,14,19))]
def tannen(liste):
    for x,y,s in liste: zylinder((x,y,.4*s),.14*s,.9*s,mat('stamm',(.13,.055,.03),.9)); [kugel((x,y,(1.0+.62*i)*s),((.95-.24*i)*s,(.95-.24*i)*s,.5*s),mat('tanne',(.03,.17,.09),.9)) for i in range(3)]
def s_schanze():
    welt((.90,.93,.98),1.15,(.10,.40,.86)); sonne((.9,.15,.5)); bpy.ops.mesh.primitive_plane_add(size=300); fertig(bpy.context.object, mat('schnee',(.90,.93,.97),.8,'gras')); berge(); random.seed(4); tannen([(s*random.uniform(4.2,9),random.uniform(2,30),random.uniform(1.1,2)) for s in (-1,1) for _ in range(9)])
    bahn = lambda q: ((1-q)*30, 1.9+13.5*(1-q)**1.9-.35*math.exp(-((q-.86)/.10)**2))
    P = [bahn(i/40) for i in range(41)]; v = [(x,y,z) for y,z in P for x in (-1.5,1.5)]; netz(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(40)],mat('eis',(.72,.86,.96),.3))
    for s in (-1,1): schlauch([(s*1.55,y,z+.16) for y,z in P[::4]],[.15]*11,mat('knopf',ORANGE,.22)); [quader((s*1.4,P[i][0],P[i][1]/2-.1),(.16,.16,P[i][1]),mat('holz',(.42,.20,.09),.8),None,.02) for i in range(2,41,5)]
    B = tonne(); B.scale = (1.35,)*3; F = flammen(B,(0,.42,.4),(0,1,.15),34,2.8,.34,.26); R = ruediger(4,.5); k = Kam(28); Sch = [(kugel((0,0,0),.1,mat('schnee',(.90,.93,.97),.8)),random.uniform(-1.6,1.6),random.uniform(.6,2.4),random.uniform(.05,.16)) for _ in range(26)]
    def ort(t, t0):
        if t < t0: y, z = bahn(max(0,1-((t0-t)/t0)**.8*.80)); y2, z2 = bahn(min(1,1-(max(0,t0-t-.03)/t0)**.8*.80)); return y, z, math.atan2(z2-z, max(.05,y-y2))
        f = t-t0; return -13*f, 1.9+9.5*f-3.2*f*f, .6
    def u(t):
        y,z,n = ort(t,1.02); B.location = (.12*sin(t*13),y,z+.05); B.rotation_euler = (-n-.25*(t>1.02)-3*max(0,t-1.02),0,.12*sin(t*17)); F(t)
        y,z,n = ort(t,1.32); R.ort(.1*sin(t*9),y,z,0); R.trab(t,5,.10); R.w.rotation_euler[0] = -n*.6
        for o,x,v_,s in Sch: f = t-1.02; o.location = (x*(1+f),-1-9*f*v_*.5,2+v_*3*f-6*f*f); o.scale = (s if f>0 else .001,)*3
        z = e(t,.75,1.5); k((1.0,-6.6,1.5), mix((0,14,5.2),(0,-2.6,6.6),z), mix((34,),(24,),z)[0], .10*sin(t*3), .018+stoss(t,1.02,.12), t)
    return u
# 9b Die Jury
def s_jury():
    welt((.90,.93,.98),1.15,(.10,.40,.86)); sonne((.85,-.1,-.5)); bpy.ops.mesh.primitive_plane_add(size=300); fertig(bpy.context.object, mat('schnee',(.90,.93,.97),.8,'gras')); berge(); tannen([(-3.6,5,1.7),(3.4,6,1.9),(-1.7,9,1.6),(1.9,10,1.7)])
    J = []; 
    for i,(x,ja,ha,fo) in enumerate(((-1.0,(.06,.30,.34),(.62,.60,.58),'kurz'),(0,(.62,.09,.04),(.25,.10,.03),'muetze'),(1.0,(.45,.16,.36),(.10,.05,.03),'kurz'))):
        A = statist(ja,ha,haarform=fo,dick=1+.12*(i==1)); A.w.location = (x,.35,.12); schlauch([(x-.3,.05,1.30),(x,-.06,1.20),(x+.3,.05,1.30)],[.10,.12,.10],mat('schal%d'%i,((.9,.55,.1),(.05,.33,.42),(.85,.80,.65))[i],.9)); T_ = gelenk('Karte',None,(x,-.42,.5)); quader((0,0,0),(.78,.04,.60),mat('papier',(.95,.87,.68),.9),T_,.03); schrift(('9,5','9,5','6,0')[i],(0,-.03,0),.36,mat('stift',(.10,.03,.10),.8),T_); quader((0,.02,-.42),(.06,.04,.3),mat('stamm',(.13,.055,.03),.9),T_); J.append((A,T_,x))
    quader((0,-.25,.52),(3.3,.5,1.0),mat('kittel',AUBERGINE,.8),None,.05); quader((0,-.27,1.04),(3.45,.62,.08),mat('papier',(.95,.87,.68),.9),None,.03); schrift('JURY',(0,-.52,.55),.42,mat('knopf',ORANGE,.22)); k = Kam(33)
    def u(t):
        b = e(t,0,.42)
        for i,(A,T_,x) in enumerate(J):
            A.K.rotation_euler = (-.35*(1-e(t,.45,.6)),0,(1.0-2.0*b)*(1-e(t,.45,.62))+.5*(i==0)*e(t,1.35,1.5)*1+(-.6*(i==1)*0)); h = raus(t,.60+.14*i+.22*(i==2),.78+.14*i+.22*(i==2)); T_.location = (x*.98,.02,.45+2.05*h+.02*sin(t*12+i)); T_.rotation_euler = (0,.06*sin(t*9+i),0)
            for a in A.arme: a.setze(armmix(((a.s*.37,0,1.16),(a.s*.52,-.10,.98),(a.s*.20,-.02,.80)),((a.s*.37,0,1.16),(a.s*.60,-.08,1.55),(a.s*.34,-.04,2.16)),h))
            if i < 2: A.K.rotation_euler[2] += (-.75 if i == 0 else -.8)*e(t,1.42,1.55)-.5*(i==0)*e(t,1.35,1.5)
        k((0,-7.7+.7*e(t,.2,1.9),1.65), (0,0,1.62), 33, .02*sin(t*3), stoss(t,.62,.03), t)
    return u
# 12 Reihe zwölf
def s_flug():
    welt((.85,.92,1),1.3,(.10,.42,.90)); sonne((.9,.1,.3),5); flaeche((-1.8,-4.5,3.6),(0,0,1.4),260,2.5,(1,.88,.72)); cx, cz, a, b = .62, 1.95, .70, .92
    v, f = [], []; n = 64
    for i in range(n):
        w = 2*pi*i/n; c, s = cos(w), sin(w); se = lambda q,m: math.copysign(abs(q)**m, q); m = max(abs(c),abs(s)); v += [(cx+a*se(c,.62),.95,cz+b*se(s,.62)),(cx+7*c/m,.95,cz+7*s/m)]
    for i in range(n): j = (i+1)%n; f.append((2*i,2*i+1,2*j+1,2*j))
    netz(v,f,mat('kabine',(.82,.80,.76),.7)); R_ = [v[2*i] for i in range(0,n,2)]; schlauch([(x,.90,z) for x,_,z in R_]+[(R_[0][0],.90,R_[0][2])],[.085]*33,mat('rahmen',(.93,.91,.87),.5)); quader((cx,.85,cz+.80),(1.3,.05,.34),mat('rahmen',(.93,.91,.87),.5),None,.05)
    schrift('12 A',(-1.0,.92,2.9),.30,mat('kittel',AUBERGINE,.8)); quader((-.75,.55,.75),(1.35,.35,2.35),mat('sitz',(.03,.16,.24),.8),None,.16); quader((-.75,.10,.28),(1.35,.9,.3),mat('sitz',(.03,.16,.24),.8),None,.12); quader((-.75,.36,1.72),(.95,.10,.42),mat('papier',(.95,.87,.68),.9),None,.05)
    A = statist((.55,.60,.20),(.30,.13,.05),dick=1.05); A.w.location = (-.75,-.05,.10); quader((-.45,-.95,.88),(1.7,.55,.06),mat('rahmen',(.93,.91,.87),.5),None,.03); G = gelenk('Glas',None,(-.4,-.85,1.1)); zylinder((0,0,0),.10,.26,mat('saft',(.70,.03,.01),.2),G); zylinder((0,0,.15),.105,.06,mat('rahmen',(.93,.91,.87),.5),G); zylinder((.03,0,.24),.012,.34,mat('knopf',ORANGE,.22),G,(0,.25,0))
    [wolke(x,y,z,s,i) for i,(x,y,z,s) in enumerate(((-3,22,-3.5,2.4),(5,20,-2.5,2.2),(1,30,-3,3),(8,28,4,1.6)))]; R = ruediger(4,.6); L = leiter(80); L.rotation_euler = (0,0,pi/2); k = Kam(32); fl = flaeche((1,-1,6),(1,3.6,2),300,3,(1,.95,.85)); 
    def u(t):
        z = -2.6+3.05*raus(t,.35,1.15)+.0*t+4.2*rein(t,2.15,2.9); kl = 1 if (t < 1.1 or t > 2.1) else 0; R.ort(.48,3.3,z,pi/2); L.location = (1.20,3.3,-12-0*t)
        R.trab(t if kl else 1.1,4.6,0,False); [q.setze(((q.s*.40,0,1.24),(q.s*.46,-.32,1.42),(q.s*.20,-.62,1.58+.18*sin(t*30+q.s)*kl))) for q in R.arme]; R.K.rotation_euler = (.0,0,-1.45*e(t,.95,1.2)+1.45*e(t,2.05,2.2))
        n = .22*sin((t-1.45)*pi/.3) if 1.45 < t < 1.75 else 0; R.K.rotation_euler[0] += n
        A.K.rotation_euler = (.12*(1-e(t,.9,1.1)),0,1.15*(e(t,.95,1.15)-e(t,2.45,2.65))); tr = e(t,2.75,3.05); h = mix((.30,-.78,1.02),(.10,-.66,1.27),tr); A.arme[1].setze(((.36,0,1.16),(.55,-.35,.95),h)); A.arme[0].setze(((-.36,0,1.16),(-.55,-.35,.95),(-.25,-.80,.90))); G.location = Vector(A.w.location)+Vector((h[0]-.0,h[1]-.13,h[2]+.02)); G.rotation_euler = (.25*tr,0,.0)
        k((-.05,-6.1+.35*e(t,0,3.7),1.95), (-.02,0,1.72), 34, .025*sin(t*2.2), .006, t)
    return u
# 13 Ein sanfter Tritt
def s_tritt():
    welt((.80,.90,1),1.25,(.05,.32,.85)); sonne((.8,-.15,-.5)); bpy.ops.mesh.primitive_plane_add(size=900, location=(0,0,-70)); fertig(bpy.context.object, mat('wasser',(.015,.20,.26),.15)); W = wolke(-.5,1.0,-1.25,1.9,3); wolke(-2.6,2.2,-1.0,1.5,5); [wolke(x,y,z,s,i) for i,(x,y,z,s) in enumerate(((5.5,16,3,1.7),(-6,14,-4,1.8),(6.5,10,-12,2),(-3,12,-20,2.4),(4,9,-30,2)))]
    R = ruediger(4,.7); L = leiter(36); L.location = (-2.05,-.35,-10.9); B = tonne(); F = flammen(B,(0,0,1.0),(0,0,1),32,2.4,.32,.26); k = Kam(30)
    def u(t):
        a = -.9*e(t,.12,.40)+2.4*raus(t,.42,.52)-1.5*e(t,.7,1.0); R.ort(-.72,-.35,.12,pi/2); R.steh(); R.beine[1].rotation_euler[0] = -a; R.w.rotation_euler[0] = .16*sin(a); f = max(0,t-.47)
        B.location = (.25+2.0*f/(1+.7*f),-.35-.5*f,.20+3.4*f-13*f*f); B.rotation_euler = (2.2*f,(5*f if f<.6 else 3+1.2*(f-.6)),0); F(t,e(t,.6,.8)); R.K.rotation_euler = (.45*e(t,.75,1.0),0,-.55*(1-e(t,.7,.85))); W.scale = (1,1,1-.06*sin(f*22)*math.exp(-f*5)*(f>0))
        z = e(t,.62,1.4); k(mix((.3,-6.0,1.7),(.2,-5.4,3.6),z), mix((-.15,0,1.05),(1.0,-.6,-2.6),z), 30, -.12*sin(t*2)*z, stoss(t,.47,.12), t)
    return u
# 14 Einschlag in der Nordsee
def fisch(e_=None, ort=(0,0,0), s=1):
    g = gelenk('Fisch',e_,ort); m = mat('fischblau',(.10,.42,.55),.25); kugel((0,0,0),(.30*s,.10*s,.13*s),m,g); netz([(-.26*s,0,0),(-.50*s,0,.17*s),(-.43*s,0,0),(-.50*s,0,-.17*s)],[(0,1,2),(0,2,3)],m,g)
    for y in (-1,1): kugel((.17*s,y*.082*s,.045*s),.035*s,mat('weissauge',(.95,.93,.88),.3),g); kugel((.185*s,y*.108*s,.047*s),.018*s,mat('dunkel',DUNKEL,.15),g)
    return g
def s_einschlag():
    welt((1,.82,.64),1.15,(.16,.45,.82)); sonne((1.0,.15,.5),5); wm = mat('wasser',(.015,.20,.26),.08); gi = mat('gischt',(.88,.95,.97),.7); random.seed(5); n = 60; g = 64; v = [((i/n-.5)*g,(j/n)*g-8,0) for j in range(n+1) for i in range(n+1)]; o = netz(v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],wm); o.shape_key_add(name='Basis'); Z0 = (0,6)
    r = lambda x,y: math.hypot(x-Z0[0],y-Z0[1]); S1 = o.shape_key_add(name='Welle'); S2 = o.shape_key_add(name='Ring')
    for i,(x,y,z) in enumerate(v): d = r(x,y); S1.data[i].co.z = .10*sin(x*1.3+y*.6)+.08*sin(y*1.9-x*.5); S2.data[i].co.z = 2.6*math.exp(-((d-5.2)/1.5)**2)-2.4*math.exp(-(d/3.2)**2)
    B = tonne(); B.scale = (1.5,)*3; F = flammen(B,(0,0,1.0),(0,0,1),38,4.5,.42,.36); boot = gelenk('Boot',None,(-2.3,9,.3)); kugel((0,0,0),(1.0,.45,.36),mat('rot',(.62,.09,.04),.5),boot); netz([(0.05,0,.4),(.9,0,.45),(.05,0,2.0)],[(0,1,2)],mat('segel',(.92,.86,.74),.9),boot); zylinder((0,0,1),.04,2,mat('stamm',(.13,.055,.03),.9),boot)
    Tr = [(kugel((0,0,0),(1,1,1),gi if i%3 else wm),random.uniform(0,2*pi),random.uniform(.4,3.6),random.uniform(7,17),random.uniform(.12,.42)) for i in range(150)]; Fi = [(fisch(None,(0,0,-9),1.5),w,vz) for w,vz in ((-.6,11),(2.8,12.5),(4.3,10))]; k = Kam(28)
    def u(t):
        q = t/.46; B.location = (2.6*(1-q),6+1.5*(1-q),17*(1-q)-.6) if t < .5 else (0,6,-9); B.rotation_euler = (0,.15,0); F(t,1 if t<.48 else 0); f = max(0,t-.46); S1.value = 1; S2.value = raus(t,.46,1.2)*(1+.1*sin(t*9)); boot.location = (-2.3-2.2*f,9+1.5*f,.3+5.4*f-4.4*f*f); boot.rotation_euler = (0,-1.4*f,0)
        for p,w,vr,vz,s in Tr: p.location = (cos(w)*vr*f*1.15,6+sin(w)*vr*f*1.15,vz*f-9*f*f-.2); p.scale = ((s*(1.35+1.4*f)) if f>0 else .001,)*3
        for p,w,vz in Fi: p.location = (cos(w)*2.1*f,4.6+sin(w)*1.4*f,vz*f-8.5*f*f-.5); p.rotation_euler = (0,6*f,w)
        k(mix((.9,-9.5,2.3),(-.5,-8.6,2.9),e(t,0,1.9)), mix((.9,6,6.0),(0,6,4.3),e(t,.15,.6)), 29, .05*sin(t*2), stoss(t,.46,.38)+.01, t)
    return u
# 16 Die Nordsee kommt mit
def riesenwelle():
    g = gelenk('Welle'); random.seed(2); prof = [(-30,.02),(-9,.05),(-6,.25),(-3.6,.8),(-1.8,1.9),(-.5,3.5),(.35,5.4),(.55,7.2),(.1,8.5),(-.8,9.2),(-1.7,9.2),(-2.2,8.75),(-1.7,9.55),(-.5,10.0),(1.4,9.7),(4,8.2),(9,5.6),(18,4.6),(60,4.4)]; pf = []
    for i in range(len(prof)-1): pf += [(mix(prof[i],prof[i+1],j/4)) for j in range(4)]
    xs = [(-40+i*1.0) for i in range(81)]; v = [(x,y+1.1*sin(x*.21)*(y>-8)+.35*sin(x*.9+z),z*(1+.07*sin(x*.33+1))+.10*sin(x*1.7+y*2.1)*(z>.2)) for y,z in pf for x in xs]; m = len(xs)
    netz(v,[(j*m+i,j*m+i+1,(j+1)*m+i+1,(j+1)*m+i) for j in range(len(pf)-1) for i in range(m-1)],mat('welle',(.012,.23,.28),.12),g); gi = mat('gischt',(.88,.95,.97),.7)
    K = [(kugel((0,0,0),(1,1,1),gi,g),x,random.uniform(.32,.85),random.uniform(0,6.3)) for x in [random.uniform(-14,14) for _ in range(95)]]; U_ = [(kugel((0,0,0),(1,1,1),gi,g),random.uniform(-13,13),random.uniform(.18,.5),random.uniform(0,6.3)) for _ in range(60)]
    def u(t):
        for o,x,s,p in K: o.location = (x,-1.7+1.1*sin(x*.21)+.5*sin(p)+.15*sin(t*11+p),(9.15+.3*cos(p))*(1+.07*sin(x*.33+1))+.16*sin(t*13+p)); o.scale = (s*(1+.12*sin(t*15+p)),)*3
        for o,x,s,p in U_: q = (t*1.7+p)%1; o.location = (x,-6.2+1.1*sin(x*.21)-q*1.3+.4*sin(p*3),.25+1.0*q-1.1*q*q); o.scale = (s*(1-.6*q),)*3
    return g, u
def surfer(W):
    P = gelenk('Surfer',W,(0,-1.75,2.35)); B = tonne(); B.parent = P; B.scale = (1.25,)*3; B.rotation_euler = (pi/2-.0,0,0); B.location = (0,.85,-.52); R = ruediger(5,.8); R.w.parent = P; A = gelenk('Mitangler',W,(2.5,-.6,3.9)); An = statist((.90,.62,.08),(.90,.62,.08),haarform='muetze',dick=1.05); An.w.parent = A; An.w.location = (0,0,0); quader((0,.1,.40),(.8,.7,.08),mat('kittel',AUBERGINE,.8),A,.02); quader((0,.45,.85),(.8,.07,.8),mat('kittel',AUBERGINE,.8),A,.02); zylinder((.55,-.8,1.7),.02,2.4,mat('stamm',(.13,.055,.03),.9),A,(.7,.2,0))
    for b in An.beine: b.rotation_euler[0] = -1.2
    Fs = [fisch(W,(0,0,0),1.7) for _ in range(3)]
    def u(t):
        P.location = (.35*sin(t*2.1),-1.95+.15*sin(t*3),2.55+.22*sin(t*4.2)); P.rotation_euler = (-.10+.05*sin(t*5),.14*sin(t*2.1+1),.12*sin(t*2.1)); R.ort(0,.10,.10,0); R.steh(); R.w.rotation_euler[2] = .45; R.K.rotation_euler = (0,.05*sin(t*6),-.40)
        for a in R.arme: a.setze(((a.s*.40,0,1.24),(a.s*.72,-.02,1.22),(a.s*1.02,-.05,1.26+.14*sin(t*7+a.s))))
        A.location.z = 3.75+.25*sin(t*3.6+1); A.rotation_euler = (-.12,.10*sin(t*3),.15); An.K.rotation_euler = (.10,0,.45*e(t,1.3,1.5)); An.arme[0].setze(((-.36,0,1.16),(-.5,-.30,.95),(-.2,-.55,.95))); An.arme[1].setze(((.36,0,1.16),(.52,-.32,1.0),(.45,-.6,1.05)))
        for i,o in enumerate(Fs): q = (t*.75+i*.37)%1; o.location = (-2.4+.7*i-(i==2)*.2,-2.6-1.4*q,1.6+i*.5+4.6*q*(1-q)); o.rotation_euler = (0,-1.1+2.2*q,-1.2)
    return u
def s_welle1():
    welt((1,.84,.66),1.15,(.12,.42,.84)); sonne((.95,-.2,-.35),5.2); W, uw = riesenwelle(); us = surfer(W); bpy.ops.mesh.primitive_plane_add(size=300, location=(0,0,-.05)); fertig(bpy.context.object, mat('rasen',(.12,.30,.045),.95,'gras')); L = gelenk('Land'); random.seed(7)
    for i in range(16): s = 1 if i%2 else -1; x, y = s*random.uniform(4.6,7.5), -8-i*4; zylinder((x,y,.6),.13,1.3,mat('stamm',(.13,.055,.03),.9),L); kugel((x,y,1.8),(.85,.85,1.0),mat('laub%d'%(i%2),((.10,.26,.05),(.16,.34,.06))[i%2],.9),L)
    k = Kam(27)
    def u(t):
        uw(t); us(t); L.location.y = 24*t; z = e(t,0,2.8); k(mix((-2.6,-13.2,1.5),(2.2,-11.6,2.3),z), mix((.2,-1,4.7),(.6,-1,4.7),z), 28, .10*sin(t*2.3), .02, t)
    return u
def s_welle2():
    welt((1,.84,.66),1.15,(.12,.42,.84)); sonne((.95,-.2,-.35),5.2); W, uw = riesenwelle(); us = surfer(W); bpy.ops.mesh.primitive_plane_add(size=300, location=(0,0,-.05)); fertig(bpy.context.object, mat('asphalt',(.075,.075,.09),.75))
    fs = [(.80,.42,.24),(.85,.66,.38),(.10,.34,.38),(.55,.22,.20)]; [haus(s*5.4,2+i*6.4,fs[(i+(s>0))%4],3.6,3.8) for i in range(6) for s in (-1,1)]; [quader((s*2.9,16,.05),(1.0,44,.14),mat('gehweg',(.42,.36,.32),.9),None,.02) for s in (-1,1)]; [quader((0,-4+j*3,.0),(.14,1.5,.012),mat('strich',(.85,.80,.68),.7),None,0) for j in range(14)]
    for i in range(6): zylinder((-2.6+0*i,1+i*7,1.5),.06,3.0,mat('laterne',(.03,.05,.06),.4)); kugel((-2.6,1+i*7,3.1),.2,mat('lampe',(.95,.85,.6),.3))
    V = taube((.75,-3.2,.0),.4); V.scale = (1.5,)*3; k = Kam(27); gi = mat('gischt',(.88,.95,.97),.7); random.seed(3); Tr = [(kugel((0,0,0),(1,1,1),gi),random.uniform(-2.5,2.5),random.uniform(0,5),random.uniform(.1,.4)) for _ in range(50)]
    def u(t):
        uw(t); us(t); W.location.y = 46-46*(t/2.36)**1.25+1.0; V.rotation_euler[2] = .4+2.6*e(t,.8,.95); V.location.z = 9*rein(t,1.35,2.0); V.location.x = .75+2*rein(t,1.35,2.0)
        for o,x,z,s in Tr: o.location = (x,W.location.y-6.5-1.5*sin(z*3),.2+z*.55*abs(sin(t*6+z))); o.scale = (s,)*3
        k((.05,-8.2-.9*e(t,1.5,2.36),1.25), mix((0,6,3.4),(0,2,4.3),e(t,.6,2.2)), 28, .05*sin(t*3), .01+.07*e(t,.7,2.2), t)
    return u
# 22 Erledigt
def s22():
    vorgarten(); licht_tag(); R = ruediger(5,1); R.ort(0,0,.04,0); B = tonne((.98,-.05,.04)); B.scale = (.86,)*3; V = taube((1.15,.95,.91),-.5); Fs = fisch(B,(0,-.05,1.36),1.15); k = Kam(37,2.4); random.seed(9); m = mat('rauch',(.55,.52,.52),1); Q = [(kugel((0,0,0),.05,m),random.choice((-1,1)),random.random(),random.uniform(-.08,.08)) for _ in range(18)]
    def u(t):
        q = raus(t,0,.14); R.ort(0,0,.04+1.6*(1-q),0); d = sin((t-.14)*24)*math.exp(-(t-.14)*6) if t>.14 else 0; R.w.scale = (1+.12*d,1+.12*d,1-.14*d); B.location.z = .04+2.2*(1-raus(t,.06,.22)); B.scale = (.86*(1+.08*d),.86*(1+.08*d),.86*(1-.10*d)); R.K.rotation_euler = (.0,0,0); R.strähne.rotation_euler = (0,.5*sin(t*17)*math.exp(-t*2),0); Fs.rotation_euler = (.3,.35*sin(t*21)*(sin(t*4)>-.2),.2)
        w = raus(t,.95,1.1)-e(t,1.45,1.6); s = .06*sin(t*30)*(1.05<t<1.45); R.arme[0].setze(armmix(STEH_L,((-.40,0,1.24),(-.44,-.35,1.05),(-.02,-.62,1.02+s)),w)); R.arme[1].setze(armmix(STEH_R,((.40,0,1.24),(.44,-.35,1.05),(.02,-.62,.98-s)),w))
        for o,s_,ph,dx in Q: p = (ph+t*.75)%1; o.location = (s_*.2+dx+.08*sin(p*7+ph*9),-.12+dx,.16+p*.8); o.scale = (.03+.10*p*(1-p)*3,)*3
        V.location.z = .91; V.rotation_euler[2] = -.5-.5*e(t,.4,.5); z = e(t,.1,1.9); k(mix((.1,-5.1,1.25),(.22,-4.6,1.4),z), (.30,0,1.30), 35, 0, stoss(t,.13,.07), t, (0,-.4,1.7))
    return u
# 23 Altpapier
def laster():
    g = gelenk('Laster'); o = mat('lack',(.95,.30,.03),.3); d = mat('dunkel',DUNKEL,.15); gl = mat('glas2',(.10,.20,.24),.08); cr = mat('schild',CREME,.6)
    quader((3.9,0,1.75),(5.4,2.1,2.6),mat('kasten',(.02,.26,.30),.4),g,.18); schrift('ALTPAPIER',(3.9,-1.09,1.85),1.02,cr,g,tiefe=.02); schrift('ALTPAPIER',(.0,-1.07,1.12),.27,cr,g,tiefe=.015); quader((3.9,-1.06,1.2),(4.6,.03,.10),mat('knopf',ORANGE,.22),g,.01)
    for x,z,b,h in ((.25,.95,1.9,1.0),(.25,2.85,1.9,.22),(-.62,2.05,.16,1.5),(1.12,2.05,.16,1.5)): quader((x,-.0,z),(b,2.1,h),o,g,.07)
    quader((-.66,0,2.05),(.06,1.9,1.2),gl,g,.02); quader((.25,.95,2.0),(1.8,.1,1.5),mat('kabine',(.03,.17,.19),.7),g,.02); zylinder((.25,.0,3.05),.16,.2,mat('blink',(1,.35,.02),.2),g,bevel=.03)
    for x in (.2,2.6,5.4): zylinder((x,-.98,.5),.5,.3,d,g,(pi/2,0,0),.06); zylinder((x,-1.14,.5),.22,.06,cr,g,(pi/2,0,0),.02)
    return g
def s23():
    vorgarten(); licht_tag(); R = ruediger(5,1); R.ort(-.95,-2.45,.04,.25); B = tonne((-1.62,-2.35,.05)); B.scale = (.8,)*3; L = laster(); A = statist((.95,.26,.03),(.95,.26,.03),haarform='muetze',dick=1.0); A.w.parent = L.w if hasattr(L,'w') else L; A.w.location = (.28,-.42,.72); fl = flaeche((-2.4,-10,4),(0,-4,2),420,3,(1,.88,.72)); V = taube((-1.62,-2.35,1.03),.4); V.scale = (1.2,)*3; k = Kam(30)
    def u(t):
        x = 7.5-6.88*raus(t,0,.85) if t<2.95 else .62-11.5*max(0,(t-2.95)/1.15)**1.5; d = sin((t-.8)*14)*math.exp(-(t-.8)*4) if t>.8 else 0; L.location = (x,-5.0,.0); L.rotation_euler = (0,.025*d,0)
        q = raus(t,1.05,1.3)-e(t,2.75,2.95); A.w.location = (.18-.0*q,-.42-.42*q,.72); A.w.rotation_euler = (.30*q,0,-.55*q); A.K.rotation_euler = (.07*sin(t*15)*(1.4<t<2.6),0,-.25*q); A.arme[0].setze(((-.36,0,1.16),(-.60,-.22,1.0),(-.45,-.55,1.10))); A.arme[1].setze(((.36,0,1.16),(.55,-.2,1.0),(.45,-.55,1.10)))
        R.K.rotation_euler = (.0+.22*e(t,3.35,3.7),0,.38*e(t,.7,.95)-.38*e(t,3.2,3.5)); R.strähne.rotation_euler = (0,-.0-1.25*e(t,2.45,2.75),0); V.rotation_euler[2] = .4+1.0*e(t,2.5,2.6); k((-.05-.55*e(t,2.9,4),-9.9+.5*e(t,0,2)+2.4*e(t,3.3,4.2),1.75), (-.02-.78*e(t,3.2,4.1),-3,1.75-.15*e(t,3.2,4.1)), 31, 0, .02*(t<.8)+.02*(3<t<3.7)+stoss(t,.8,.03), t)
    return u
# 24 Frau Petersen
def s24():
    welt((.75,.55,.42),.55); flaeche((-2,-2.5,3.6),(0,0,1.2),150,2,(1,.86,.70)); flaeche((2.6,.6,3),(0,0,1.4),90,1.5,(.5,.75,1)); wand = mat('bwand',(.05,.24,.27),.9); quader((0,1.6,2),(8,.1,5),wand,bevel=0); quader((0,-.75,.55),(3,1.1,1.1),mat('tisch',(.45,.22,.10),.6),bevel=.05); P = statist((.22,.04,.19),(.10,.035,.02),haarform='bob',hose=(.05,.06,.12),augen=.65); quader((0,0,1.18),(.98,.40,.24),mat('j'+str((.22,.04,.19)),(.22,.04,.19),.8),P.w,.05); P.w.location = (0,.1,.05)
    ge = mat('gestell2',(.015,.012,.02),.2)
    for s in (-1,1):
        for x,z,b,h in ((0,.085,.24,.022),(0,-.085,.24,.022),(-.11,0,.022,.19),(.11,0,.022,.19)): quader((s*.150+x,-.435,.07+z),(b,.022,h),ge,P.K,.005)
    quader((0,-.44,.08),(.07,.02,.02),ge,P.K,.004); ring((0,.03,.08),.475,.022,mat('knopf',ORANGE,.22),P.K,(pi/2,0,0)); [zylinder((s*.47,.02,-.02),.10,.09,mat('knopf',ORANGE,.22),P.K,(0,pi/2,0),.02) for s in (-1,1)]; schlauch([(-.47,-.04,-.08),(-.40,-.32,-.22),(-.16,-.45,-.20)],.013,mat('knopf',ORANGE,.22),P.K)
    quader((0,-.95,1.12),(.95,.32,.04),mat('tasten',(.80,.72,.58),.7),bevel=.012); [quader((-.40+.089*i,-1.04+.09*j,1.146),(.07,.07,.02),mat('taste',(.95,.90,.78),.6),bevel=.008) for i in range(10) for j in range(3)]; quader((-1.0,-.75,1.45),(.62,.06,.46),mat('griff',(.05,.05,.06),.3),bevel=.03,rot=(0,0,.7)); quader((-1.0,-.70,1.16),(.12,.12,.16),mat('griff',(.05,.05,.06),.3))
    zylinder((1.05,-.75,1.24),.16,.28,mat('topf',(.80,.30,.12),.8),bevel=.03); schlauch([(1.05,-.75,1.35),(1.0,-.72,1.7),(1.08,-.75,2.1)],.025,mat('stamm',(.13,.055,.03),.9)); random.seed(3); bl = [kugel((1.05+random.uniform(-.28,.28),-.75+random.uniform(-.2,.2),1.65+.09*i),(.11,.035,.17),mat('ficus',(.05,.24,.05),.4)) for i in range(7)]; [setattr(o,'rotation_euler',(random.uniform(-.6,.6),random.uniform(-1.2,1.2),random.uniform(0,3))) for o in bl]; f = bl[2]; p0 = f.location.copy()
    for z in (2.75,): quader((0,1.35,z),(4.5,.45,.06),mat('tisch',(.45,.22,.10),.6),bevel=.01); [quader((-1.9+.2*i,1.33,z+.32),(.17,.34,.58),mat('ordner%d'%(i%4),((.95,.30,.03),(.85,.72,.5),(.02,.30,.34),(.30,.05,.25))[i%4],.7),bevel=.015) for i in range(20) if i not in (6,7,13)]
    V = taube((-.62,1.2,2.78),.3); V.scale = (1.3,)*3; bild = gelenk('Bild',None,(1.15,1.5,1.95)); k = Kam(36,3.2)
    def u(t):
        for i,a in enumerate(P.arme): z = .06*max(0,sin(t*42+i*pi)); a.setze(((a.s*.44,0,1.14),(a.s*.56,-.38,1.05),(a.s*.22+.05*sin(t*7+i),-.84,1.22+z)))
        P.K.rotation_euler = (.16-.14*e(t,.55,.7),0,.08*sin(t*3)+.45*(e(t,2.55,2.65)-e(t,3.1,3.2))); q = max(0,t-1.9); f.location = p0+Vector((.10*sin(q*8),-.15*min(1,q),-min(.50*q+.25*q*q,p0.z-1.12))); f.rotation_euler = (.3+1.2*min(1,q),.6*sin(q*8),q); k((.12,-4.6+.55*e(t,0,3),1.95), (.06,0,1.60), 37, 0, 0, t, (0,-.5,1.75)); V.rotation_euler[2] = .3+.4*sin(t*2)
    return u
# 25 Cliffhanger
def s25():
    vorgarten(); licht_tag(); R = ruediger(0,.2); R.ort(-.35,.2,.04,.1); V = taube((1.15,.95,.91),-.5); Z = zettel('BRÖTCHEN!\n3 MINUTEN', .27); rm = mat('russ',(.02,.012,.01),1); random.seed(2); [kugel((random.choice((-1,1))*random.uniform(.66,.78),0,random.uniform(-.85,.85)) if i%2 else (random.uniform(-.75,.75),0,random.choice((-1,1))*random.uniform(.78,.88)),(random.uniform(.04,.10),.018,random.uniform(.04,.10)),rm,Z) for i in range(34)]; F = flammen(Z,(0,.05,.75),(0,0,1),22,.9,.55,.13); k = Kam(36,2.2)
    def u(t):
        q = e(t,0,1.35); w = (1-q); Z.location = (.9*sin(t*4.6)*w+.02, -.8-2.45*q, 4.6-3.15*q); Z.rotation_euler = (.35*w*sin(t*5),.45*sin(t*4.6+1)*w-.04,.25*w); F(t,1-.75*q); R.K.rotation_euler = (-.55*(1-q)+.05,0,.1*sin(t*4)); R.w.rotation_euler[2] = .1
        if t > 2.45:
            f = rein(t,2.45,2.80); Z.location = (.02+1.2*f,-3.25,1.45-4.2*f); Z.rotation_euler = (0,-1.2*f,0); g = max(0,t-2.62); R.ort(-.35+.25*g-1.1*g*g*.5,.2-1.2*g-2.6*g*g,.04,.0); R.trab(t,5,.30); k((0,-5.55,1.5+.0*g),(-.1*g,0,1.5),36,.10*g,.014,t,(R.w.location.x,min(R.w.location.y-.4,2),1.6))
        else: k((0,-5.75+.2*e(t,1.3,2.6),1.6), (.03,0,1.5+.5*w), 36, .0, stoss(t,1.35,.05), t, (0,-3.2+3*(t<.5),1.5))
    return u
B_ = [('01',0,4,s01),('02',4,8,s02),('03a',8,10,s03),('03b',10,11.2,s03b),('04',11.2,14,s04),('K1',14,15,ritual(1,.47)),('05',15,21,s05),('K2',21,23,ritual(2,.95)),('07',23,30,s07),('08',30,39,s08),('K3',39,41,ritual(3,.95)),('09',41,45,s_schanze),('09b',45,49,s_jury),('10',49,53,s10),('11',53,59,s11),('12',59,67,s_flug),('K4',67,69,ritual(4,.95)),('13',69,73,s_tritt),('14',73,77,s_einschlag),('15',77,85,s15),('K5',85,87,ritual(5,.95)),('16',87,93,s_welle1),('16b',93,98,s_welle2),('22',98,102,s22),('23',102,111,s23),('24',111,118,s24),('25',118,126,s25)]
SCHNITTE = [(n, T(a), T(b), f) for n,a,b,f in B_]
_gemeldet = []
def grafikkarte():
    """Nutzt eine Nvidia-Karte (OptiX, sonst CUDA). RUEDI_CPU=1 erzwingt den Prozessor."""
    if os.environ.get('RUEDI_CPU'): return None
    try: p = bpy.context.preferences.addons['cycles'].preferences
    except KeyError: return None
    for art in ('OPTIX', 'CUDA'):
        try: p.compute_device_type = art; p.refresh_devices() if hasattr(p, 'refresh_devices') else p.get_devices()
        except Exception: continue
        d = [x for x in p.devices if x.type == art]
        if d:
            for x in p.devices: x.use = x.type == art
            _gemeldet or print('GRAFIKKARTE', art, ', '.join(x.name for x in d), flush=True); _gemeldet.append(1); return art
    _gemeldet or print('KEINE NVIDIA-KARTE GEFUNDEN, der Prozessor rechnet', flush=True); _gemeldet.append(1); return None
def haupt(SCHNITTE):
    """Rendert eine Folge. SCHNITTE: (Name, Anfang, Ende, Baufunktion) in Sekunden."""
    aus, hoehe, samples, schritt = pathlib.Path(sys.argv[1]).resolve(), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); wahl = sys.argv[5]; teil, teile = map(int, (sys.argv[6] if len(sys.argv) > 6 else '0/1').split('/')); aus.mkdir(parents=True, exist_ok=True)
    N = int(SCHNITTE[-1][2]*FPS+1e-6)
    liste = range(N) if wahl == 'alle' else [int(x) for x in wahl.split(',')] if ':' not in wahl else range(*map(int, wahl.split(':')))
    for name, a, b, bau in SCHNITTE:
        i0, i1 = math.ceil(a*FPS-1e-6), math.ceil(b*FPS-1e-6); soll = [i for i in liste if i0 <= i < i1 and i % schritt == 0 and (i//schritt) % teile == teil and not (aus/f'{i:05d}.png').exists()]
        if not soll: continue
        neu(); gpu = grafikkarte()   # neu() setzt auch die Einstellungen zurück, deshalb bei jeder Szene
        u = bau(); s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; c = s.cycles; c.device = 'GPU' if gpu else 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.denoiser = 'OPTIX' if gpu == 'OPTIX' else 'OPENIMAGEDENOISE'; c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 4; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
        r.resolution_x, r.resolution_y = hoehe*9//16, hoehe; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('RUEDI_KERNE') or max(1, (os.cpu_count() or 4)//teile)); r.use_persistent_data = False; r.image_settings.file_format = 'PNG'; r.fps = FPS; s.view_settings.view_transform = 'AgX'
        for l in ('AgX - Punchy','Punchy'):
            try: s.view_settings.look = l; break
            except TypeError: pass
        s.view_settings.exposure = .62; r.use_motion_blur = True; r.motion_blur_shutter = .5
        obs = list(s.objects)
        for i in soll:   # Pose bei i und i+-1 als Schlüsselbilder: ergibt echte Bewegungsunschärfe
            t = i/FPS-a; posen = []
            for j in (-1, 0, 1):
                u(max(0, t+j/FPS)); posen.append([(o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) if o.rotation_mode != 'QUATERNION' else None for o in obs])
            u(t)
            for o in obs: o.animation_data_clear() if o.animation_data else None
            for o, p0, p1, p2 in zip(obs, *posen):
                if p1 is None: continue
                for k_, pfad in enumerate(('location','rotation_euler','scale')):
                    if any(abs(x-y) > 1e-5 for x, y in zip(p0[k_], p1[k_])) or any(abs(x-y) > 1e-5 for x, y in zip(p2[k_], p1[k_])):
                        if (Vector(p2[k_])-Vector(p1[k_])).length > 6 and pfad == 'location' and o.parent: continue
                        for fr, p in ((9,p0),(10,p1),(11,p2)): setattr(o, pfad, p[k_]); o.keyframe_insert(pfad, frame=fr)
            s.frame_set(10); r.filepath = str(aus/f'tmp_{teil}_{i:05d}.png'); t0 = time.time(); bpy.ops.render.render(write_still=True); os.replace(r.filepath, aus/f'{i:05d}.png'); print('BILD', i, name, round(time.time()-t0, 1), flush=True)
if __name__ == '__main__': haupt(SCHNITTE)
