"""Folge 1 im neuen Look, Szene für Szene als Standbild. Aufruf: python folge_01_bilder.py <Motiv> <aus.png> [Höhe] [Samples]"""
import umgebung
FILM = False   # im Film werden manche Teile einzeln bewegt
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
    siedlung(); R = ruediger(0,.1); R.ort(-1.72,-.35,.03,.10); T = tonne((-.72,-.30,.03)); R.arme[1].setze(GRIFF); R.arme[0].setze(STEH_L); R.K.rotation_euler = (0,0,.12); V_ = taube((-.76,-.31,1.235),-.5); umland(48,True,7,30); luftdunst(); k = Kam(30); k((-2.35,-5.9,1.20),(-1.12,1,1.58),30,.02)
    return dict(locals())
def rad():
    """Zeile 2: Das Rad klemmt, Nahaufnahme am Boden, er rüttelt."""
    siedlung(); R = ruediger(0,.1); A = gelenk('Kipp',None,(-1.05,-.45,.03)); A.rotation_euler = (-.10,.13,.35); B = tonne(); B.parent = A; R.ort(-1.25,.75,.03,.05); [a.setze(((a.s*.40,0,1.24),(a.s*.52,-.40,1.10),(a.s*.26,-.80,1.12))) for a in R.arme]; R.K.rotation_euler = (.42,0,.05); umland(48,True,7,30); luftdunst(); k = Kam(24); k((-2.05,-2.55,.34),(-1.02,.1,.92),24,.05)
    return dict(locals())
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
def grillplatz(x, y, z=0, dreh=0, winkt=False, blick=0):
    """Der Grillmann steht einfach schon da und grillt. An jedem Ort."""
    g = gelenk('Grillplatz',None,(x,y,z)); g.rotation_euler[2] = dreh; F = griller(g); F.w.scale = (.98,)*3; F.w.location = (0,0,.02); G = grill(g,(0,-.78,.62)); [schlauch([(.24*cos(q),-.78+.24*sin(q),.72),(.36*cos(q),-.78+.36*sin(q),.02)],.016,farbe('metall'),g) for q in (.5,2.6,4.7)]
    F.arme[0].setze(((-.40,0,1.16),(-.62,-.10,.96),(-.46,-.34,.98))); F.arme[1].setze(((.40,0,1.16),(.66,-.06,1.32),(.62,-.20,1.74)) if winkt else ((.40,0,1.16),(.62,-.22,1.04),(.32,-.56,1.14)))
    if not winkt: [schlauch([(.32,-.60,1.12),(.10+o,-.80,.99)],.012,farbe('metall'),F.w) for o in (-.03,.03)]
    F.K.rotation_euler = (.05,0,blick); return F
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
        latten(-7.5,9.0,y,(X-1.0,X+.85) if i < 1 else (X-.85,X+.85)); [N.q((X+s*.95,y,.50),(.10,.04,.95),'creme',0,s*.45) for s in (-1,1)]
    for i in range(0 if FILM else 40): a = rnd.uniform(0,6.3); r = rnd.uniform(.9,2.4); N.q((X+r*cos(a)*1.0,12.9+rnd.uniform(-.9,.7),.4+abs(r*sin(a))*1.1),(.10,.035,rnd.uniform(.3,.85)),'creme',rnd.random()*3,rnd.random()*3)
    for s in (-1,1):
        for i,(f,y) in enumerate((('putz0',15),('putz3',24.5),('putz5',34))) if s < 0 else enumerate((('putz2',17),('putz1',27),('putz5',37))): landhaus(s*8.6+.6,y,f,s*pi/2*.92,6.0)
    HE = [busch(None,3+i,520,.055) for i in range(2)]; BL = [busch(q,8+i,130,.05) for i,q in enumerate(((.85,.07,.05),(.95,.42,.04),(.80,.12,.40),(.90,.86,.80),(.95,.70,.06)))]
    for i in range(54): s = -1 if i%2 else 1; c,_ = kopie(BL[i%5]); c.location = (X+s*rnd.uniform(1.7,4.6),rnd.uniform(7,33),.2); q = rnd.uniform(.7,1.1); c.scale = (q,)*3
    B = fernsicht(rnd,34,42,85)
    for x,y,q in ((-4.0,13,.9),(5.3,12.6,.85),(-4.2,21,1.0),(5.6,23,1.0),(-4.6,30,1.1)): c,_ = kopie(B[int(y)%3]); c.location = (x,y,0); c.scale = (q,)*3
    N.z((-2.1,13.2,.20),1.0,.40,'blau',32); N.z((-2.1,13.2,.41),.92,.02,'glas',32); [N.z((x,19,1.0),.04,2.0,'metall',8) for x in (-3.4,5.0)]; schlauch([(-3.4,19,1.95),(.8,19,1.80),(5,19,1.95)],.010,farbe('weiss')); [N.q((-2.9+.75*i,19,1.55),(.55,.02,.58),('orange','weiss','tuerkis','rot','weiss','gelb')[i%6]) for i in range(11) if i not in (4,5)]
    N.fertig(); L = Lauf(X); L(.42,lambda t: 13.6-V*t); F = grillplatz(-.75,12.0,0,.25,False,.35); [setattr(q,'location',(0,300,-50)) for q in G+HE+BL]
    for o,_a,_b,f in L.P: o.data.materials[0] = farbe('creme')
    umland(48,True,7,30); luftdunst(); k = Kam(28); k((-1.6,2.6,.95),(.35,11.2,1.65),30,-.04)
    return dict(locals())
def blitz():
    """Zeile 4: mit Grill durch die Innenstadt."""
    strasse(); verkehr(); PA = passanten(leute(),GEHER); PA(.2,9); L = Lauf(.35); L(.42,lambda t: 13.6-V*t); B = gelenk('Blitzer',None,(-3.05,10.4,0)); B.rotation_euler[2] = .5; zylinder((0,0,.7),.07,1.4,mat('mast',(.05,.055,.07),.4),B); quader((0,0,1.75),(.60,.55,.92),mat('blitzkasten',(.95,.30,.04),.35),B,.07); [kugel((0,-.27,1.75+o),(.15,.06,.15),mat('linse',(.02,.05,.08),.05) if o < 0 else leucht('blitzlicht',(1,.97,.9),30),B) for o in (.20,-.18)]
    F = grillplatz(-1.75,11.3,0,.35,True,.25); k = Kam(28); k((-1.35,2.7,1.15),(-.45,11,2.0),27,.04)
    return dict(locals())
