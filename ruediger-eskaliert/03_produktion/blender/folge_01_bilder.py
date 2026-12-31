"""Folge 1 im neuen Look, Szene für Szene als Standbild. Aufruf: python folge_01_bilder.py <Motiv> <aus.png> [Höhe] [Samples]"""
import umgebung
from umgebung import *
def latten(x0, x1, y, luecke=None):
    """Weißer Lattenzaun entlang x, luecke = (von, bis)."""
    N = Netze(); n = int((x1-x0)/.17)
    for i in range(n+1):
        x = x0+i*.17
        if luecke and luecke[0] < x < luecke[1]: continue
        N.q((x,y,.46),(.10,.035,.80+.05*(i%2)),'creme')
    for a,b in ([(x0,x1)] if not luecke else [(x0,luecke[0]),(luecke[1],x1)]): [N.q(((a+b)/2,y+.04,z),(b-a,.035,.07),'creme') for z in (.26,.68)]
    N.fertig(None,.008)
def siedlung(seed=5):
    """Ruhige Vorstadt: Garten und Haus der Hauptfigur in der Mitte, Nachbarn links und rechts, vorn Gehweg und Straße."""
    stadt.licht(); rnd = random.Random(seed); w = foto('m_wiese','leafy_grass',3.0,(.55,1,.40),.8,1.1,.4); quader((0,40,-.06),(160,82,.1),w,None,0); N = Netze()
    N.q((0,-2.35,.0),(120,2.3,.10),'gehweg'); N.q((0,-3.55,.0),(120,.18,.12),'bord'); quader((0,-7.2,-.07),(120,7.2,.1),foto('m_asphalt','asphalt_02',4.0,(1,.98,.97),1.0,1.15,.45,0,False,.92),None,0); quader((-1.3,3.0,-.004),(1.5,8.6,.03),foto('m_weg','concrete_pavers',2.4,(1,.92,.84),.8,1.3,.35),None,.01)
    for i,(x,f) in enumerate(((-22,'putz5'),(-11,'putz2'),(.6,'putz0'),(12,'putz3'),(23.5,'putz1'))): landhaus(x,10.6+(i%2)*1.2,f,0)
    latten(-6.0,6.6,-1.1,(-2.1,-.5)); [quader((x,-1.1,.55),(.16,.16,1.10),farbe('creme'),None,.02) for x in (-2.15,-.45)]
    G = [grasbueschel(70,.15,i,.011,.30) for i in range(3)]; P = [(rnd.uniform(-9,9),-1.0+8.6*rnd.random()**1.4,0,rnd.uniform(.7,1.2)) for _ in range(2600)]; saeen(G,[p for p in P if not -2.15 < p[0] < -.45])
    HE = [busch(None,3+i,520,.055) for i in range(2)]; BL = [busch(q,8+i,130,.05) for i,q in enumerate(((.85,.07,.05),(.95,.42,.04),(.80,.12,.40),(.90,.86,.80),(.95,.70,.06)))]
    for s in (-1,1):   # Hecken zu den Nachbarn und Beete am Haus
        for i in range(26): c,_ = kopie(HE[i%2]); c.location = (s*5.9+.35*(s>0)+rnd.uniform(-.06,.06),-.6+i*.33,.38+.36*(i%2)); q = rnd.uniform(1.45,1.7); c.scale = (q,q,q); c.rotation_euler[2] = i*1.7
    for i in range(46): x = rnd.uniform(-5.0,5.4); c,_ = kopie(BL[i%5]); c.location = (x if not -2.4 < x < -.2 else 3+rnd.random()*2,7.05+rnd.uniform(-.35,.25),.24); q = rnd.uniform(.8,1.15); c.scale = (q,q,q); c.rotation_euler[2] = i
    for i in range(24): c,_ = kopie(BL[i%5]); s = 1 if i%2 else -1; c.location = (-1.3+s*.98,-.6+i*.30,.13); c.scale = (.52,)*3; c.rotation_euler[2] = i*2.1
    B = [baum(11),baum(12),baum(17)]
    for i,(x,y,q) in enumerate(((-4.4,4.6,.85),(4.9,5.2,.72),(-8.5,8,1.3),(8.6,7,1.2),(-16,6,1.2),(17.5,7.5,1.3),(-6,19,1.9),(6,20,2.0),(-14,21,2.1),(15,20,1.9),(0,24,2.2),(25,19,2.1),(-25,20,2.0))): c,_ = kopie(B[i%3]); c.location = (x,y,0); c.scale = (q,)*3; c.rotation_euler[2] = i*1.3
    # Alltag: Briefkasten, Gießkanne, Schubkarre-Ersatz Blumentöpfe, Gartenzwerg, Wäscheleine
    N.z((.55,-.95,.55),.035,1.1,'metall',10); N.q((.55,-.98,1.18),(.40,.28,.30),'rot'); N.q((.55,-1.13,1.22),(.24,.01,.03),'metall'); N.z((2.9,4.2,.62),.05,1.24,'holz',10); N.q((2.9,4.2,1.28),(.40,.34,.04),'holz'); [N.q((2.9+a,4.2,1.70),(.04,.04,.5),'holz') for a in (-.16,.16)]; N.q((2.76,4.2,1.98),(.36,.44,.03),'ziegel',0,-.6); N.q((3.04,4.2,1.98),(.36,.44,.03),'ziegel',0,.6)
    N.z((-3.2,1.2,.16),.15,.30,'tuerkis',18,.13); N.q((-3.42,1.2,.24),(.26,.03,.03),'tuerkis',0,.6)
    for x in (-.2,-2.4): N.z((x,6.9,.20),.20,.40,'putz1',18,.26); c,_ = kopie(BL[0 if x > -1 else 2]); c.location = (x,6.9,.55); c.scale = (.95,)*3
    zwerg = gelenk('Zwerg',None,(2.35,1.3,0)); zylinder((0,0,.16),.13,.30,farbe('tuerkis'),zwerg,(0,0,0),.04); kugel((0,-.01,.38),.11,bpy.data.materials.get('haut') or mat('haut2',(.8,.5,.36),.5),zwerg); kugel((0,-.07,.31),(.09,.06,.11),farbe('weiss'),zwerg); netz([(0,.02,.74)]+[(.12*cos(a*pi/8),.12*sin(a*pi/8),.43) for a in range(16)],[(0,1+a,1+(a+1)%16) for a in range(16)],farbe('rot'),zwerg)
    N.fertig(); A = autos(); [(setattr(c,'location',(x,-9.2,0)),setattr(c,'rotation_euler',(0,0,pi/2))) for c,x in ((kopie(A[2])[0],-13),(kopie(A[4])[0],14))]; weg(A)
    for q in G+HE+BL+B: q.location = (0,300,-50)
