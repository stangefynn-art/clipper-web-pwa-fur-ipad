"""Volle Einkaufsstraße: Häuser mit Läden, Autos, Bäume, Laternen, Passanten. Die Straße läuft entlang y, gefahren wird nach -y.
Alles Unbewegte steckt in einem Netz je Material, Autos, Bäume und Passanten sind verknüpfte Kopien. Das hält Aufbau und Rendern schnell."""
from werkzeug import *
from szenen import boden, staub, sitzen
from material import *
HIMMEL = 2.2; NACHT = False
RAND, HAUS = 4.3, 7.6   # Bordstein und Hausflucht, Abstand von der Straßenmitte
FARBEN = {'putz0':(.80,.42,.24),'putz1':(.86,.68,.40),'putz2':(.12,.36,.40),'putz3':(.62,.24,.22),'putz4':(.52,.58,.42),'putz5':(.84,.74,.62),'putz6':(.36,.42,.58),'creme':(.86,.80,.68),'ziegel':(.34,.07,.045),'schiefer':(.10,.11,.15),
 'holz':(.26,.11,.05),'dunkelgruen':(.03,.16,.10),'lila':(.17,.04,.16),'orange':(.95,.24,.03),'blau':(.05,.22,.42),'rot':(.62,.05,.04),'gelb':(.92,.58,.08),'tuerkis':(.04,.36,.36),'weiss':(.86,.84,.80),'grau':(.34,.33,.32),'metall':(.05,.055,.07),
 'gehweg':(.46,.41,.36),'fuge':(.30,.26,.23),'bord':(.58,.54,.48),'strich':(.88,.85,.76),'radweg':(.46,.13,.08),'gulli':(.045,.045,.055),'laub0':(.10,.27,.05),'laub1':(.18,.36,.05),'laub2':(.06,.19,.05),'erde':(.10,.055,.03),'innen':(.20,.10,.05)}
def farbe(n):
    F = FARBEN.get(n)
    if n == 'glas': return fensterglas()
    if n == 'zimmer': return mat('zimmer', (.030,.028,.032), .9)
    if n == 'warm': return leucht('warm', (1,.60,.26), 5 if NACHT else 2.2)
    if n == 'lampe': return leucht('lampenglas', (1,.76,.42), 22 if NACHT else 2.2)
    if n in ('putz1','putz4'): return foto('m_'+n, 'red_brick_03' if n == 'putz1' else 'brown_brick_02', 2.2, None, .7, 1.25, .3, 0, True)
    if n.startswith('putz'): return foto('m_'+n, 'plastered_wall_04', 3.0, F, .5, 1.9, .30, 0, True)
    if n == 'creme': return foto('m_creme', 'white_stucco', 2.0, (1,.95,.86), .3, 1.0, .25)
    if n == 'ziegel': return foto('m_ziegel', 'clay_roof_tiles_02', 2.4, None, 1, 1.0, .35)
    if n == 'schiefer': return foto('m_schiefer', 'grey_roof_tiles', 2.4, None, 1, .8, .35)
    if n == 'gehweg': return foto('m_gehweg', 'rectangular_paving', 3.2, (1,.93,.86), .8, 1.55, .35)
    if n in ('bord','grau'): return foto('m_'+n, 'granite_tile', 1.6, (1,.96,.90), .3, 3.2 if n == 'bord' else 1.9, .3)
    if n == 'radweg': return foto('m_radweg', 'red_brick_pavers', 1.6, None, .8, 1.3, .3)
    if n == 'holz': return foto('m_holz', 'oak_wood_planks', 1.6, None, .4, .75, .25)
    if n == 'strich': return foto('m_strich', 'asphalt_02', 3.0, (1,.98,.92), .8, 6.0, .45)
    return mat('s_'+n, F, .30 if n in ('metall','rot','gelb') else .5)