def muellwagen(text='PAUSE SEIT 2009'):
    """Müllwagen, Heck bei y = 0, Front nach +y."""
    N = Netze(); O_ = mat('wagen_o',(.90,.26,.02),.28); T_ = mat('wagen_t',(.02,.24,.27),.35); g = gelenk('Wagen'); quader((0,3.2,2.05),(2.3,4.6,2.5),T_,g,.10); quader((0,6.6,1.75),(2.25,1.7,2.3),O_,g,.18); quader((0,.55,1.95),(2.3,1.0,2.3),O_,g,.10); quader((0,.10,1.85),(1.75,.30,1.35),mat('schlund',(.015,.015,.018),.8),g,.05)
    for s in (-1,1): quader((s*1.02,.02,1.95),(.24,.22,2.3),O_,g,.04); [N.q((s*1.02,-.10,z),(.17,.03,.22),f) for z,f in ((1.15,'rot'),(1.42,'gelb'))]; N.q((s*.80,-.05,3.02),(.3,.10,.10),'gelb')
    for i in range(12): N.q((-1.045+.19*i,-.40,.60),(.12,.02,.13),'rot' if i%2 else 'weiss')
    N.q((0,-.12,.60),(2.3,.56,.12),'metall'); N.q((0,3.6,.72),(1.9,6.4,.24),'metall'); N.z((-.7,1.0,3.22),.13,.22,'orange',16); N.z((.7,1.0,3.22),.13,.22,'orange',16)
    for x in (-.95,.95):
        for y in (1.7,2.9,6.5): zylinder((x,y,.50),.50,.34,mat('gummi',(.02,.02,.022),.8),g,(0,pi/2,0),.06); zylinder((x*1.19,y,.50),.24,.03,farbe('metall'),g,(0,pi/2,0))
    N.fertig(g); schrift(text,(0,.046,2.86),.20,mat('dunkel',DUNKEL,.15),g); return g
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
    strasse(); A = autos(); parker(A,[(j,3.35,30-j*7.0,0) for j in (0,1,2)]+[(j,-3.35,33-j*6.4,pi) for j in (0,1,2,4)]); weg(A); PA = passanten(leute(),[g for g in GEHER if g[2] > 14]); PA(.2,30); W = muellwagen(); W.location = (.75,8.0,0)
    A_ = statist((1,.25,.02),(.42,.38,.34),dick=1.18,hose=(.80,.20,.02)); weste(A_.w,1.18); helm(A_.K); A_.w.scale = (.95,)*3; A_.w.location = (.25,7.72,.28); sitzen(A_,-1.35); [a.setze(((a.s*.40,0,1.16),(a.s*.60,-.28,.98),(a.s*.17,-.56,1.22))) for a in A_.arme]; brot(A_.w,(0,-.66,1.30)); A_.K.rotation_euler = (.05,0,.50); kugel((.30,-.32,-.12),(.13,.11,.12),A_.K.children[0].data.materials[0],A_.K)
    s,K = skelett(); s.scale = (.92,)*3; s.location = (1.32,7.78,.28); K.rotation_euler = (.10,.16,-.10); brot(s,(0,-.66,1.08)); f = farbe('weiss'); fa = mat('faden',(.85,.85,.85),.6)
    c = Vector((.80,7.60,1.95))   # Spinnennetz zwischen den beiden
    for i in range(8): a = i*pi/4; schlauch([c,c+Vector((.30*cos(a),0,.30*sin(a)))],.0035,fa)
    for r_ in (.08,.15,.22,.28): schlauch([c+Vector((r_*cos(i*pi/4),0,r_*sin(i*pi/4))) for i in range(9)],.0028,fa)
    kugel(c+Vector((.05,-.02,-.03)),.028,mat('dunkel',DUNKEL,.15)); quader((.82,7.68,.75),(.30,.24,.18),mat('dose',(.05,.30,.40),.3),None,.03); zylinder((.80,7.45,.80),.07,.26,mat('thermos',(.70,.08,.05),.25),None,(0,0,0),.02)
    L = Lauf(-1.95); L(.42,lambda t: 20-V*t); V_ = taube((-.35,6.6,.0),.5); k = Kam(30); k((.10,2.6,1.35),(.42,8,1.95),30,.02)
    return dict(locals())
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
        F.ort(-1.35+1.30*i,7.0,0,0); F.K.rotation_euler = (-.38,0,.22-.10*i); tafel(F,t,(.0,-.56,1.98) if i < 2 else (-.62,-.56,1.98)); F.K.location.z += 0
        F.arme[0].setze(((-.38,0,1.16),(-.55,-.30,1.15),(-.20 if i < 2 else -.60,-.55,1.35))); F.arme[1].setze(((.38,0,1.16),(.55,-.30,1.15),(.20,-.55,1.35)) if i < 2 else ((.38,0,1.16),(.62,.05,1.45),(.74,.15,1.86)))
    quader((-.05,6.35,.50),(4.3,.10,1.0),farbe('orange'),None,.03); quader((-.05,6.55,1.02),(4.5,.65,.07),farbe('weiss'),None,.02); schrift('RICHTER',(-.05,6.29,.36),.36,mat('dunkel',DUNKEL,.15))
    for F in D: [setattr(c,'location',(c.location.x,c.location.y,c.location.z+.42)) for c in F.w.children if c.name.startswith('Tafel')]
    R = ruediger(2,.8); R.knie_an(); E_ = gelenk('Flug',None,(.55,10.4,5.2)); E_.rotation_euler = (.10,.10,-.28); R.w.parent = E_; R.renn(.36,3.1,1.02); R.w.location = (0,0,0); R.K.rotation_euler = (-.72,0,0); R.strähne.rotation_euler = (.8,0,0); T = tonne(); T.parent = E_; T.location = (0,-1.75,.15); T.rotation_euler = (-1.0,0,0); [a.setze(((a.s*.40,0,1.24),(a.s*.56,-.18,1.52),(a.s*.26,-.22,1.92))) for a in R.arme]
    kamera_ = Kam(26); kamera_((-.95,.6,1.35),(.25,8.0,3.95),25,.03)
    return dict(locals())
def ballen(ort, s, seed=0, dicht=26, rand=True):
    """Haufenwolke: fester Kern, weicher Rand."""
    rnd = random.Random(seed); g = gelenk('Wolke',None,ort); g.scale = (s,)*3; k = mat('wolkenkern',(.93,.94,.97),1); d = dunst('wolkenrand',(.95,.96,1.0),.85); p_ = principled(k); p_.inputs['Emission Color'].default_value = (.62,.72,.95,1); p_.inputs['Emission Strength'].default_value = .35
    for i in range(dicht): a = rnd.uniform(0,6.3); q = rnd.random()**.6; x,y = 2.0*q*cos(a),1.0*q*sin(a); r_ = (.95-.45*q)*rnd.uniform(.8,1.1); z = .45*(1-q)+rnd.uniform(-.1,.35); kugel((x,y,z),r_*.86,k,g); kugel((x,y,z),r_*1.10,d,g) if rand else None
    return g