def start():
    """Zeile 1: Rüdiger steht mit der Tonne am Gartentor."""
    siedlung(); R = ruediger(0,.1); R.ort(-1.72,-.35,.03,.10); tonne((-.72,-.30,.03)); R.arme[1].setze(GRIFF); R.arme[0].setze(STEH_L); R.K.rotation_euler = (0,0,.12); taube((-.76,-.31,1.235),-.5); k = Kam(30); k((-2.35,-5.9,1.20),(-1.12,1,1.58),30,.02)
def rad():
    """Zeile 2: Das Rad klemmt, Nahaufnahme am Boden, er rüttelt."""
    siedlung(); R = ruediger(0,.1); A = gelenk('Kipp',None,(-1.05,-.45,.03)); A.rotation_euler = (-.10,.13,.35); B = tonne(); B.parent = A; R.ort(-1.25,.75,.03,.05); [a.setze(((a.s*.40,0,1.24),(a.s*.52,-.40,1.10),(a.s*.26,-.80,1.12))) for a in R.arme]; R.K.rotation_euler = (.42,0,.05); k = Kam(24); k((-2.05,-2.55,.34),(-1.02,.1,.92),24,.05)
def schnitt(o, weg):
    """Entfernt alle Punkte, für die weg(Weltpunkt der Form) wahr ist."""
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[q for q in b.verts if weg(q.co)],context='VERTS'); b.to_mesh(o.data); b.free(); return o
def griller(e=None):
    """Grillmann: vorn Schürze, hinten Unterhose mit Herzchen."""
    haut = (.80,.42,.27); F = statist((.86,.84,.78),(.30,.16,.08),haut=haut,hose=haut,dick=1.12); w = F.w; rosa = mat('hose_h',(.93,.88,.86),.8); rot = mat('herz',(.80,.05,.07),.5)
    kugel((0,0,.60),(.505,.46,.315),rosa,w); schlauch([(.50*cos(a),.455*sin(a),.74) for a in [i*pi/12 for i in range(25)]],.022,rot,w)
    for a,z in [(pi/2+o,z) for z,L in ((.64,(-1.0,-.35,.35,1.0)),(.50,(-.7,0,.7))) for o in L]:
        n = Vector((cos(a),sin(a),0)); t = Vector((-sin(a),cos(a),0)); r = (1-((z-.60)/.315)**2)**.5; m = Vector((.505*r*cos(a),.46*r*sin(a),z)); [kugel(m+t*s*.026+Vector((0,0,.018)),.036,rot,w) for s in (-1,1)]; kugel(m+Vector((0,0,-.022)),(.034,.034,.040),rot,w)
    s = kugel((0,0,.84),(.515,.475,.60),mat('schuerze',(.62,.09,.06),.75),w); schnitt(s,lambda c: c.y > -.35 or c.z > .72); schlauch([(-.30,-.28,1.26),(-.16,-.10,1.42),(.16,-.10,1.42),(.30,-.28,1.26)],.018,mat('schuerze',(.62,.09,.06),.75),w)
    weiss = farbe('weiss'); zylinder((0,.03,.50),.30,.30,weiss,F.K,(0,0,0),.05); [kugel((.20*cos(a),.03+.20*sin(a),.70),.17,weiss,F.K) for a in [i*pi/3 for i in range(6)]]; kugel((0,.03,.76),.20,weiss,F.K); schlauch([(-.17,-.42,-.10),(-.08,-.46,-.09),(0,-.465,-.115),(.08,-.46,-.09),(.17,-.42,-.10)],.045,mat('hr'+str((.30,.16,.08)),(.30,.16,.08),.7),F.K)
    if e: w.parent = e
    return F