class Netze:
    """Sammelt Quader und Rundes und baut daraus je Material ein Netz."""
    def __init__(s): s.d = {}
    def _l(s, m, rund): return s.d.setdefault((m, rund), ([], []))
    def q(s, c, g, m, rz=0, kipp=0):
        v, f = s._l(m, False); n = len(v); a, b = cos(rz), sin(rz); ck, sk = cos(kipp), sin(kipp)
        for x in (-.5,.5):
            for y in (-.5,.5):
                for z in (-.5,.5): X, Y, Z = x*g[0], y*g[1], z*g[2]; X, Z = X*ck+Z*sk, -X*sk+Z*ck; v.append((c[0]+X*a-Y*b, c[1]+X*b+Y*a, c[2]+Z))
        f += [tuple(n+i for i in t) for t in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
    def z(s, c, r, h, m, n=18, r2=None):   # stehender Zylinder oder Kegel
        v, f = s._l(m, True); k = len(v); r2 = r if r2 is None else r2
        for zz, rr in ((-h/2,r),(h/2,r2)): v += [(c[0]+rr*cos(i*2*pi/n), c[1]+rr*sin(i*2*pi/n), c[2]+zz) for i in range(n)]
        f += [(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for i in range(n)]+[tuple(k+n-1-i for i in range(n)), tuple(k+n+i for i in range(n))]
    def k(s, c, r, m, n=12):   # Kugel, r = Zahl oder drei Radien
        r = r if hasattr(r,'__len__') else (r,)*3; v, f = s._l(m, True); k = len(v); h = n//2
        for j in range(h+1):
            for i in range(n): a, b = pi*j/h, 2*pi*i/n; v.append((c[0]+r[0]*sin(a)*cos(b), c[1]+r[1]*sin(a)*sin(b), c[2]+r[2]*cos(a)))
        f += [(k+j*n+i, k+(j+1)*n+i, k+(j+1)*n+(i+1)%n, k+j*n+(i+1)%n) for j in range(h) for i in range(n)]
    def fertig(s, eltern=None, bevel=.025):
        L = []
        for (m, rund), (v, f) in s.d.items():
            o = netz(v, f, farbe(m), eltern); L.append(o)
            for p in o.data.polygons: p.use_smooth = rund and len(p.vertices) < 5
            if not rund and bevel: b = o.modifiers.new('b','BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
        return L
def kopie(o, e=None):
    """Verknüpfte Kopie samt Kindern. Rückgabe: (Kopie, Zuordnung alt -> neu)."""
    z = {}
    def r(a, p):
        b = a.copy(); bpy.context.scene.collection.objects.link(b); b.parent = p; z[a] = b
        for c in a.children: r(c, b)
    r(o, e); return z[o], z
def klon(F): w, z = kopie(F.w); return Figur(w, z[F.K], [z[b] for b in F.beine], [])
def auto(lack, dach=None):
    """Kleinwagen ohne Vorbild, 3,6 m lang, Schnauze nach -y."""
    A = gelenk('Auto'); N = Netze(); l = mat('lack'+str(lack), lack, .22); quader((0,0,.62),(1.70,3.60,.56),l,A,.22); quader((0,-1.28,.73),(1.50,.9,.40),l,A,.16)
    v = [(s*x,y,z) for s,(x,y,z) in [(s,p) for p in ((.76,-.92,.86),(.76,1.42,.86),(.62,1.10,1.46),(.62,-.38,1.46)) for s in (-1,1)]]
    k = netz(v,[(0,1,3,2),(6,7,5,4)][::1]+[(0,6,4,2),(1,3,5,7),(0,1,7,6),(2,4,5,3)],mat('dach'+str(dach or lack),dach or lack,.22),A); b = k.modifiers.new('b','BEVEL'); b.width = .10; b.segments = 4
    g = farbe('glas'); netz([(-.62,-.90,.93),(.62,-.90,.93),(.50,-.42,1.40),(-.50,-.42,1.40)],[(0,1,2,3)],g,A).location = (0,-.03,0); netz([(-.62,1.42,.93),(.62,1.42,.93),(.50,1.13,1.40),(-.50,1.13,1.40)],[(3,2,1,0)],g,A).location = (0,.03,0)
    for s in (-1,1):
        netz([(s*.79,-.70,.93),(s*.79,.28,.93),(s*.665,.28,1.38),(s*.665,-.34,1.38)],[(0,1,2,3)],g,A); netz([(s*.79,.38,.93),(s*.79,1.22,.93),(s*.665,1.00,1.38),(s*.665,.38,1.38)],[(0,1,2,3)],g,A)
        kugel((s*.56,-1.72,.70),(.15,.07,.12),leucht('scheinw',(1,.93,.75),2.5),A); quader((s*.60,1.79,.72),(.26,.05,.13),leucht('rueckl',(1,.05,.02),1.6),A,.02); kugel((s*.93,-.62,.98),(.10,.07,.08),l,A); quader((s*.86,.36,.76),(.02,.16,.03),mat('chrom',(.5,.5,.52),.2),A,.008)
        for y in (-1.08,1.10): zylinder((s*.76,y,.33),.33,.22,mat('reifen',(.02,.02,.024),.8),A,(0,pi/2,0),.05); zylinder((s*.87,y,.33),.19,.03,mat('chrom',(.5,.5,.52),.2),A,(0,pi/2,0),.01)
    for y in (-1.83,1.83): quader((0,y,.44),(1.62,.10,.16),mat('stoss',(.06,.06,.07),.5),A,.05); quader((0,y*1.028,.50),(.46,.02,.11),mat('schildw',(.85,.83,.78),.5),A,.004)
    quader((0,-1.80,.70),(.70,.05,.10),mat('stoss',(.06,.06,.07),.5),A,.02); return A
def baum(seed=11):
    A = gelenk('Baum'); rnd = random.Random(seed); r_ = foto('rinde','bark_brown_02',.9,None,1,.9,.2); schlauch([(0,0,0),(.03,.02,1.2),(-.02,.0,2.3),(.04,0,3.4)],[.13,.10,.085,.03],r_,A); K = [(0,0,3.35,.75)]
    for i in range(9): a = i*2.4+rnd.random()*.4; l = rnd.uniform(.65,1.0); z = 2.25+.17*i; q = (l*cos(a),l*sin(a),z+.45); schlauch([(0,0,z-.35),(q[0]*.5,q[1]*.5,z+.05),q],[.05,.035,.012],r_,A); K.append((*q,rnd.uniform(.50,.70)))
    laub(K,5200,.085,GRUENE(),A,seed,.35); return A
def busch(blueten, seed=3, n=420, gr=.050):
    """Kleiner Pflanzenballen mit Radius 0,3. blueten: Farbe oder None."""
    A = gelenk('Busch'); laub([(0,0,0,.24),(.12,.05,.05,.17),(-.12,-.03,.03,.18)],n,gr,GRUENE(),A,seed,.3)
    if blueten: laub([(0,0,.05,.27),(.12,.05,.08,.19),(-.12,-.03,.07,.20)],int(n*.38),gr*.95,[blattmat('bl'+str(blueten),blueten)],A,seed+5,.92)
    return A
LAEDEN = ['BÄCKEREI KRUME','BLUMEN BLASS','FRISÖR KAHL','OPTIK UNSCHARF','CAFÉ PAUSE','SCHLÜSSELDIENST','KIOSK 24','REISEBÜRO DAHEIM','METZGER VEGAN','UHREN SPÄT','BUCHLADEN','ELEKTRO FUNKE','APOTHEKE','SCHUHE LINKS','PFANDHAUS','FAHRSCHULE BREMS','TEEHAUS','HÜTE']
def hausreihe(N, T, s, y0, y1, seed, G):
    """Eine Straßenseite. s = -1 links, 1 rechts. T sammelt Schriften."""
    random.seed(seed); y = y0; i = seed; pf = ('putz0','putz5','putz2','putz1','putz3','putz6','putz4')
    def b(yy, d, z, sy, sd, sz, m): N.q((s*(HAUS-d),yy,z),(sd,sy,sz),m)
    while y > y1:
        w = random.choice((5.6,6.6,7.4)); c = y-w/2; et = random.choice((2,2,3,3,4)); h = 3.5+et*2.7; p = pf[i%7]; ak = ('orange','dunkelgruen','lila','blau','rot','tuerkis')[(i*5)%6]
        N.q((s*(HAUS+4),c,h/2),(8,w-.04,h),p); b(c,.05,.25,w-.1,.12,.5,'grau'); b(c,.10,3.50,w,.30,.20,'creme'); b(c,.12,h-.05,w,.42,.24,'creme')
        # Laden: Rahmen, beleuchtetes Fenster, Auslage, Tür, Schild, Markise
        tv = 1 if i%2 else -1; ty = c+tv*(w/2-1.0); sw = w-2.3; sy = c-tv*.85
        b(sy,.04,1.72,sw+.24,.12,2.22,ak); b(sy,.09,1.72,sw,.06,1.98,'innen'); b(sy,.13,2.55,sw-.2,.03,.16,'warm'); b(sy,.13,1.75,sw-.2,.10,.05,'holz'); [b(sy-sw/2+.3+q*.34,.16,1.92,.20,.10,random.uniform(.14,.34),('orange','weiss','gelb','tuerkis','rot')[(q*3+i)%5]) for q in range(int((sw-.3)/.34))]; b(sy,.355,1.72,sw,.004,1.98,'glas'); b(sy,.18,.72,sw,.22,.10,'holz')
        for q in range(int(sw/.42)):
            yy = sy-sw/2+.3+q*.42; fz = ('orange','gelb','rot','tuerkis','weiss','laub1')[(q*7+i)%6]; hh = random.uniform(.16,.55); (N.k((s*(HAUS-.24),yy,.77+hh*.5),(.13,.15,hh*.5),fz,10) if (q+i)%2 else b(yy,.24,.77+hh/2,.26,.2,hh,fz))
        for q in range(1, int(sw/1.6)+1): b(sy-sw/2+q*sw/(int(sw/1.6)+1),.16,1.72,.07,.08,1.98,ak)
        b(ty,.05,1.35,1.16,.12,2.7,ak); b(ty,.11,1.62,.84,.04,1.75,'glas'); b(ty-.40,.17,1.25,.05,.08,.35,'gelb'); b(ty,.30,.07,1.3,.6,.14,'bord')
        b(c,.14,3.05,w-.5,.12,.62,ak); T.append((LAEDEN[i%len(LAEDEN)],(s*(HAUS-.215),c,3.05),min(.46,(w-1.0)/(.55*len(LAEDEN[i%len(LAEDEN)]))),s))
        if i%3 != 1:
            n = int(sw/.36)
            for q in range(n): N.q((s*(HAUS-.62),sy-sw/2+(q+.5)*sw/n,2.56),(1.05,sw/n+.01,.05),('creme',ak)[q%2],0,-s*.42); N.q((s*(HAUS-1.09),sy-sw/2+(q+.5)*sw/n,2.24),(.04,sw/n+.01,.22),('creme',ak)[q%2])
        # Stockwerke: Rahmen, Scheibe, Sprossen, Vorhang, Blumenkasten, mal Fensterläden oder Balkon
        n = max(2,int(w/1.9))
        for g in range(et):
            z = 3.5+g*2.7+1.45
            for q in range(n):
                yy = c-w/2+(q+.5)*w/n; b(yy,.05,z,1.14,.12,1.66,'creme'); b(yy,.10,z,.94,.05,1.46,'zimmer'); b(yy,.150,z,.94,.004,1.46,'glas'); b(yy,.165,z,.055,.05,1.46,'creme'); b(yy,.165,z+.22,.94,.05,.055,'creme'); b(yy,.16,z-.86,1.28,.30,.09,'creme'); r = random.random()
                if r < .3: [b(yy+o*.05,.128+.012*(o%2),z,.045,.012,1.42,'weiss') for o in (-8,-7,-6,-5,-4,4,5,6,7,8)]
                elif r < (.80 if NACHT else .40): b(yy,.128,z,.92,.004,1.44,'warm')
                elif r < .55: b(yy,.130,z+.40,.92,.01,.62,'creme')
                if (g+i)%2 == 0:
                    b(yy,.28,z-.70,1.05,.22,.20,'holz'); [G.append((s*(HAUS-.32),yy+o,z-.56,.78,(i+q)%4)) for o in (-.27,.27)]
                if i%4 == 1: [b(yy+o*.78,.06,z,.36,.08,1.6,'dunkelgruen') for o in (-1,1)]
            if i%4 == 3 and g == et-2: b(c,.62,z-1.0,w*.5,1.2,.12,'creme'); [b(c-w*.25+a*w*.5/9,1.18,z-.55,.04,.04,.9,'metall') for a in range(10)]; b(c,1.18,z-.08,w*.5,.06,.06,'metall')
        N.q((s*(HAUS-.06),y-.10,h/2),(.10,.10,h),'metall')   # Regenrohr
        if i%3 == 0: b(c,-.6,h+.45,w-.3,1.0,.9,p); b(c,-1.6,h+.6,1.0,.5,1.7,'grau')
        else:   # Satteldach mit Gauben
            N.q((s*(HAUS+1.1),c,h+1.02),(3.4,w+.2,.16),'ziegel' if i%2 else 'schiefer',0,-s*.70); N.q((s*(HAUS+2.6),c-w*.28,h+2.6),(.5,.6,1.7),'putz3')
            for o in (-.22,.22): N.q((s*(HAUS+.75),c+o*w,h+.95),(1.3,1.05,1.05),'creme'); N.q((s*(HAUS+.08),c+o*w,h+.95),(.06,.72,.72),'glas'); N.q((s*(HAUS+.7),c+o*w,h+1.52),(1.6,1.25,.12),'schiefer')
        y -= w; i += 1
def licht(nacht=False):
    if nacht: welt((.10,.12,.24),.55,(.008,.014,.05)); sterne(1400,150,3,.45); LI = sonne((0,0,0),.55,(.45,.60,1),.03)
    else: himmel('himmel_tag.jpg',HIMMEL,1.9); LI = sonne((0,0,0),6.8,(1,.80,.56),.015)
    LI.rotation_euler = Vector((.27,.80,-.62)).to_track_quat('-Z','Y').to_euler()
def kirche(x, y):
    K = Netze(); K.q((x,y,11),(6,6,22),'creme'); [K.q((x+a*3,y+b*3,11),(.5,.5,22.2),'grau') for a in (-1,1) for b in (-1,1)]; [K.q((x,y,z),(6.6,6.6,.5),'grau') for z in (8,16,22)]
    for a in range(4):
        for o in (-1.2,1.2): c, s_ = cos(a*pi/2), sin(a*pi/2); [K.q((x+3.02*c-o*s_,y+3.02*s_+o*c,12.2+i*.38),(.10,1.2,.10),'schiefer',a*pi/2) for i in range(8)]; K.q((x+3.0*c-o*s_,y+3.0*s_+o*c,13.6),(.06,1.3,3.2),'zimmer',a*pi/2)
    K.z((x,y,27.5),4.3,10.5,'schiefer',8,.12); K.z((x,y,33.6),.06,2.0,'gelb',8); K.k((x,y,33.0),.32,'gelb'); K.q((x,y,34.3),(1.0,.09,.09),'gelb'); K.fertig(None,.04)
    for s in (-1,1):
        zylinder((x,y+s*3.06,19),1.7,.14,farbe('weiss'),None,(pi/2,0,0),.03); ring((x,y+s*3.14,19),1.7,.10,farbe('gelb'),None,(pi/2,0,0)); [quader((x+1.35*sin(i*pi/6),y+s*3.15,19+1.35*cos(i*pi/6)),(.09,.04,.28),farbe('metall'),None,0,(0,i*pi/6,0)) for i in range(12)]; quader((x+.05*s,y+s*3.18,19.55),(.10,.04,1.2),farbe('metall'),None,0,(0,-s*.06,0)); quader((x-s*.06,y+s*3.18,19.38),(.13,.04,.8),farbe('metall'),None,0,(0,s*.10,0))
def strasse(y0=46, y1=-108):
    """Fahrbahn, Gehwege, Häuser und Straßenmöbel."""
    licht(NACHT); N = Netze(); T = []; G = []; enden = []; m = (y0+y1)/2; l = y0-y1
    a = foto('m_asphalt','asphalt_02',4.0,(1,.98,.97),1.0,1.15,.45,0,False,.92); quader((0,m,-.05),(2*RAND,l+80,.1),a,None,0); boden((.12,.24,.07),'umland',500,-.12)
    for s in (-1,1):
        N.q((s*(RAND+HAUS)/2,m,.06),(HAUS-RAND,l,.12),'gehweg'); N.q((s*(RAND+.02),m,.075),(.18,l,.16),'bord'); N.q((s*(RAND+.62),m,.123),(.80,l,.008),'radweg')
        hausreihe(N,T,s,y0,y1,2 if s>0 else 9,G)
    [N.q((0,y0-j*4,.004),(.14,1.9,.012),'strich') for j in range(int(l/4))]
    for zy in (-14,-62): [N.q((-3.6+j*.9,zy,.005),(.50,2.6,.012),'strich') for j in range(9)]
    for j in range(int(l/13)): N.z((1.0 if j%2 else -2.2,y0-5-j*13,.006),.36,.014,'gulli',20)
    L = gelenk('Laterne'); K = Netze(); K.z((0,0,2.2),.055,4.4,'metall',10); K.z((0,0,.25),.13,.5,'metall',12,.09); K.q((-.45,0,4.35),(1.0,.05,.05),'metall'); K.z((-.85,0,4.16),.20,.30,'lampe',12,.13); K.z((-.85,0,4.36),.24,.10,'metall',12,.08); K.z((0,0,3.05),.02,.02,'metall'); K.q((.17,0,3.05),(.36,.03,.03),'metall'); K.fertig(L,.0); BL = [(.85,.07,.05),(.95,.42,.04),(.80,.12,.40),(.90,.86,.80)]; BU = [busch(q,3+i) for i,q in enumerate(BL)]+[busch(None,9)]; H_,_ = kopie(BU[0]); H_.parent = L; H_.location = (.34,0,2.80); H_.scale = (1.15,)*3
    BA = [baum(11),baum(12),baum(17)]
    for j in range(int(l/9)):
        for s in (-1,1):
            y = y0-2-j*9-(4.5 if s<0 else 0); c,_ = kopie(L); c.location = (s*(RAND+.28),y,.12); c.rotation_euler[2] = 0 if s>0 else pi
            d,_ = kopie(BA[j%3]); d.location = (s*(RAND+1.45),y-4.3,.12); q = .82+.12*((j*3)%4); d.scale = (q,q,q); d.rotation_euler[2] = j*1.3+s; N.q((s*(RAND+1.45),y-4.3,.14),(1.0,1.0,.10),'erde'); [N.q((s*(RAND+1.45)+a*.54,y-4.3+b*.54,.18),(.08 if a else 1.16,.08 if b else 1.16,.16),'bord') for a,b in ((1,0),(-1,0),(0,1),(0,-1))]
            if j%3 == 0: [N.q((s*(RAND+2.35),y-1.9,.52+.0*g),(.45,1.6,.07),'holz') for g in (0,)]; N.q((s*(RAND+2.56),y-1.9,.82),(.06,1.6,.34),'holz'); [N.q((s*(RAND+2.35),y-1.9+o,.32),(.42,.07,.40),'metall') for o in (-.62,.62)]
            if j%3 == 1: N.z((s*(RAND+.95),y-1.2,.55),.21,.80,'dunkelgruen',14,.24); N.z((s*(RAND+.95),y-1.2,.98),.26,.07,'metall',14)
            if j%3 == 2: N.q((s*(RAND+2.55),y-1.6,.52),(.10,.62,.9),'holz'); N.q((s*(RAND+2.49),y-1.6,.55),(.02,.52,.78),'schiefer'); T.append((('HEUTE:\nGESTERN','AB MORGEN\nHEUTE','ZWEI\nFÜR DREI','RUHETAG\nIMMER')[(j+(s>0))%4],(s*(RAND+2.47),y-1.6,.58),.135,s))
            [G.append((s*(HAUS-.45),y-3.0-o,.60,1.15,(j+int(o*2))%5)) or N.z((s*(HAUS-.45),y-3.0-o,.30),.17,.36,'putz0',16,.23) for o in (0,.7)]
    for y, f in ((-6,0),(-34,2),(-58,1),(20,1)):   # Wimpelketten über der Straße
        for j in range(34): u = j/33; x = -HAUS+2*HAUS*u; z = 6.4-1.1*sin(pi*u); N.q((x,y,z),(.47,.02,.02),'metall'); v, ff = N._l(('orange','tuerkis','gelb','rot','creme')[(j+f)%5],False); n = len(v); v += [(x-.17,y,z),(x+.17,y,z),(x,y+.05,z-.42),(x,y+.07,z)]; ff += [(n,n+1,n+2),(n+1,n+3,n+2),(n+3,n,n+2)]
    for y,s in ((-24,1),(8,-1)):   # Litfaßsäulen
        x = s*(RAND+2.0); N.z((x,y,1.45),.58,2.7,'creme',28); N.z((x,y,2.95),.68,.22,'dunkelgruen',28,.60); N.z((x,y,3.2),.5,.35,'dunkelgruen',28,.05); N.z((x,y,.25),.62,.3,'grau',28); [N.q((x+.585*cos(a),y+.585*sin(a),1.2+.75*(k%2)),(.03,.52,.62),('orange','tuerkis','gelb','lila','rot','blau')[k%6],a) for k,a in enumerate([q*pi/3 for q in range(6)])]
    for x, d in ((-RAND-.35,-12.2),(RAND+.35,-15.8)): N.z((x,d,1.6),.06,3.2,'metall',10); N.q((x,d,3.1),(.30,.26,.86),'metall'); [N.k((x,d-.13 if d<-14 else d+.13,3.1+o),.095,f,10) for o,f in ((.26,'rot'),(0,'gelb'),(-.26,'laub1'))]
    for Y, dr, sd in ((y0+3,pi/2,5),(y1-3,-pi/2,12)):   # Querstraße als Abschluss: echte Häuserzeile, dahinter die Kirche
        E_ = Netze(); TE, GE = [], []; hausreihe(E_,TE,1,24,-24,sd,GE); E_.q(((RAND+HAUS)/2+1.2,0,.06),(HAUS-RAND+2.4,52,.12),'gehweg'); q = gelenk('Ende',None,(0,Y,0)); q.rotation_euler[2] = dr; E_.fertig(q); enden.append((q,TE,GE))
        kirche(3.0,Y+(26 if dr > 0 else -26))
    for i,(x,y,z,g,k) in enumerate(G): c,_ = kopie(BU[k]); c.location = (x,y,z); c.scale = (g,g,g*.9); c.rotation_euler[2] = i*1.9
    for q,_,GE in enden:
        for i,(x,y,z,g,k) in enumerate(GE): c,_z = kopie(BU[k]); c.parent = q; c.location = (x,y,z); c.scale = (g,g,g*.9)
    for q in BU+BA+[L]: q.location = (0,200,-50)
    rnd = random.Random(8); bl = [blattmat('herbst%d'%i,c) for i,c in enumerate(((.55,.22,.03),(.42,.30,.04),(.20,.26,.04)))]; D = [([],[]) for _ in bl]
    for _ in range(2600):
        sg = rnd.choice((-1,1)); X = sg*(RAND-abs(rnd.gauss(0,.7)) if rnd.random() < .7 else RAND+rnd.uniform(0,2.9)); Y = rnd.uniform(y1,y0); a = rnd.uniform(0,6.3); g = rnd.uniform(.035,.07); z = .012 if abs(X) < RAND-.1 else .135 if abs(X) > RAND+.1 else .17; v, f = D[rnd.randrange(3)]; k = len(v); c, d = cos(a)*g, sin(a)*g; v += [(X-c,Y-d,z),(X+d*.6,Y-c*.6,z+.012),(X+c,Y+d,z+.02),(X-d*.6,Y+c*.6,z+.008)]; f.append((k,k+1,k+2,k+3))
    [netz(v,f,m_) for (v,f),m_ in zip(D,bl)]
    N.fertig(); ink = mat('ladenschrift',CREME,.6)
    for t,o,g,s in T: schrift(t,o,g,ink,None,(pi/2,0,-s*pi/2),.012)
    for q,TE,_ in enden: [schrift(t,o,g,ink,q,(pi/2,0,-s*pi/2),.012) for t,o,g,s in TE]
LACKE = [(.75,.14,.05),(.90,.78,.55),(.03,.28,.33),(.10,.16,.36),(.80,.50,.08),(.55,.57,.60)]
def autos(): return [auto(l, CREME if i == 2 else None) for i,l in enumerate(LACKE)]
def leute():
    """Sechs Grundfiguren, die geklont werden."""
    return [statist((.70,.16,.08),(.10,.05,.03),haarform='bob'), statist((.10,.24,.42),(.30,.16,.08),haut=(.42,.21,.11)), statist((.82,.58,.16),(.62,.36,.14),haarform='bob',dick=1.1), statist((.14,.36,.20),(.55,.52,.50),haarform='muetze',dick=1.15), statist((.40,.12,.34),(.75,.72,.68),haarform='bob',dick=1.05,groesse=.94), statist((.55,.56,.60),(.06,.04,.03),haarform='kurz',dick=.92,groesse=1.05)]
def geh(F, t, f=1.5):
    p = 2*pi*f*t; F.w.location.z += .035*abs(sin(p)); F.w.rotation_euler[1] = .03*sin(p); [setattr(b,'rotation_euler',((1 if i else -1)*.5*sin(p),0,0)) for i,b in enumerate(F.beine)]