def luftdunst(d=1150, farbe_=(.50,.64,.86), staerke=.95, ab=60):
    """Ferne Dinge werden blasser und blauer, wie in echter Luft. Als letztes in der Szene aufrufen."""
    for m in list(bpy.data.materials):
        if not m.node_tree: continue
        nt = m.node_tree; N, V = nt.nodes, nt.links.new; p_ = next((n for n in N if n.type == 'BSDF_PRINCIPLED'),None); o = next((n for n in N if n.type == 'OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links or any(n.type in ('BSDF_TRANSPARENT','BSDF_GLASS','EMISSION') for n in N): continue
        alt = o.inputs[0].links[0].from_socket
        c = N.new('ShaderNodeCameraData'); a = N.new('ShaderNodeMapRange'); a.inputs['From Min'].default_value = ab; a.inputs['From Max'].default_value = d; a.inputs['To Max'].default_value = .88; q = N.new('ShaderNodeMath'); q.operation = 'POWER'; q.inputs[1].default_value = .75; e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*farbe_,1); e.inputs[1].default_value = staerke; x = N.new('ShaderNodeMixShader')
        V(c.outputs['View Distance'],a.inputs[0]); V(a.outputs[0],q.inputs[0]); V(q.outputs[0],x.inputs[0]); V(alt,x.inputs[1]); V(e.outputs[0],x.inputs[2]); V(x.outputs[0],o.inputs[0])
def umland(y0=95, stadt_=True, seed=5, innen=0):
    """Welt bis zum Horizont: Häuser, Felder, Wege, Wälder, Hügel. Es gibt keine Kante."""
    rnd = random.Random(seed); n = 170; X = lambda i: 1500*math.copysign(abs(2*i/n-1)**1.7,2*i/n-1); Y = lambda j: y0-30+2100*(j/n)**1.8
    H = lambda x,y: max(0,(hoch(x*.10,y*.10,3.1)+.55))*62*min(1,max(0,(y-y0-140)/900))**1.1+30*max(0,min(1,(y-y0-900)/900))+(abs(x)/260)**2*min(1,max(0,(y-y0)/300))*.6
    v = [(X(i),Y(j),H(X(i),Y(j))-.14) for j in range(n+1) for i in range(n+1)]
    T = [('acker%d'%k,t) for k,t in enumerate(((.62,1.0,.36),(1.7,1.25,.36),(.95,1.15,.40),(1.35,.85,.42),(.42,.72,.30),(1.9,1.6,.30)))]; M_ = [foto(a,'leafy_grass',11.0,t,.4,1.05,.3) for a,t in T]; W_ = foto('waldboden','leafy_grass',7.0,(.22,.42,.18),1,.8,.4); F = [[] for _ in range(7)]
    def feld(x, y):
        a = x*.94+y*.34+14*sin(y*.011); b = y*.94-x*.34+18*sin(x*.009); g = 62 if y < 700 else 120; i,j = int(a//g),int(b//(g*.7)); return 6 if hoch(x*.21,y*.21,1.3) > .85 else (i*7+j*13+i*j*3)%6
    for j in range(n):
        for i in range(n): k = j*(n+1)+i; F[feld((X(i)+X(i+1))/2,(Y(j)+Y(j+1))/2)].append((k,k+1,k+n+2,k+n+1))
    for f,m in zip(F,M_+[W_]):
        if f: o = netz(v,f,m); [setattr(q,'use_smooth',True) for q in o.data.polygons]
    for sx in (-1,1): quader((sx*880,y0-200,-.16),(1720 if stadt_ else 1600,360,.02),M_[0],None,0)
    BA = [baum(31),baum(32),baum(37)]
    for b in BA:   # ferne Bäume: Äste weg, einfacher Stamm als Netz (spart viel Speicher)
        for c in list(b.children):
            if c.type == 'CURVE': bpy.data.objects.remove(c)
        t_ = Netze(); t_.z((0,0,1.6),.12,3.2,'holz',8,.07); t_.fertig(b,0)
    def pflanz(x, y, z, g): c,_ = kopie(BA[rnd.randrange(3)]); c.location = (x,y,z); c.scale = (g,g,g*rnd.uniform(.85,1.1)); c.rotation_euler[2] = rnd.uniform(0,6)
    z_ = 0
    for _ in range(9000):
        x,y = rnd.uniform(-420,420),y0+20+900*rnd.random()**1.5
        if abs(x) < y*.75+30 and feld(x,y) == 6: pflanz(x,y,H(x,y)-.3,rnd.uniform(1.8,3.0)); z_ += 1
        if z_ > 620: break
    for k in range(9):   # Alleen und Feldhecken
        a = rnd.uniform(-.5,.5); x = rnd.uniform(-160,160); y = y0+60+k*42
        for q in range(22): pflanz(x+q*7*cos(a),y+q*7*sin(a),H(x+q*7*cos(a),y+q*7*sin(a))-.2,rnd.uniform(1.0,1.6))
    N = Netze()
    def haus(x, y, z, b, t, h, w, f, dach):
        c,d = cos(w),sin(w); P_ = lambda a,e,q: (x+a*c-e*d,y+a*d+e*c,z+q); N.q((x,y,z+h/2),(b,t,h),f,w); vv,ff = N._l(dach,False); k = len(vv); g = t*.42; vv += [P_(s*(b/2+.3),e,q) for s in (-1,1) for e,q in ((-t/2-.4,h-.25),(0,h+g),(t/2+.4,h-.25))]; ff += [(k,k+3,k+4,k+1),(k+1,k+4,k+5,k+2)]; vv,ff = N._l(f,False); k = len(vv); vv += [P_(s*b/2,e,q) for s in (-1,1) for e,q in ((-t/2,h),(0,h+g-.15),(t/2,h))]; ff += [(k,k+1,k+2),(k+3,k+5,k+4)]
        N.q(P_(b*.25,t*.18,h+g*.8),(.7,.7,1.6),'putz3',w)
        for s in (-1,1):
            for e in range(int(h//2.7)):
                for u in range(int(b//2.3)): N.q(P_(-b/2+1.3+u*2.3,s*(t/2+.02),1.6+e*2.7),(1.0,.06,1.35),'zimmer',w); N.q(P_(-b/2+1.3+u*2.3,s*(t/2+.05),.86+e*2.7),(1.25,.16,.10),'creme',w)
    def ok(x, y): return (abs(x) > innen or y > y0+8) and not (innen and -30 < y < 19)   # Die Straße vor dem Haus bleibt auf ganzer Länge frei
    if innen:   # Vorstadtstraße läuft nach beiden Seiten bis zum Horizont weiter, mit Häusern links und rechts
        as_ = bpy.data.materials['m_asphalt']
        for sx,x0 in ((-1,60),(1,120)):
            quader((sx*(x0+520)/2,-7.2,-.07),(520-x0,7.2,.1),as_,None,0); [N.q((sx*(x0+520)/2,y,0),(520-x0,b_,h_),f) for y,b_,h_,f in ((-2.35,2.3,.10,'gehweg'),(-3.55,.18,.12,'bord'),(-12.1,2.3,.10,'gehweg'),(-10.9,.18,.12,'bord'))]
        for i in range(34):
            for x,y in ((-34-12*i,10.8),(-34-12*i,-21.5),(80+12*i,10.8),(100+12*i,-21.5)):
                haus(x+rnd.uniform(-1,1),y+rnd.uniform(-.8,.8),-.05,rnd.uniform(7.5,9.5),7,5.4,0,'putz%d'%rnd.randrange(7),rnd.choice(('ziegel','ziegel','schiefer')))
                if rnd.random() < .7: pflanz(x+6,y-5.2 if y > 0 else y+5.2,0,rnd.uniform(.7,1.0))
    if stadt_:
        for yy in range(-24,int(y0)+95,15):   # Häuserblöcke neben und hinter der Hauptstraße
            for q in range(-10,11):
                x = q*13.5+(yy%4)+rnd.uniform(-1.5,1.5); y = yy+rnd.uniform(-1.5,1.5); dicht = 1-max(0,(math.hypot(x,(y-30)*.8)-70)/75)
                if not ok(x,y) or rnd.random() > dicht*.95: continue
                haus(x,y,H(x,y)-.1,rnd.uniform(8,11.5),rnd.uniform(7,8.5),rnd.choice((5.4,5.4,8.1,8.1,10.8)),rnd.choice((0,pi/2,pi,.08)),'putz%d'%rnd.randrange(7),rnd.choice(('ziegel','ziegel','ziegel','schiefer')))
                if rnd.random() < .8: pflanz(x+rnd.choice((-6.8,6.8)),y+rnd.uniform(-4,4),0,rnd.uniform(.8,1.3))
        for yy in range(-31,int(y0)+90,30): [N.q((sx*82,yy+.2,-.06),(118,4.4,.06),'grau') for sx in (-1,1)]
    for cx,cy in ((-190,y0+330),(150,y0+260),(330,y0+560),(-60,y0+620)):   # Dörfer in der Ferne
        for _ in range(26): x,y = cx+rnd.gauss(0,26),cy+rnd.gauss(0,18); haus(x,y,H(x,y)-.3,rnd.uniform(8,11),8,5.4,rnd.uniform(0,3),'putz%d'%rnd.randrange(7),'ziegel')
        N.z((cx,cy,H(cx,cy)+8),2.4,18,'putz5',4); N.z((cx,cy,H(cx,cy)+22),2.9,11,'schiefer',8,.05)
    N.fertig(None,0); [setattr(b,'location',(0,300,-60)) for b in BA]; return H
def klorolle(ort, rot, s=1, lang=3.0, seed=0):
    """Klopapierrolle im freien Fall, die Bahn weht nach oben."""
    g = gelenk('Rolle',None,ort); g.rotation_euler = (0,0,rot); g.scale = (s,)*3; w = mat('klopapier',(.92,.92,.93),.9); pp = mat('papprolle',(.42,.26,.13),.85); n = 40
    kipp = gelenk('Kipp',g); kipp.rotation_euler = (.25,.35,0)
    v = [(x,r*cos(a*2*pi/n),r*sin(a*2*pi/n)) for x,r in ((-.17,.075),(-.17,.21),(.17,.21),(.17,.075)) for a in range(n)]; netz(v,[(k*n+a,k*n+(a+1)%n,(k+1)*n+(a+1)%n,(k+1)*n+a) for k in range(3) for a in range(n)],w,kipp)
    v = [(x,.074*cos(a*2*pi/n),.074*sin(a*2*pi/n)) for x in (-.172,.172) for a in range(n)]; netz(v,[(a,(a+1)%n,n+(a+1)%n,n+a) for a in range(n)],pp,kipp)
    m = 70; v = []
    for i in range(m+1):
        u = i/m; z = lang*u; x = .28*sin(u*lang*1.9+seed)*u**.6; y = .205+.30*sin(u*lang*2.6+seed*2)*u**.7; d = .9*u*sin(u*lang*1.3+seed); v += [(x-.165*cos(d),y-.165*sin(d),z),(x+.165*cos(d),y+.165*sin(d),z+.03*sin(i))]
    o = netz(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(m)],w,kipp); [setattr(q,'use_smooth',True) for q in o.data.polygons]; return g
def wolke():
    """Zeile 7: Die Tonne parkt in einer Wolke, über Bremen regnet es Windeln."""
    strasse(); verkehr(); PA = passanten(leute(),GEHER); PA(.2,60); rnd = random.Random(5); g = ballen((.3,6,27.5),1.35,3); T = tonne(); T.location = (.55,5.0,30.4); T.rotation_euler = (pi-.42,.25,.35); T.scale = (1.25,)*3
    for o in T.children:
        if abs(o.location.z-1.17) < .01: o.location = (0,-.62,1.32); o.rotation_euler = (1.35,0,0)
    ballen((-6.5,20,24),1.3,8); ballen((7.5,26,26),1.5,11)
    KL = []
    for i in range(20): z = 24.5-18*rnd.random()**1.1; r_ = .8+.11*(29-z); KL.append(klorolle((.35+rnd.gauss(0,1)*r_,3.9+rnd.gauss(0,.7)*r_,z),rnd.uniform(0,6),rnd.uniform(1.3,1.8),rnd.uniform(1.2,2.0),i*1.3))
    KL += [klorolle((-1.30,-.35,28.35),.5,1.35,.95,1), klorolle((1.75,.9,27.2),-.4,1.5,1.2,2.4)]; umland(100,True,5,24); luftdunst(); k = Kam(28); k((-.9,-3.6,32.2),(.30,6.2,26.6),27,.04)
    return dict(locals())
def leiterbild():
    """Zeile 8: die kleine Leiter."""
    strasse(); verkehr((3,4)); PA = passanten(leute(),GEHER); PA(.2,9); L = leiter(200); L.location = (.45,9.2,0); L.rotation_euler = (.0,0,0); ballen((.6,10.2,31),2.3,3,60,False); bpy.data.materials['wolkenkern'].node_tree.nodes; pk = principled(bpy.data.materials['wolkenkern']); pk.inputs['Emission Color'].default_value = (.80,.86,1,1); pk.inputs['Emission Strength'].default_value = .55; T = tonne((.9,8.3,33.0)); T.scale = (1.6,)*3; T.rotation_euler = (pi-.5,.3,.2)
    R = ruediger(3,.4); R.knie_an(); R.ort(.45,8.62,2.05,pi); R.arme[0].setze(((-.40,0,1.24),(-.58,-.22,1.40),(-.28,-.50,1.75))); R.arme[1].setze(((.40,0,1.24),(.60,-.24,1.18),(.28,-.50,1.38))); R.K.rotation_euler = (.10,0,-1.15)
    k = Kam(24); k((-.35,2.9,.75),(.35,9.0,5.1),21,.02)
    return dict(locals())
def wasser(name='meer', f=(.010,.16,.20), koernung=.55, kraft=.5):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = mat(name,f,.06); nt = m.node_tree; N, V = nt.nodes, nt.links.new; c = N.new('ShaderNodeTexCoord'); t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = koernung; t.inputs['Detail'].default_value = 7; b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = kraft; b.inputs['Distance'].default_value = .5; V(c.outputs['Object'],t.inputs['Vector']); V(t.outputs[0],b.inputs['Height']); V(b.outputs[0],principled(m).inputs['Normal']); return m
def netzkopien(P, m, seg=(14,8)):
    """Viele Kugeln (x,y,z,rx,ry,rz) als ein einziges Netz."""
    v, f = [], []; a_,b_ = seg
    for x,y,z,rx,ry,rz in P:
        k = len(v); v += [(x+rx*sin(pi*j/b_)*cos(2*pi*i/a_),y+ry*sin(pi*j/b_)*sin(2*pi*i/a_),z+rz*cos(pi*j/b_)) for j in range(b_+1) for i in range(a_)]; f += [(k+j*a_+i,k+(j+1)*a_+i,k+(j+1)*a_+(i+1)%a_,k+j*a_+(i+1)%a_) for j in range(b_) for i in range(a_)]
    o = netz(v,f,m); [setattr(q,'use_smooth',True) for q in o.data.polygons]; return o
def flaeche_(y0, y1, breit, z, m, wellen=.15, n=120):
    v = [(breit*(2*i/n-1),y0+(y1-y0)*(j/n)**1.6,z+wellen*(sin(breit*(2*i/n-1)*.5+j*.7)+sin(j*1.3+i*.6))) for j in range(n+1) for i in range(n+1)]; o = netz(v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],m); [setattr(q,'use_smooth',True) for q in o.data.polygons]; return o
def flugzeug():
    """Zeile 9: Reihe zwölf, der Grillmann auf der Tragfläche."""
    stadt.licht(); rnd = random.Random(9); wk = mat('wolkenkern',(.93,.94,.97),1); flaeche_(12,900,900,-11,wk,.9); netzkopien([(rnd.uniform(-160,160)*q,20+260*q,-10.5,*(rnd.uniform(3,9)*(.5+q),)*2,rnd.uniform(2,5)*(.5+q)) for q in [rnd.random()**1.2 for _ in range(420)]],wk,(20,10))
    cx, cz, a, b = .40, 1.98, .95, 1.14; ra = mat('rahmen',(.90,.88,.84),.45); ka = mat('kabine',(.74,.71,.66),.65); v, f = [], []; n = 72
    for i in range(n): w = 2*pi*i/n; c, s_ = cos(w), sin(w); se = lambda q,m: math.copysign(abs(q)**m,q); m = max(abs(c),abs(s_)); v += [(cx+a*se(c,.62),.95,cz+b*se(s_,.62)),(cx+7*c/m,.95,cz+7*s_/m)]
    netz(v,[(2*i,2*i+1,2*((i+1)%n)+1,2*((i+1)%n)) for i in range(n)],ka); R_ = [v[2*i] for i in range(0,n,2)]; [schlauch([(cx+(x-cx)*q,y_,cz+(z-cz)*q) for x,_,z in R_]+[(cx+(R_[0][0]-cx)*q,y_,cz+(R_[0][2]-cz)*q)],[r_]*37,ra) for q,y_,r_ in ((1,.90,.085),(1.13,.92,.03))]
    quader((cx,.86,cz+.98),(1.75,.05,.42),ra,None,.05); [quader((x,.93,1.9),(.02,.03,8),mat('fuge',(.45,.43,.40),.8),None,0) for x in (-1.35,2.05)]; schrift('REIHE 12',(cx,.90,3.42),.27,mat('kittel',AUBERGINE,.8)); schlauch([(-4,.72,3.86),(4,.72,3.86)],.10,ra); quader((0,.55,4.35),(8,1.0,.75),mat('fach',(.62,.60,.56),.5),None,.12)
    si = foto('sitzstoff','knitted_fleece',.7,(.10,.34,.42),.4,1.3,.2); [(quader((x,.52,.85),(1.15,.32,2.3),si,None,.15),quader((x,.40,1.86),(.86,.10,.40),mat('schoner',(.92,.85,.70),.9),None,.05)) for x in (-1.05,)]; quader((-1.05,.0,.40),(1.15,1.0,.34),si,None,.12)
    A = statist((.55,.60,.20),(.30,.13,.05),dick=1.05); A.w.location = (-.95,-.12,.22); A.w.rotation_euler[2] = .35; sitzen(A,-1.35); A.K.rotation_euler = (-.03,0,.95); A.arme[0].setze(((-.36,0,1.16),(-.55,-.30,.95),(-.20,-.62,.98))); A.arme[1].setze(((.36,0,1.16),(.60,-.30,1.02),(.55,-.58,1.34))); GA = gelenk('Gabel',A.w,(.56,-.66,1.42)); schlauch([(0,0,-.10),(0,0,.24)],.013,farbe('metall'),GA); GW = gelenk('Wurst',GA); schlauch([(-.16,0,.30),(0,-.02,.27),(.16,0,.31)],.050,mat('wurst',(.42,.13,.045),.28),GW)
    quader((.55,-.70,.98),(2.6,.62,.07),ra,None,.03); zylinder((.95,-.68,1.13),.10,.24,mat('saft',(.70,.03,.01),.2)); zylinder((.95,-.68,1.27),.105,.05,ra)
    wm = mat('tragflaeche',(.80,.82,.86),.25); netz([(-1.6,1.3,.62),(3.4,1.3,.62),(3.0,26,2.2),(1.2,26,2.2),(-1.6,1.3,.42),(3.4,1.3,.42),(3.0,26,2.1),(1.2,26,2.1)],[(0,1,2,3),(4,7,6,5),(0,3,7,4),(1,5,6,2),(0,4,5,1)],wm); netz([(3.0,26,2.2),(1.2,26,2.2),(1.6,27.4,5.4),(2.7,27.4,5.4)],[(0,1,2,3)],farbe('orange'))
    F = grillplatz(1.02,3.35,.74,pi-.55); R = ruediger(3,.8); R.ort(-.02,2.35,.62,pi/2-.25); R.K.rotation_euler = (.16,0,-1.05); [q.setze(((q.s*.40,0,1.24),(q.s*.50,-.30,1.42),(q.s*.22,-.60,1.62+.22*q.s))) for q in R.arme]; L = leiter(60); L.location = (.62,2.25,-20); L.rotation_euler = (0,0,pi/2); bpy.data.objects.remove(L) if False else None
    flaeche((.9,-3.8,3.6),(0,.4,1.6),150,2.6,(1,.90,.78)); k = Kam(32); k((-.10,-4.7,2.10),(.06,0,1.93),36,.03)
    return dict(locals())
def moewe(ort, dreh=0, s=1):
    g = gelenk('Möwe',None,ort); g.rotation_euler = (0,0,dreh); g.scale = (s,)*3; w = farbe('weiss'); gr = mat('fluegel',(.45,.50,.56),.7); kugel((0,0,0),(.13,.30,.12),w,g); kugel((0,-.30,.09),.11,w,g); netz([(-.03,-.39,.09),(.03,-.39,.09),(0,-.56,.06),(0,-.40,.13)],[(0,2,3),(1,3,2),(0,1,2)],farbe('orange'),g)
    for x in (-1,1): netz([(x*.08,-.14,.05),(x*.08,.13,.05),(x*.60,.06,.30),(x*.58,-.16,.31),(x*1.15,.16,.18)],[(0,3,2,1),(3,4,2)],gr,g); kugel((x*.075,-.36,.12),.020,mat('dunkel',DUNKEL,.15),g)
    return g
def strandkorb(ort, dreh=0, f='rot', s=1):
    g = gelenk('Korb',None,ort); g.rotation_euler[2] = dreh; g.scale = (s,)*3; h = mat('geflecht',(.62,.42,.20),.8); st = [farbe(f),farbe('weiss')]; quader((0,.05,.32),(1.5,.95,.60),h,g,.05)
    for x in (-.72,.72): quader((x,.05,1.05),(.10,.95,1.0),h,g,.03)
    v = [(x,.52-1.05*(1-cos(a*pi/16)),1.45+.42*sin(a*pi/16)) for x in (-.77,.77) for a in range(9)]; netz(v,[(a,a+1,a+10,a+9) for a in range(8)],h,g).modifiers.new('d','SOLIDIFY').thickness = .06
    for i in range(10): quader((-.63+.14*i,.40,1.05),(.142,.10,.95),st[i%2],g,0); quader((-.63+.14*i,0,.66),(.142,.80,.10),st[i%2],g,0); quader((-.63+.14*i,-.46,1.76),(.142,.03,.22),st[i%2],g,0)
    return g
def boot(ort, dreh=(0,0,0), s=1):
    g = gelenk('Kutter',None,ort); g.rotation_euler = dreh; g.scale = (s,)*3; r = mat('kutter',(.62,.09,.04),.4); w = farbe('weiss'); v = [(x*b,y,z) for y,b in ((-2.6,.05),(-1.6,.75),(0,1.0),(2.2,.85)) for x,z in ((-1,.7+.12*(y<-1)),(-.55,-.35),(.55,-.35),(1,.7+.12*(y<-1)))]; netz(v,[(4*j+i,4*j+i+1,4*j+i+5,4*j+i+4) for j in range(3) for i in range(3)]+[(12,13,14,15)]+[(4*j,4*j+4,4*j+7,4*j+3) for j in range(3)],r,g); quader((0,.7,1.25),(1.1,1.3,1.2),w,g,.05); quader((0,.7,1.92),(1.35,1.6,.12),farbe('tuerkis'),g,.03); [quader((x,.03,1.4),(.40,.03,.45),farbe('glas'),g,0) for x in (-.27,.27)]; schlauch([(0,1.4,1.9),(0,1.4,3.9)],.04,farbe('metall'),g); [schlauch([(0,1.4,3.6),(x*1.7,.6,1.2)],.012,farbe('metall'),g) for x in (-1,1)]; return g
def nordsee():
    """Zeile 10: Die Tonne schlägt ein, das Meer springt hoch."""
    stadt.licht(); rnd = random.Random(10); w = wasser(); ME = flaeche_(7,1500,1500,-.05,w,.10); sa = foto('sand','white_stucco',1.6,(.95,.74,.46),1.2,1.0,.15); flaeche_(-8,9.5,40,.02,sa,.02); gi = mat('gischt',(.86,.93,.97),.55); wd = wasser('wand',(.10,.42,.50),.9,1.0)
    BR = netzkopien([(x,8.6+.5*sin(x*.8)+rnd.uniform(-.25,.25),.05,rnd.uniform(.25,.7),rnd.uniform(.12,.3),.07) for x in [rnd.uniform(-16,16) for _ in range(240)]],gi)
    cx,cy = 1.0,34; n = 150; v = []; Z = [rnd.uniform(.72,1.25) for _ in range(n)]; Z = [(Z[i]+Z[i-1]+Z[i-2])/3+.07*sin(i*.9) for i in range(n)]
    for j in range(15):
        u = j/14; [v.append((cx+(6.2+5.5*u**2+.7*sin(i*.55)*u)*cos(2*pi*i/n),cy+(6.2+5.5*u**2+.7*sin(i*.55)*u)*sin(2*pi*i/n),17*u*Z[i])) for i in range(n)]
    o = netz(v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(14) for i in range(n)],wd); [setattr(q,'use_smooth',True) for q in o.data.polygons]
    P = []
    for _ in range(7000): a = rnd.uniform(0,2*pi); i = int(a/(2*pi)*n)%n; q = rnd.random(); h = 17*Z[i]*(1-.75*q**2.2); r_ = 6.2+5.5*(h/17/Z[i])**2+rnd.uniform(-.3,.45); g = rnd.uniform(.10,.42)*(1.15-.8*q); P.append((cx+r_*cos(a),cy+r_*sin(a),h+rnd.uniform(-.3,1.0),g,g,g*rnd.uniform(1,2.2)))
    for _ in range(2200): a = rnd.uniform(0,2*pi); r_ = rnd.uniform(5,19); g = rnd.uniform(.03,.15); P.append((cx+r_*cos(a),cy+r_*sin(a),6+21*rnd.random()**.8,g,g,g*1.3))
    for _ in range(420): a = rnd.uniform(0,2*pi); r_ = rnd.uniform(6,13); g = rnd.uniform(.4,1.1); P.append((cx+r_*cos(a),cy+r_*sin(a),.1,g,g,g*.5))
    SP = netzkopien(P,gi,(12,7)); T = tonne(); T.location = (cx-.6,cy-12.2,20.5); T.scale = (2.0,)*3; T.rotation_euler = (pi-.5,.45,.3); hf = [bpy.data.objects.new('x',None)]
    KU = boot((-6.0,25,11.5),(.35,-.55,1.0),1.25); FI = [fisch(None,(x,y,z),q) for x,y,z,q,r_,a in ((-2.4,17,8.2,2.4,.9,.2),(4.4,19,12.5,2.6,-.8,.5),(2.6,15,6.0,1.9,.6,2.6),(-4.6,20,17,2.2,-.5,.1))]; MO = [moewe(*q) for q in (((-2.0,9,5.6),.6,1),((2.6,11,7.4),-.5,1),((3.0,8,3.9),.9,.9))]
    strandkorb((-1.95,4.6,0),pi+.35,'rot'); strandkorb((2.75,6.6,0),pi-.3,'blau')
    An = statist((.90,.62,.08),(.90,.62,.08),haarform='muetze',dick=1.05); KR = o; g = klappstuhl(); g.location = (.75,3.2,0); g.rotation_euler[2] = pi-.25; An.w.parent = g; An.w.scale = (.9,)*3; An.w.location = (0,-.12,.08); sitzen(An,-1.35); An.K.rotation_euler = (-.28,0,0); An.arme[0].setze(((-.36,0,1.16),(-.5,-.30,.95),(-.1,-.55,1.0))); An.arme[1].setze(((.36,0,1.16),(.52,-.32,1.0),(.12,-.60,1.12))); schlauch([(0,-.5,1.0),(.05,-1.6,1.9),(.1,-2.9,2.45)],.018,farbe('holz'),g); zylinder((1.55,3.3,.17),.17,.34,farbe('tuerkis'),None,(0,0,0),.03)
    luftdunst(700,(.52,.68,.88),1.0,50); k = Kam(26); k((.25,-1.6,1.55),(.35,12,6.1),24,.03)
    return dict(locals())
def kuh(ort, dreh=0, ring_=True):
    g = gelenk('Kuh',None,ort); g.rotation_euler[2] = dreh; w = farbe('weiss'); b = mat('fell',(.20,.085,.03),.8); ro = mat('maul',(.85,.45,.38),.5); kugel((0,0,1.05),(.52,.92,.52),w,g); [kugel(l,q,b,g) for l,q in (((.24,-.25,1.25),(.32,.38,.34)),((-.28,.40,1.10),(.28,.36,.38)),((.20,.62,1.02),(.34,.30,.34)))]
    [(zylinder((x,y,.32),.11,.64,w,g,(0,0,0),.02),zylinder((x,y,.07),.125,.14,farbe('schwarz') if 'schwarz' in stadt.FARBEN else mat('huf',(.05,.04,.035),.6),g,(0,0,0),.02)) for x in (-.28,.28) for y in (-.52,.55)]; K = gelenk('KuhK',g,(0,-1.02,1.55)); kugel((0,0,0),(.30,.34,.34),b,K); kugel((0,-.26,-.12),(.23,.20,.18),ro,K)
    for x in (-1,1): kugel((x*.36,.06,.10),(.20,.07,.10),b,K); kugel((x*.13,-.27,.13),(.075,.06,.085),farbe('weiss'),K); kugel((x*.13,-.325,.12),.036,mat('dunkel',DUNKEL,.15),K); schlauch([(x*.14,.02,.28),(x*.26,.0,.38),(x*.25,-.02,.52)],[.045,.035,.012],mat('horn',(.82,.72,.52),.5),K); kugel((x*.08,-.45,-.09),.028,mat('dunkel',DUNKEL,.15),K)
    if ring_:
        for i in range(10): a = i*pi/5; schlauch([(.70*cos(a+q*pi/20),-.10+.0*q+.02*sin(q),1.05+.70*sin(a+q*pi/20)) for q in range(5)],.17,farbe('orange' if i%2 else 'weiss'),g)
    return g
def baer(ort, dreh=0, s=1):
    g = gelenk('Bär',None,ort); g.rotation_euler[2] = dreh; g.scale = (s,)*3; b = mat('baerenfell',(.17,.075,.03),.95); h = mat('schnauze',(.42,.25,.13),.9); d = mat('dunkel',DUNKEL,.15); sb = mat('sonnenbrille',(.01,.01,.012),.06); kugel((0,0,.62),(.56,.46,.66),b,g); kugel((0,-.16,.58),(.40,.36,.48),h,g); K = gelenk('BK',g,(0,-.06,1.48)); kugel((0,0,0),(.44,.40,.40),b,K); kugel((0,-.36,-.10),(.20,.20,.16),h,K); kugel((0,-.54,-.04),(.075,.05,.055),d,K)
    for x in (-1,1): kugel((x*.34,.02,.32),(.14,.08,.14),b,K); kugel((x*.34,-.04,.32),(.08,.05,.08),h,K); quader((x*.17,-.385,.10),(.27,.05,.18),sb,K,.03); schlauch([(x*.46,-.05,1.0),(x*.66,-.32,.74),(x*.34,-.52,.66)],[.16,.14,.13],b,g); schlauch([(x*.26,-.10,.22),(x*.34,-.60,.24),(x*.36,-.86,.26)],[.20,.17,.15],b,g); kugel((x*.36,-.98,.30),(.15,.09,.17),h,g)
    quader((0,-.40,.14),(.12,.03,.03),sb,K,.01); t = gelenk('Eis',g,(.36,-.62,.74)); zylinder((0,0,.0),.035,.22,mat('waffel',(.72,.42,.14),.7),t,(0,0,0),0); [kugel((0,0,.17+.12*q),.10,farbe(f),t) for q,f in ((0,'rot'),(1,'tuerkis'))]; return g
def russland():
    """Zeile 11: Sibirien liegt jetzt am Meer. Strandkörbe bei minus vierzig Grad."""
    stadt.licht(); rnd = random.Random(12); w = wasser('eismeer',(.012,.15,.20),.8,.35); ME = flaeche_(3.4,190,190,.10,w,.05); sn = mat('schneeboden',(.84,.89,.96),.55,sss=.05) if False else mat('schneeboden',(.84,.89,.96),.55); nt = sn.node_tree; t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 5; t.inputs['Detail'].default_value = 9; b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .35; b.inputs['Distance'].default_value = .05; co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'],t.inputs['Vector']); nt.links.new(t.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],principled(sn).inputs['Normal'])
    n = 120; v = [(-30+60*i/n,-10+14.6*j/n,.10*hoch((-30+60*i/n)*9,(-10+14.6*j/n)*9,1.7)*.5+.05-(.4*max(0,(j/n-.90)/.10))) for j in range(n+1) for i in range(n+1)]; o = netz(v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],sn); [setattr(q,'use_smooth',True) for q in o.data.polygons]
    n = 130; v = []   # verschneites Ufer gegenüber mit Hügeln bis zum Horizont
    for j in range(n+1):
        for i in range(n+1): x = -700+1400*i/n; y = 58+900*(j/n)**1.7; v.append((x,y+6*sin(x*.05)+3*sin(x*.13),-.6+min(1,max(0,(y-58)/14))*(1.2+max(0,hoch(x*.35,y*.35,2.4)+.6)*(3+34*min(1,(y-58)/420)))))
    o = netz(v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],sn); [setattr(q,'use_smooth',True) for q in o.data.polygons]; H = lambda x,y: -.6+min(1,max(0,(y-58)/14))*(1.2+max(0,hoch(x*.35,y*.35,2.4)+.6)*(3+34*min(1,(y-58)/420)))
    T = [tanne(3),tanne(4)]
    for k_,q in enumerate(T):   # Schnee auf den Ästen
        rr = random.Random(20+k_); vv, ff = [], []
        for i in range(620): u = rr.random()**.75; z = .62+4.6*u; R_ = 1.35*(1-u)**.85*(1-.28*((z*2.3)%1)); a = rr.uniform(0,6.3); q_ = R_*rr.uniform(.6,1.02); c,d = cos(a),sin(a); g = .24*(1-.5*u); m_ = len(vv); vv += [(q_*c-d*.09,q_*d+c*.09,z),(q_*c+d*.09,q_*d-c*.09,z),(q_*c+c*g,q_*d+d*g,z-.13)]; ff.append((m_,m_+1,m_+2))
        netz(vv,ff,mat('astschnee',(.88,.92,.98),.6),q)
    for i in range(420):
        x = rnd.uniform(-150,150); y = 72+230*rnd.random()**1.4; c,_ = kopie(T[i%2]); c.location = (x,y,H(x,y-6*sin(x*.05)-3*sin(x*.13))-.4); g = rnd.uniform(1.5,2.7); c.scale = (g,g,g*1.15); c.rotation_euler[2] = i
    for x,y,g in ((-4.6,3.2,1.0),(6.4,1.2,1.25),(-7.4,1.0,1.3),(5.4,3.6,.8)): c,_ = kopie(T[int(y)%2]); c.location = (x,y,0); c.scale = (g,)*3
    ei = mat('eis',(.72,.86,.94),.22); 
    for i in range(46):   # Eisschollen
        x,y = rnd.uniform(-22,24),6+46*rnd.random()**1.4; r_ = rnd.uniform(.4,1.6)*(1+y*.012); m_ = rnd.randint(5,8); W_ = [2*pi*q/m_+rnd.uniform(-.25,.25) for q in range(m_)]; R_ = [r_*rnd.uniform(.75,1.1) for _ in W_]; vv = [(x+a*cos(q),y+a*sin(q),z) for z in (.02,.34) for q,a in zip(W_,R_)]; o = netz(vv,[tuple(range(m_,2*m_))]+[(q,(q+1)%m_,m_+(q+1)%m_,m_+q) for q in range(m_)],ei)
    g = gelenk('Hütte',None,(4.9,8.2,.0)); g.rotation_euler[2] = -.45; h = farbe('holz'); [quader((0,0,.15+.25*i),(4.3,3.6,.23),h,g,.06) for i in range(11)]; [quader((0,s_*1.32,3.72),(5.2,3.2,.14),h,g,.02,(-s_*.62,0,0)) for s_ in (-1,1)]; [quader((0,s_*1.34,3.92),(5.35,3.3,.34),sn,g,.15,(-s_*.62,0,0)) for s_ in (-1,1)]; netz([(s_*2.05,q,z) for s_ in (-1,1) for q,z in ((-1.75,2.8),(1.75,2.8),(0,4.1))],[(0,1,2),(3,5,4)],h,g); quader((1.1,.4,4.7),(.55,.55,1.5),farbe('putz1'),g,.03); quader((1.1,.4,5.5),(.65,.65,.16),sn,g,.07)
    ra = dunst('kaminrauch',(.90,.90,.92),.5); [kugel((4.9+1.0+.2*q+rnd.uniform(-.1,.1),8.2+.2*q,5.9+.42*q),.22+.10*q,ra) for q in range(9)]
    for x in (-1.25,1.25): quader((x,-1.86,1.55),(1.15,.08,1.15),farbe('blau'),g,.03); quader((x,-1.91,1.55),(.78,.05,.85),leucht('warmfenster',(1,.58,.20),2.2),g,0); [quader((x+o_*.70,-1.90,1.55),(.34,.06,1.15),farbe('blau'),g,.02) for o_ in (-1,1)]; quader((x,-1.95,1.55),(.05,.04,.85),farbe('weiss'),g,0); quader((x,-2.0,.95),(1.3,.26,.12),sn,g,.05)
    quader((0,-1.86,1.05),(.85,.08,2.0),farbe('tuerkis'),g,.02)
    F = statist((.30,.16,.08),(.30,.17,.09),hose=(.10,.10,.14),dick=1.28); F.ort(-1.0,1.7,.03,.12); pz = mat('pelz',(.38,.26,.16),1); bu = random.Random(3)   # Mantel mit Pelzkragen und Fellmütze
    netzkopien([(0,0,0,.001,.001,.001)],pz); kr = [(.46*cos(a)*1.0,.40*sin(a)-.02,1.30+.05*sin(a*5),.15,.15,.13) for a in [q*pi/9 for q in range(18)]]; o = netzkopien(kr,pz); o.parent = F.w; mu = netzkopien([(.40*cos(a),.38*sin(a),.26+.04*sin(a*7),.13,.13,.15) for a in [q*pi/9 for q in range(18)]]+[(0,.0,.40,.42,.40,.24)]+[(x*.43,.02,-.02-.10*q,.10,.15,.15) for x in (-1,1) for q in range(4)],mat('fellmuetze',(.10,.055,.03),1)); mu.parent = F.K; [kugel((x*.23,-.36,-.10),(.085,.05,.065),mat('rotbacke',(.85,.24,.20),.6),F.K) for x in (-1,1)]
    schnurr = mat('schnurrbart',(.55,.50,.46),.8); schlauch([(-.24,-.36,-.20),(-.10,-.44,-.13),(0,-.455,-.15),(.10,-.44,-.13),(.24,-.36,-.20)],.055,schnurr,F.K); [zylinder((0,-.47-.03*(q == 0),.62+.22*q),.045,.03,farbe('gelb'),F.w,(pi/2,0,0)) for q in range(3)]
    F.arme[1].setze(((.42,0,1.16),(.70,-.18,1.02),(.66,-.42,1.12))); F.arme[0].setze(((-.42,0,1.16),(-.74,-.05,.98),(-.48,-.40,.82))); SC = q = gelenk('Schild',None,(.22,1.30,0)); q.scale = (1.12,)*3; quader((0,0,.65),(.09,.07,1.3),h,q,.01); quader((0,-.05,1.42),(1.42,.08,.86),farbe('creme'),q,.03); quader((0,-.05,1.89),(1.50,.20,.13),sn,q,.05); schrift('STRANDKORB',(0,-.10,1.53),.225,mat('dunkel',DUNKEL,.15),q); schrift('20 RUBEL',(0,-.10,1.14),.33,farbe('rot'),q)
    strandkorb((-3.0,3.7,.02),.45,'rot',.95); K_ = strandkorb((2.15,3.1,.02),-.30,'blau',1.12); BA_ = baer((2.12,2.92,.72),-.30,.86); [quader((x,y,z),(1.62*g,.95*g,.16),sn,None,.07,(0,0,a)) for x,y,z,g,a in ((-3.0,3.62,1.86,.92,.45),(2.15,3.02,2.17,1.08,-.30))]; KU = boot((-3.6,17,.45),(0,0,.9),1.3); MO = moewe((-.6,6,4.6),.6,.8); SF = netzkopien([(rnd.uniform(-7,7),rnd.uniform(-2.5,14),rnd.uniform(.2,9),*(rnd.uniform(.012,.03),)*3) for _ in range(900)],mat('flocke',(.95,.97,1),.8),(6,4))
    [setattr(q,'location',(0,300,-50)) for q in T]; luftdunst(420,(.66,.78,.94),1.0,40); k = Kam(28); k((-.05,-4.6,2.45),(.22,5,1.95),26,-.02)
    return dict(locals())
def gegenueber(seed=3, luecke=None):
    """Die andere Straßenseite der Vorstadt, damit die Straße nirgends im Leeren endet."""
    rnd = random.Random(seed); N = Netze(); N.q((0,-12.1,.0),(240,2.3,.10),'gehweg'); N.q((0,-10.9,.0),(240,.18,.12),'bord'); N.q((90,-2.35,.0),(60,2.3,.10),'gehweg'); N.q((90,-3.55,.0),(60,.18,.12),'bord'); quader((90,-7.2,-.07),(60,7.2,.1),bpy.data.materials['m_asphalt'],None,0); quader((0,-60,-.06),(260,94,.1),bpy.data.materials['m_wiese'],None,0); quader((130,40,-.07),(100,82,.1),bpy.data.materials['m_wiese'],None,0); N.fertig(); B = [baum(21),baum(22)]
    for i in [q for q in range(-2,9) if q != luecke]: landhaus(i*11,-21+(i%2)*1.1,'putz%d'%((i*3)%7),pi); [(setattr(c,'location',(i*11+o,-15.2-rnd.random()*2,0)),setattr(c,'scale',(q,)*3)) for o,q in ((4.6,rnd.uniform(.8,1.1)),) for c,_ in (kopie(B[i%2]),)]
    for i in range(4): landhaus(35+i*11,10.6+(i%2)*1.2,'putz%d'%((i*2+1)%7),0); c,_ = kopie(B[i%2]); c.location = (40+i*11,6,0); c.scale = (1.2,)*3
    latten(6.6,60,-1.1); latten(-20,70,-13.4,None if luecke is None else (luecke*11-4,luecke*11+4))
    for i in range(7): c,_ = kopie(B[i%2]); c.location = (60+i*4,17+rnd.random()*3,0); c.scale = (1.8,)*3
    for q in B: q.location = (0,300,-50)
def welle_():
    """Zeile 12: Rüdiger surft auf der Tonne nach Hause."""
    strasse(); PA = passanten(leute(),GEHER); PA(.2,9); A = autos(); parker(A,[(j,3.35,14-j*7.0,0) for j in range(3)]+[(j,-3.35,17-j*6.4,pi) for j in range(3)]); c,_ = kopie(A[4]); c.location = (1.75,9.4,0); weg(A); random.seed(2); W = gelenk('Welle'); rnd = random.Random(4); w = wasser('wellenwand',(.015,.24,.29),.8,.55); gi = mat('gischt',(.86,.93,.97),.55)
    prof = [(-9,.02),(-7,.10),(-4.6,.5),(-2.9,1.6),(-1.6,3.4),(-.7,5.8),(-.3,8.2),(-.5,10.4),(-1.5,12.0),(-2.9,12.7),(-4.1,12.3),(-4.5,11.6),(-3.9,12.7),(-2.2,13.7),(.5,14.0),(5,13.0),(14,11),(40,9)]; pf = [mix(prof[i],prof[i+1],j/5) for i in range(len(prof)-1) for j in range(5)]
    xs = [-32+.45*i for i in range(143)]; v = [(x,y+1.0*sin(x*.23)*(z>.1)+.30*sin(x*.9+z),z*(1+.06*sin(x*.33+1))+.10*sin(x*1.7+y*2.1)*(z>.2)) for y,z in pf for x in xs]; m = len(xs); o = netz(v,[(j*m+i,j*m+i+1,(j+1)*m+i+1,(j+1)*m+i) for j in range(len(pf)-1) for i in range(m-1)],w,W); [setattr(q,'use_smooth',True) for q in o.data.polygons]
    P = []
    for _ in range(9000):   # Schaum am Kamm
        x = rnd.uniform(-15,15); q = rnd.random(); y,z = mix((-4.5,11.9),(-.5,13.9),q); g = rnd.uniform(.06,.30); P.append((x,y+1.0*sin(x*.23)+rnd.gauss(0,.35),(z+rnd.gauss(0,.35))*(1+.06*sin(x*.33+1)),g,g,g*.9))
    for _ in range(1100): x = rnd.uniform(-13,13); g = rnd.uniform(.02,.085); P.append((x,-4.8+1.0*sin(x*.23)-rnd.random()*2.5,11.8-9*rnd.random()**1.6,g,g,g*1.5))
    for _ in range(3500): x = rnd.uniform(-9,9); g = rnd.uniform(.08,.36); P.append((x,-7.0+1.0*sin(x*.23)+rnd.gauss(0,.7),.1+abs(rnd.gauss(0,.45)),g,g,g*.8))
    for k_ in range(26):   # Schaumlinien laufen die Wand hinauf
        x0 = rnd.uniform(-9,9); 
        for q in range(34): j = 14+q; y,z = pf[min(j,len(pf)-1)]; x = x0+.5*sin(q*.35+k_); P.append((x,y+1.0*sin(x*.23)+.30*sin(x*.9+z)-.03,z*(1+.06*sin(x*.33+1)),.05,.03,.17))
    o = netzkopien(P,gi,(12,7)); o.parent = W; W.location = (0,20.5,0)
    S = gelenk('Surfer',None,(.05,12.6,3.75)); S.rotation_euler = (-.12,-.16,.20); T = tonne(); T.parent = S; T.scale = (1.35,)*3; T.rotation_euler = (pi/2,0,0); T.location = (0,.95,-.50); R = ruediger(5,.8); R.w.parent = S; R.ort(0,.05,.10,0); R.steh(); R.w.rotation_euler[2] = .30; R.K.rotation_euler = (.12,0,-.28); [q.setze(((q.s*.40,0,1.24),(q.s*.64,-.02,1.02),(q.s*.46,-.24,.82))) for q in R.arme]
    SG = netzkopien([(.05+x,12.3+rnd.gauss(0,.45),2.85+.2*abs(x)+rnd.gauss(0,.16),g,g,g) for x,g in [(rnd.gauss(0,1.0),rnd.uniform(.03,.17)) for _ in range(520)]],gi,(12,7)); FI = [fisch(None,(x,y,z),q) for x,y,z,q,r_,a in ((-2.6,12.6,6.4,1.6,.7,.2),(2.3,12.2,4.4,1.5,-.7,.4),(2.9,13.5,8.0,1.7,.5,2.8))]
    KU = boot((-2.9,17.4,13.3),(.12,-.22,1.15),1.15); V_ = taube((-.9,6.0,0),.4)
    zylinder((2.62,7.2,1.35),.035,2.7,farbe('metall')); q = quader((2.62,7.14,2.55),(.50,.04,.50),farbe('weiss'),None,.02); q.rotation_euler = (0,pi/4,0); q = quader((2.62,7.11,2.55),(.36,.04,.36),farbe('gelb'),None,.01); q.rotation_euler = (0,pi/4,0)
    k = Kam(26); k((-.45,2.0,1.20),(.05,14,5.5),25,.03)
    return dict(locals())
def garten_ende(): siedlung(); gegenueber(); tonne((.45,-2.25,.05))
def wal():
    """Zeile 13: Das war der Wal."""
    siedlung(); rnd = random.Random(13); wl = gelenk('Wal',None,(.35,3.7,.35)); wl.scale = (1.30,)*3; wl.rotation_euler = (-.05,0,.16); b = mat('walhaut',(.035,.095,.17),.22); h = mat('walbauch',(.62,.68,.72),.45); n, m = 60, 40; v = []
    L_ = [(-2.3,.02,1.05),(-2.2,.75,1.05),(-1.8,1.25,1.12),(-1.0,1.55,1.20),(0,1.62,1.25),(1.2,1.5,1.2),(2.4,1.15,1.05),(3.5,.72,1.0),(4.5,.38,1.25),(5.2,.20,1.7)]
    pf = [mix(L_[i],L_[i+1],e_) for i in range(len(L_)-1) for e_ in (0,.25,.5,.75)]+[L_[-1]]
    v = [(r_*1.18*cos(2*pi*i/n),y,z+r_*.88*sin(2*pi*i/n)) for y,r_,z in pf for i in range(n)]; F = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pf)-1) for i in range(n)]
    for f,m_ in (([q for q in F if (q[0]%n)/n < .54 or (q[0]%n)/n > .96],b),([q for q in F if .54 <= (q[0]%n)/n <= .96],h)): o = netz(v,f,m_,wl); [setattr(q,'use_smooth',True) for q in o.data.polygons]
    for x in (-1,1): kugel((x*1.18,-1.72,1.50),(.20,.17,.20),farbe('weiss'),wl); kugel((x*1.26,-1.86,1.47),(.10,.08,.115),mat('dunkel',DUNKEL,.15),wl); kugel((x*1.17,-1.70,1.62),(.23,.19,.13),b,wl); o = kugel((x*2.1,-.4,.45),(.85,.42,.10),b,wl); o.rotation_euler = (0,x*.35,x*.5); o = kugel((x*.75,5.6,1.95),(.95,.42,.10),b,wl); o.rotation_euler = (.3,-x*.25,x*.55)
    schlauch([(1.15*cos(a),-1.90-.36*sin(a)**.8 if sin(a) > 0 else -1.90,.98-.10*sin(a)) for a in [pi*i/16 for i in range(17)]],.022,mat('dunkel',DUNKEL,.15),wl); [schlauch([(x_*(1+.02*q),-2.10+.07*abs(x_)**2+.32*q,.62-.10*q-.05*(q > 1)) for q in range(4)],.016,mat('furche',(.36,.42,.47),.7),wl) for x_ in [-.9+.2*i for i in range(10)]]
    gi = mat('gischt',(.86,.93,.97),.55); P = []
    for _ in range(420): q = rnd.random(); a = rnd.uniform(0,6.3); g = rnd.uniform(.03,.11)*(1+q); P.append((.35+1.1*q**1.5*cos(a),3.6+.6*q*sin(a),3.30+2.2*q-.6*q*q*abs(cos(a)),g,g,g))
    SP = netzkopien(P,gi,(12,7)); stink = dunst('mief',(.42,.52,.14),.13); MI = [kugel((.3+rnd.uniform(-3,3),1.0-rnd.random()*1.8,.5+rnd.random()*1.4),rnd.uniform(.35,.75),stink) for _ in range(20)]
    FI = [(fisch(None,(x,y,z),1.1),a) for x,y,z,a in ((-.9,-1.9,.12,.4),(.6,-2.6,.12,2.1),(-3.0,-1.7,.12,-.5))]; pf_ = wasser('pfuetze',(.05,.10,.12),2,.15); [zylinder((x,y,.052),r_,.006,pf_,None,(0,0,0),0) for x,y,r_ in ((-1.6,-2.7,.7),(.4,-2.2,.9),(1.7,-2.8,.5),(-2.6,-2.1,.4))]
    tonne((-.62,-2.9,.05)); R = ruediger(5,.3); R.ort(-1.75,-2.7,.05,.25); R.steh(); R.K.rotation_euler = (.02,0,.10); R.arme[0].setze(STEH_L); R.arme[1].setze(((.40,0,1.24),(.72,.18,1.20),(.98,.42,1.38)))
    from szenen import gisela; G_ = gisela(); G_.w.scale = (.9,)*3; G_.ort(1.22,-2.7,.05,-.60); G_.K.rotation_euler = (.05,0,-.55); [q.setze(((q.s*.44,0,1.10),(q.s*.74,-.05,.92),(q.s*.56,-.20,.70))) for q in G_.arme]; umland(48,True,7,30); luftdunst(); k = Kam(28); k((-.45,-9.6,2.35),(-.15,1,2.12),28,.02)
    return dict(locals())