def grill(e=None, ort=(0,0,0)):
    g = gelenk('Grill',e,ort); m = mat('grillrot',(.45,.03,.025),.22); schnitt(kugel((0,0,.20),(.30,.30,.24),m,g),lambda c: c.z > .1); ring((0,0,.225),.30,.018,farbe('metall'),g); zylinder((0,0,.19),.28,.03,leucht('glutbett',(1,.22,.03),6),g); [quader((x*.055,0,.235),(.010,.56*(1-(x*.055/.30)**2)**.5,.010),farbe('metall'),g,0) for x in range(-5,6)]
    wu = mat('wurst',(.42,.13,.045),.28); [schlauch([(-.10+dx,-.03+dy,.265),(dx,.02+dy,.27),(.10+dx,-.03+dy,.265)],.030,wu,g) for dx,dy in ((-.02,-.16),(.04,-.05),(-.05,.06),(.03,.17))]
    ra = dunst('grillrauch',(.86,.84,.82),.30); rnd = random.Random(2); [kugel((.05*i*rnd.uniform(-.6,.6),.10*i,.36+.10*i),.05+.028*i,ra,g) for i in range(9)]; return g
def klappstuhl(e=None):
    g = gelenk('Stuhl',e); a = farbe('metall'); st = [farbe('orange'),farbe('creme')]
    for x in (-.40,.40): schlauch([(x,-.40,.06),(x,.0,.045),(x,.52,.09)],.022,a,g); schlauch([(x,-.34,.06),(x,-.30,.46),(x,.34,.46),(x,.60,1.35)],.020,a,g); schlauch([(x,.30,.06),(x,.34,.46)],.020,a,g); quader((x,-.02,.74),(.07,.55,.03),farbe('holz'),g,.01); schlauch([(x,-.24,.46),(x,-.24,.73)],.015,a,g)
    for i in range(7): x = -.33+.11*i; quader((x,.0,.455),(.108,.64,.016),st[i%2],g,0); quader((x,.475,.93),(.108,.016,.94),st[i%2],g,0,(-.284,0,0))
    return g
def anhang(L, dx=-1.25, dy=3.4, winkt=False):
    """Grillmann im Klappstuhl, hängt an der Wäscheleine hinter dem Lauf L."""
    a = L.A.location; g = klappstuhl(); g.location = (a.x+dx,a.y+dy,.10); g.rotation_euler = (.10,.10,.16); F = griller(g); F.w.scale = (.92,)*3; F.w.location = (0,.04,.05); sitzen(F,-1.35); G = grill(g,(0,-.74,.62)); [schlauch([(.24*cos(q),-.74+.24*sin(q),.72),(.34*cos(q),-.74+.34*sin(q),.07)],.014,farbe('metall'),g) for q in (.5,2.6,4.7)]
    F.arme[0].setze(((-.40,0,1.16),(-.62,-.18,.98),(-.40,-.50,1.04))); F.arme[1].setze(((.40,0,1.16),(.66,-.06,1.32),(.60,-.20,1.74)) if winkt else ((.40,0,1.16),(.62,-.22,1.04),(.32,-.62,1.10)))
    if not winkt: [schlauch([(.32,-.64,1.08),(.12+o,-.84,.98)],.012,farbe('metall'),F.w) for o in (-.03,.03)]
    F.K.rotation_euler = (.04,0,-.10); P = Vector((a.x-.25,a.y+1.55,.95)); Q = g.location+Vector((.30,-.42,.55)); seil = lambda u: P+(Q-P)*u+Vector((0,0,-.10*sin(pi*u))); schlauch([seil(i/8) for i in range(9)],.014,farbe('weiss'))
    for u,f,b,h in ((.28,'rot',.22,.30),(.52,'tuerkis',.30,.24),(.76,'gelb',.12,.34)): q = seil(u); quader((q.x,q.y+.10,q.z-h*.42),(.02,b,h),farbe(f),None,.004,(.55,0,0))
    S_ = staub(16,(.66,.60,.54),9); [(o[0].data.materials.__setitem__(0,dunst('staubwolke',(.80,.72,.62),.55)),setattr(o[0],'location',(g.location.x+o[2]*.5,g.location.y+.6+2.0*o[1],.12+.5*o[1]*o[3]*3)),setattr(o[0],'scale',(o[3]*(.6+1.2*o[1]),)*3)) for o in S_]
    return F
def fernsicht(rnd, n=40, y0=26, y1=80):
    B = [baum(11),baum(12),baum(17)]
    for i in range(n): c,_ = kopie(B[i%3]); c.location = (rnd.uniform(-34,34),rnd.uniform(y0,y1),-.1); q = rnd.uniform(1.3,2.2); c.scale = (q,)*3
    for q in B: q.location = (0,300,-50)
    return B
def gaerten():
    """Zeile 3: durch sieben Gärten, der Grillmann fährt ab hier mit."""
    stadt.licht(); rnd = random.Random(4); w = foto('m_wiese','leafy_grass',3.0,(.55,1,.40),.8,1.1,.4); quader((0,40,-.06),(160,130,.1),w,None,0); N = Netze(); X = 1.0
    G = [grasbueschel(70,.15,i,.011,.30) for i in range(3)]; saeen(G,[(rnd.uniform(-6,7),2+30*rnd.random()**1.5,0,rnd.uniform(.7,1.2)) for _ in range(3600)])
    for i,y in enumerate((13.4,18,23,28,34)):
        latten(-7.5,9.0,y,(X-2.1,X+.85) if i < 1 else (X-.85,X+.85)); [N.q((X+s*.95,y,.50),(.10,.04,.95),'creme',0,s*.45) for s in (-1,1)]
    for i in range(40): a = rnd.uniform(0,6.3); r = rnd.uniform(.9,2.4); N.q((X+r*cos(a)*1.0,12.9+rnd.uniform(-.9,.7),.4+abs(r*sin(a))*1.1),(.10,.035,rnd.uniform(.3,.85)),'creme',rnd.random()*3,rnd.random()*3)
    for s in (-1,1):
        for i,(f,y) in enumerate((('putz0',15),('putz3',24.5),('putz5',34))) if s < 0 else enumerate((('putz2',17),('putz1',27),('putz5',37))): landhaus(s*8.6+.6,y,f,s*pi/2*.92,6.0)
    HE = [busch(None,3+i,520,.055) for i in range(2)]; BL = [busch(q,8+i,130,.05) for i,q in enumerate(((.85,.07,.05),(.95,.42,.04),(.80,.12,.40),(.90,.86,.80),(.95,.70,.06)))]
    for i in range(54): s = -1 if i%2 else 1; c,_ = kopie(BL[i%5]); c.location = (X+s*rnd.uniform(1.7,4.6),rnd.uniform(7,33),.2); q = rnd.uniform(.7,1.1); c.scale = (q,)*3
    B = fernsicht(rnd,34,42,85)
    for x,y,q in ((-4.0,13,.9),(5.3,12.6,.85),(-4.2,21,1.0),(5.6,23,1.0),(-4.6,30,1.1)): c,_ = kopie(B[int(y)%3]); c.location = (x,y,0); c.scale = (q,)*3
    N.z((-2.1,13.2,.20),1.0,.40,'blau',32); N.z((-2.1,13.2,.41),.92,.02,'glas',32); [N.z((x,19,1.0),.04,2.0,'metall',8) for x in (-3.4,5.0)]; schlauch([(-3.4,19,1.95),(.8,19,1.80),(5,19,1.95)],.010,farbe('weiss')); [N.q((-2.9+.75*i,19,1.55),(.55,.02,.58),('orange','weiss','tuerkis','rot','weiss','gelb')[i%6]) for i in range(11) if i not in (4,5)]
    N.fertig(); L = Lauf(X); L(.42,lambda t: 13.6-V*t); anhang(L); [setattr(q,'location',(0,300,-50)) for q in G+HE+BL]
    for o,_a,_b,f in L.P: o.data.materials[0] = farbe('creme')
    k = Kam(28); k((-1.6,2.6,.95),(.35,11.2,1.65),30,-.04)
def blitz():
    """Zeile 4: mit Grill durch die Innenstadt."""
    strasse(); verkehr(); passanten(leute(),GEHER)(.2,9); L = Lauf(.35); L(.42,lambda t: 13.6-V*t); F = anhang(L,winkt=True); k = Kam(28); k((-1.15,2.7,1.15),(-.10,11,2.0),29,.04)