def altpapier():
    """Zeile 14: Heute ist leider Altpapier."""
    garten_ende(); R = ruediger(5,.2); R.ort(-.55,-2.95,.05,-.75); R.steh(); R.K.rotation_euler = (.03,0,-.45); [q.setze(((q.s*.40,0,1.24),(q.s*.62,-.06,.98),(q.s*.50,-.20,.74))) for q in R.arme]; W = muellwagen(' '); W.rotation_euler[2] = -pi/2; W.location = (2.2,-5.4,0)
    quader((0,-.05,2.86),(1.95,.10,.56),farbe('creme'),W,.03); schrift('ALTPAPIER',(0,-.115,2.70),.44,mat('blau_schrift',(.02,.14,.40),.5),W)
    for x,y,a in ((1.6,-4.0,.4),(1.2,-4.3,-.6)): quader((x,y,.12),(.5,.4,.22),mat('pappe_',(.50,.31,.15),.85),None,.01,(0,0,a))
    A_ = statist((1,.25,.02),(.42,.38,.34),dick=1.18,hose=(.80,.20,.02)); weste(A_.w,1.18); helm(A_.K); A_.ort(.9,-6.35,.0,-1.45); A_.K.rotation_euler = (0,0,.35); A_.arme[0].setze(((-.42,0,1.16),(-.72,-.14,1.02),(-.80,-.42,1.20))); A_.arme[1].setze(((.42,0,1.16),(.72,-.14,1.02),(.80,-.42,1.20))); umland(48,True,7,30); luftdunst(); k = Kam(28); k((-6.2,-4.7,1.75),(1.5,-4.35,1.72),25,.02)
    return dict(locals())