def muellwagen():
    """Müllwagen, Heck bei y = 0, Front nach +y."""
    N = Netze(); O_ = mat('wagen_o',(.90,.26,.02),.28); T_ = mat('wagen_t',(.02,.24,.27),.35); g = gelenk('Wagen'); quader((0,3.2,2.05),(2.3,4.6,2.5),T_,g,.10); quader((0,6.6,1.75),(2.25,1.7,2.3),O_,g,.18); quader((0,.55,1.95),(2.3,1.0,2.3),O_,g,.10); quader((0,.10,1.85),(1.75,.30,1.35),mat('schlund',(.015,.015,.018),.8),g,.05)
    for s in (-1,1): quader((s*1.02,.02,1.95),(.24,.22,2.3),O_,g,.04); [N.q((s*1.02,-.10,z),(.17,.03,.22),f) for z,f in ((1.15,'rot'),(1.42,'gelb'))]; N.q((s*.80,-.05,3.02),(.3,.10,.10),'gelb')
    for i in range(12): N.q((-1.045+.19*i,-.40,.60),(.12,.02,.13),'rot' if i%2 else 'weiss')
    N.q((0,-.12,.60),(2.3,.56,.12),'metall'); N.q((0,3.6,.72),(1.9,6.4,.24),'metall'); N.z((-.7,1.0,3.22),.13,.22,'orange',16); N.z((.7,1.0,3.22),.13,.22,'orange',16)
    for x in (-.95,.95):
        for y in (1.7,2.9,6.5): zylinder((x,y,.50),.50,.34,mat('gummi',(.02,.02,.022),.8),g,(0,pi/2,0),.06); zylinder((x*1.19,y,.50),.24,.03,farbe('metall'),g,(0,pi/2,0))
    N.fertig(g); schrift('PAUSE SEIT 2009',(0,.046,2.86),.20,mat('dunkel',DUNKEL,.15),g); return g
def helm(K): schnitt(kugel((0,0,.10),(.47,.47,.44),mat('helm',(.95,.72,.03),.25),K),lambda c: c.z < .1); zylinder((0,-.06,.14),.52,.035,mat('helm',(.95,.72,.03),.25),K,(0,0,0),.012)
def brot(e, ort, dreh=0): g = gelenk('Brot',e,ort); g.rotation_euler = (.2,0,dreh); b = mat('brot',(.52,.27,.10),.85); quader((0,0,.035),(.34,.24,.055),b,g,.025); quader((0,0,-.035),(.34,.24,.055),b,g,.025); quader((0,0,0),(.37,.27,.018),mat('kaese',(.95,.62,.10),.5),g,.004); quader((0,0,.018),(.38,.25,.012),mat('salat',(.18,.45,.06),.6),g,.004); return g
def weste(w, d): o = mat('weste',(1,.25,.02),.6); st = mat('reflex',(.80,.80,.76),.18); [kugel((0,0,z),(.425*d+.01,.385*d+.01,.05),st,w) for z in ()]; [ring((0,0,z),1,.055,st,w,(0,0,0),(.43*d*f,.39*d*f,1)) for z,f in ((.78,1.0),(.96,.99))]
def skelett():
    """Kollege, der die Pause etwas zu ernst nimmt."""
    b = mat('knochen',(.86,.80,.66),.55); d = mat('dunkel',DUNKEL,.15); w = gelenk('Skelett'); o = mat('weste_s',(1,.25,.02),.75); K = gelenk('Kopf',w,(0,0,1.72)); kugel((0,.02,.04),(.40,.40,.40),b,K); quader((0,-.20,-.28),(.40,.30,.24),b,K,.08)
    for s in (-1,1): kugel((s*.155,-.345,.02),(.115,.08,.125),d,K); quader((s*.0,0,0),(.001,.001,.001),d,K,0)
    kugel((0,-.385,-.12),(.045,.04,.06),d,K); [quader((-.15+.06*i,-.355,-.27),(.046,.03,.14),mat('zahn',(.93,.90,.80),.3),K,.01) for i in range(6)]; quader((0,-.352,-.27),(.36,.034,.014),d,K,0)
    schlauch([(0,.05,.45),(0,.08,.9),(0,.02,1.4)],.055,b,w); [ring((0,0,.80+.12*i),1,.075,b,w,(0,0,0),(r,r*.8,.45)) for i,r in enumerate((.27,.32,.34,.30))]; kugel((0,0,.52),(.32,.22,.14),b,w)
    for s in (-1,1): schlauch([(s*.30,0,1.22),(s*.33,-.30,1.24),(s*.33,-.33,.70)],.030,o,w); quader((s*.30,-.02,.95),(.17,.62,.62),o,w,.05); schlauch([(s*.34,0,1.18),(s*.55,-.15,.95),(s*.24,-.52,1.02)],[.045,.035,.04],b,w); kugel((s*.22,-.55,1.03),.07,b,w); schlauch([(s*.17,0,.52),(s*.17,-.50,.54),(s*.17,-.52,.06)],[.05,.045,.05],b,w); kugel((s*.17,-.62,.03),(.13,.22,.08),mat('stiefel',(.05,.04,.035),.6),w)
    helm(K); return w,K
def pause():
    """Zeile 5: Müllabfuhr, Pause."""
    strasse(); A = autos(); parker(A,[(j,3.35,30-j*7.0,0) for j in (0,1,2)]+[(j,-3.35,33-j*6.4,pi) for j in (0,1,2,4)]); weg(A); passanten(leute(),[g for g in GEHER if g[2] > 14])(.2,30); W = muellwagen(); W.location = (.75,8.0,0)
    A_ = statist((1,.25,.02),(.42,.38,.34),dick=1.18,hose=(.80,.20,.02)); weste(A_.w,1.18); helm(A_.K); A_.w.scale = (.95,)*3; A_.w.location = (.25,7.72,.28); sitzen(A_,-1.35); [a.setze(((a.s*.40,0,1.16),(a.s*.60,-.28,.98),(a.s*.17,-.56,1.22))) for a in A_.arme]; brot(A_.w,(0,-.66,1.30)); A_.K.rotation_euler = (.05,0,.50); kugel((.30,-.32,-.12),(.13,.11,.12),A_.K.children[0].data.materials[0],A_.K)
    s,K = skelett(); s.scale = (.92,)*3; s.location = (1.32,7.78,.28); K.rotation_euler = (.10,.16,-.10); brot(s,(0,-.66,1.08)); f = farbe('weiss'); fa = mat('faden',(.85,.85,.85),.6)
    c = Vector((.80,7.60,1.95))   # Spinnennetz zwischen den beiden
    for i in range(8): a = i*pi/4; schlauch([c,c+Vector((.30*cos(a),0,.30*sin(a)))],.0035,fa)
    for r_ in (.08,.15,.22,.28): schlauch([c+Vector((r_*cos(i*pi/4),0,r_*sin(i*pi/4))) for i in range(9)],.0028,fa)
    kugel(c+Vector((.05,-.02,-.03)),.028,mat('dunkel',DUNKEL,.15)); quader((.82,7.68,.75),(.30,.24,.18),mat('dose',(.05,.30,.40),.3),None,.03); zylinder((.80,7.45,.80),.07,.26,mat('thermos',(.70,.08,.05),.25),None,(0,0,0),.02)
    L = Lauf(-1.95); L(.42,lambda t: 20-V*t); F = anhang(L,.95,3.2,True); taube((-.35,6.6,.0),.5); k = Kam(30); k((.10,2.6,1.35),(.42,8,1.95),30,.02)
def hoch(x, y, p):
    """Höhe aus wenigen Sinuswellen, p = Startwert."""
    return sum(sin(x*f*c+y*f*d+p*k)*a for k,(f,a,c,d) in enumerate(((.045,1,.8,.6),(.08,.55,-.5,.85),(.15,.28,.95,-.3),(.31,.13,.2,1),(.62,.06,-.8,.6)),1))
def gebirge(y0=60, y1=260, breit=190, h=46, p=2.0, tal=14, n=110):
    """Berge mit Wiese, Fels und Schnee. In der Mitte bleibt ein Tal."""
    v = []; F = {'w':[],'f':[],'s':[]}; Z = lambda x,y: max(0,(1.0-abs(hoch(x*.9,y,p))/1.5))**1.5*h*min(1,max(0,(y-y0)/60))**.8*(.35+.65*min(1,(abs(x)/tal)**1.0))+.8*hoch(x*3,y*3,p)*min(1,max(0,(y-y0)/30))
    for j in range(n):
        for i in range(n): x = -breit+2*breit*i/(n-1); y = y0+(y1-y0)*j/(n-1); v.append((x,y,Z(x,y)-.3))
    for j in range(n-1):
        for i in range(n-1):
            q = (j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i); z = sum(v[a][2] for a in q)/4; st = max(v[a][2] for a in q)-min(v[a][2] for a in q); F['s' if z > h*.42+2*sin(i*1.7+j) and st < 11 else 'f' if z > h*.20+1.5*sin(i+j*2.3) or st > 7 else 'w'].append(q)
    for k,m in (('w',foto('m_alm','leafy_grass',9.0,(.55,1,.40),.8,1.0,.4)),('f',foto('m_fels','granite_tile',26.0,(.95,.93,1),1.0,1.5,.6)),('s',mat('schnee',(.86,.90,.96),.6))): o = netz(v,F[k],m); [setattr(q,'use_smooth',True) for q in o.data.polygons]
    return Z