def ende():
    """Zeile 15: Die Würstchen sind durch, es fehlen Brötchen."""
    siedlung(); tonne((.98,-1.9,.05)); R = ruediger(5,.3); R.ort(-1.95,-2.2,.05,.45); R.steh(); R.K.rotation_euler = (.10,0,.25); R.arme[0].setze(STEH_L); R.arme[1].setze(((.40,0,1.24),(.66,-.22,1.04),(.40,-.62,1.22))); q = zettel('BRÖTCHEN\n3 MIN') if False else gelenk('Zettel',R.w,(.30,-.80,1.22)); quader((0,0,0),(.62,.012,.46),farbe('weiss'),q,0); schrift('BRÖTCHEN',(0,-.012,.05),.125,mat('dunkel',DUNKEL,.15),q); schrift('3 MINUTEN',(0,-.012,-.12),.095,farbe('rot'),q); q.rotation_euler = (-.15,0,-.35)
    F = griller(); F.w.scale = (.98,)*3; F.ort(-.25,-1.9,.05,-.25); F.K.rotation_euler = (.05,0,-.45); F.arme[0].setze(((-.40,0,1.16),(-.60,-.28,1.02),(-.18,-.66,1.06))); F.arme[1].setze(((.40,0,1.16),(.70,-.10,1.20),(.86,-.25,1.52))); t = gelenk('Teller',F.w,(-.12,-.86,1.12)); zylinder((0,0,0),.30,.035,farbe('weiss'),t,(0,0,0),.015); wu = mat('wurst',(.42,.13,.045),.28); [schlauch([(-.17,.02+y,.055),(0,y-.02,.05),(.17,.02+y,.055)],.042,wu,t) for y in (-.13,-.02,.09)]; t.rotation_euler = (.28,0,0)
    G = grill(None,(1.0,-3.0,.62)); [schlauch([(1.0+.24*cos(a),-3.0+.24*sin(a),.72),(1.0+.36*cos(a),-3.0+.36*sin(a),.06)],.016,farbe('metall')) for a in (.5,2.6,4.7)]; umland(48,True,7,30); luftdunst(); k = Kam(28); k((-1.0,-7.2,1.55),(-.85,1,1.62),28,.02)
    return dict(locals())
umgebung.M = {f.__name__: f for f in (start,rad,gaerten,blitz,pause,schanze,wolke,leiterbild,flugzeug,nordsee,russland,welle_,wal,altpapier,ende)}
if __name__ == '__main__': umgebung.los()