def tanne(seed=1):
    A = gelenk('Tanne'); rnd = random.Random(seed); zylinder((0,0,.5),.10,1.0,foto('rinde','bark_brown_02',.9,None,1,.9,.2),A); v, f = [], []
    for i in range(1500):
        u = rnd.random()**.75; z = .5+4.6*u; R = 1.35*(1-u)**.85*(1-.28*((z*2.3)%1)); a = rnd.uniform(0,6.3); r_ = R*rnd.uniform(.55,1.0); x,y = r_*cos(a),r_*sin(a); g = .30*(1-.5*u); k = len(v); c,d = cos(a),sin(a); v += [(x-d*.055,y+c*.055,z),(x+d*.055,y-c*.055,z),(x+c*g,y+d*g,z-.20)]; f.append((k,k+1,k+2))
    netz(v,f,blattmat('tannengruen',(.035,.11,.035)),A); return A
def wald(P, seed=3):
    T = [tanne(seed+i) for i in range(3)]
    for i,(x,y,z,g) in enumerate(P): c,_ = kopie(T[i%3]); c.location = (x,y,z); c.scale = (g,g,g*1.1); c.rotation_euler[2] = i*1.7
    [setattr(t,'location',(0,300,-60)) for t in T]
def tafel(F, text, ort, f='creme'): g = gelenk('Tafel',F.w,ort); quader((0,0,0),(.74,.05,.50),farbe(f),g,.03); quader((0,.04,-.42),(.05,.04,.5),farbe('holz'),g,.01); schrift(text,(0,-.032,-.115),.36,mat('dunkel',DUNKEL,.15),g); return g
def schanze():
    """Zeile 6: vier Kilometer weit, Punktabzug wegen Hausschuhen."""
    stadt.licht(); rnd = random.Random(6); quader((0,40,-.06),(260,130,.1),foto('m_wiese','leafy_grass',3.0,(.55,1,.40),.8,1.1,.4),None,0); Z = gebirge(48,250,200,64,2.6,20)
    G = [grasbueschel(70,.15,i,.011,.30) for i in range(3)]; saeen(G,[(rnd.uniform(-7,8),1.5+22*rnd.random()**1.4,0,rnd.uniform(.7,1.2)) for _ in range(2600)]); [setattr(q,'location',(0,300,-50)) for q in G]
    P = []
    while len(P) < 170:
        x,y = rnd.uniform(-60,60),rnd.uniform(24,95)
        if abs(x-9) > 6: P.append((x,y,(Z(x,y) if y > 48 else 0)-.3,rnd.uniform(1.0,1.9)))
    wald(P); N = Netze(); m = farbe('creme')   # Schanze
    B = [(9,44+3.1*i,3.6+24*(i/14)**1.9) for i in range(15)]; netz([(x+s*1.7,y,z) for x,y,z in B for s in (-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(14)],mat('schanzenspur',(.80,.86,.92),.4)); [schlauch([(x+s*1.8,y,z+.35) for x,y,z in B],.20,farbe('orange')) for s in (-1,1)]
    for x,y,z in B[1:]: [N.z((x+s*1.5,y,z/2-.2),.14,z-.4,'metall',8) for s in (-1,1)]
    N.q((9,89,29.5),(5,4,5),'rot'); N.q((9,86.9,30.2),(4.4,.2,1.6),'glas'); N.fertig()
    D = [statist((.10,.24,.42),(.30,.16,.08),dick=1.05), statist((.70,.16,.08),(.10,.05,.03),haarform='bob'), statist((.14,.36,.20),(.55,.52,.50),haarform='kurz',dick=1.15)]
    for i,(F,t) in enumerate(zip(D,('9,5','9,5','2,0'))):
        F.ort(-1.35+1.30*i,7.0,0,0); F.K.rotation_euler = (-.38,0,.22-.10*i); tafel(F,t,(.0,-.56,1.98 if i < 2 else 1.62)); F.K.location.z += 0
        F.arme[0].setze(((-.38,0,1.16),(-.55,-.30,1.15),(-.20,-.55,1.35 if i < 2 else 1.10))); F.arme[1].setze(((.38,0,1.16),(.55,-.30,1.15),(.20,-.55,1.35)) if i < 2 else ((.38,0,1.16),(.62,.05,1.45),(.74,.15,1.86)))
    quader((-.05,6.35,.50),(4.3,.10,1.0),farbe('orange'),None,.03); quader((-.05,6.55,1.02),(4.5,.65,.07),farbe('weiss'),None,.02); schrift('RICHTER',(-.05,6.29,.36),.36,farbe('creme'))
    for F in D: [setattr(c,'location',(c.location.x,c.location.y,c.location.z+.42)) for c in F.w.children if c.name.startswith('Tafel')]
    R = ruediger(2,.8); R.knie_an(); E_ = gelenk('Flug',None,(1.55,12.4,7.0)); E_.rotation_euler = (.10,.10,-.28); R.w.parent = E_; R.renn(.36,3.1,1.02); R.w.location = (0,0,0); R.K.rotation_euler = (-.72,0,0); R.strähne.rotation_euler = (.8,0,0); T = tonne(); T.parent = E_; T.location = (0,-1.75,.15); T.rotation_euler = (-1.0,0,0); [a.setze(((a.s*.40,0,1.24),(a.s*.56,-.18,1.52),(a.s*.26,-.22,1.92))) for a in R.arme]
    class _L: A = gelenk('X',None,(1.9,13.0,6.4))
    F = anhang(_L,-3.0,3.0,True); bpy.context.view_layer.update(); hebe = [o for o in bpy.context.scene.objects if o.name.startswith('Stuhl')]; [setattr(o,'location',(o.location.x,o.location.y,6.6)) for o in hebe]; kamera_ = Kam(26); kamera_((-.95,.6,1.35),(.25,8.0,4.05),25,.03)
def ballen(ort, s, seed=0, dicht=26):
    """Haufenwolke: fester Kern, weicher Rand."""
    rnd = random.Random(seed); g = gelenk('Wolke',None,ort); g.scale = (s,)*3; k = mat('wolkenkern',(.93,.94,.97),1); d = dunst('wolkenrand',(.95,.96,1.0),.85)
    for i in range(dicht): a = rnd.uniform(0,6.3); q = rnd.random()**.6; x,y = 2.0*q*cos(a),1.0*q*sin(a); r_ = (.95-.45*q)*rnd.uniform(.8,1.1); z = .45*(1-q)+rnd.uniform(-.1,.35); kugel((x,y,z),r_*.86,k,g); kugel((x,y,z),r_*1.10,d,g)
    return g
def windel(ort, rot, s=1):
    g = gelenk('Windel',None,ort); g.rotation_euler = rot; g.scale = (s,)*3; w = mat('windel',(.93,.93,.95),.8); b = mat('windelb',(.25,.60,.85),.5); o = schnitt(kugel((0,0,0),(.30,.22,.26),w,g),lambda c: c.z > .22 or (abs(c.x) > .45 and c.z < -.1)); q = o.modifiers.new('d','SOLIDIFY'); q.thickness = .14; ring((0,0,.055),1,.05,w,g,(0,0,0),(.29,.215,.8)); [quader((x_*.17,-.205,.03),(.13,.03,.06),b,g,.01,(0,0,-x_*.35)) for x_ in (-1,1)]; kugel((0,-.02,-.02),(.20,.14,.10),mat('inhalt',(.23,.10,.025),.35),g); return g
def wolke():
    """Zeile 7: Die Tonne parkt in einer Wolke, über Bremen regnet es Windeln."""
    strasse(); verkehr(); passanten(leute(),GEHER)(.2,60); rnd = random.Random(5); g = ballen((.3,6,27.5),1.35,3); T = tonne(); T.location = (.55,5.0,30.4); T.rotation_euler = (pi-.42,.25,.35); T.scale = (1.25,)*3
    for o in T.children:
        if abs(o.location.z-1.17) < .01: o.location = (0,-.62,1.32); o.rotation_euler = (1.35,0,0)
    ballen((-6.5,20,24),1.3,8); ballen((7.5,26,26),1.5,11)
    for i in range(46): z = 28.8-20*rnd.random()**1.3; r_ = .5+.06*(29-z); windel((.35+rnd.gauss(0,1)*r_,3.9+rnd.gauss(0,.8)*r_,z),(rnd.uniform(0,6),rnd.uniform(0,6),rnd.uniform(0,6)),1.0)
    k = Kam(28); k((-1.1,-3.8,32.6),(.35,6.2,26.4),27,.04)
def leiterbild():
    """Zeile 8: die kleine Leiter."""
    strasse(); verkehr((3,4)); passanten(leute(),GEHER)(.2,9); L = leiter(200); L.location = (.45,9.2,0); L.rotation_euler = (.0,0,0); bpy.data.materials['leiter'].node_tree.nodes; ballen((.6,10.2,31),2.3,3); T = tonne((.9,8.3,33.0)); T.scale = (1.6,)*3; T.rotation_euler = (pi-.5,.3,.2)
    R = ruediger(3,.4); R.knie_an(); R.ort(.45,8.62,2.05,pi); R.arme[0].setze(((-.40,0,1.24),(-.58,-.22,1.40),(-.28,-.50,1.75))); R.arme[1].setze(((.40,0,1.24),(.60,-.24,1.18),(.28,-.50,1.38))); R.K.rotation_euler = (.10,0,-1.15)
    class _L: A = gelenk('X',None,(0,0,0))
    F = anhang(_L,-1.35,8.6,False); F.K.rotation_euler = (-.45,0,.55); zylinder((1.75,8.8,.45),.03,.9,farbe('metall')); k = Kam(24); k((-.35,2.9,.75),(.35,9.0,5.1),21,.02)
umgebung.M = {f.__name__: f for f in (start,rad,gaerten,blitz,pause,schanze,wolke,leiterbild)}
if __name__ == '__main__': umgebung.los()
