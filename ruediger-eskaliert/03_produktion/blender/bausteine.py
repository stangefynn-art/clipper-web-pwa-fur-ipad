"""Wiederverwendbare Bausteine: Materialien, Grundformen, Rüdiger, Tonne, Taube, Vorgarten, Licht."""
import bpy, bmesh, math, random
from mathutils import Vector
PETROL, AUBERGINE, CREME, ORANGE = (.012,.17,.20), (.085,.014,.075), (.88,.76,.55), (1,.20,.025)
HAUT, GRAU, DUNKEL = (.86,.50,.34), (.42,.42,.45), (.012,.010,.016)

def neu():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def principled(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def mat(name, farbe, rau=.5, bump=None, sss=0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; p = principled(m); nt = m.node_tree
    p.inputs['Base Color'].default_value = (*farbe, 1); p.inputs['Roughness'].default_value = rau
    if sss: p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (.12,.05,.03)
    if bump:   # 'strick' = senkrechte Rippen, 'gras' = Rauschen
        t = nt.nodes.new('ShaderNodeTexWave' if bump == 'strick' else 'ShaderNodeTexNoise'); b = nt.nodes.new('ShaderNodeBump')
        co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'], t.inputs['Vector'])
        t.inputs['Scale'].default_value = 13 if bump == 'strick' else 60
        if bump == 'strick': t.inputs['Distortion'].default_value = .6
        b.inputs['Strength'].default_value = .35; b.inputs['Distance'].default_value = .02
        nt.links.new(t.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal'])
    return m
def karo():
    if 'karo' in bpy.data.materials: return bpy.data.materials['karo']
    m = mat('karo', (1,1,1), .9); nt = m.node_tree; c = nt.nodes.new('ShaderNodeTexChecker'); co = nt.nodes.new('ShaderNodeTexCoord')
    c.inputs['Scale'].default_value = 3.2; c.inputs['Color1'].default_value = (.42,.06,.04,1); c.inputs['Color2'].default_value = (.75,.55,.32,1)
    nt.links.new(co.outputs['Object'], c.inputs['Vector']); nt.links.new(c.outputs['Color'], principled(m).inputs['Base Color']); return m
def fertig(o, m, eltern=None, bevel=0):
    o.data.materials.append(m)
    if bevel: q = o.modifiers.new('b','BEVEL'); q.width = bevel; q.segments = 5
    if hasattr(o.data, 'polygons'):
        for f in o.data.polygons: f.use_smooth = True
    if eltern: o.parent = eltern
    return o
def _netzform(name, bau):
    """Grundform einmal bauen, danach nur kopieren. Viel schneller als bpy.ops."""
    d = bpy.data.meshes.get(name)
    if d is None: b = bmesh.new(); bau(b); d = bpy.data.meshes.new(name); b.to_mesh(d); b.free(); d.use_fake_user = True
    return d.copy()
def _objekt(d, l, rot=(0,0,0)):
    o = bpy.data.objects.new('teil', d); bpy.context.scene.collection.objects.link(o); o.location = l; o.rotation_euler = rot; return o
def kugel(l, s, m, e=None):
    o = _objekt(_netzform('_kugel', lambda b: bmesh.ops.create_uvsphere(b, u_segments=48, v_segments=24, radius=1)), l)
    o.scale = s if hasattr(s, '__len__') else (s,)*3; return fertig(o, m, e)
def quader(l, s, m, e=None, bevel=.03, rot=(0,0,0)):
    d = _netzform('_quader', lambda b: bmesh.ops.create_cube(b, size=1))
    for v in d.vertices: v.co.x *= s[0]; v.co.y *= s[1]; v.co.z *= s[2]
    return fertig(_objekt(d, l, rot), m, e, bevel)
def zylinder(l, r, h, m, e=None, rot=(0,0,0), bevel=0):
    d = _netzform('_zylinder', lambda b: bmesh.ops.create_cone(b, cap_ends=True, segments=48, radius1=1, radius2=1, depth=1))
    for v in d.vertices: v.co.x *= r; v.co.y *= r; v.co.z *= h
    return fertig(_objekt(d, l, rot), m, e, bevel)
def ring(l, r, d, m, e=None, rot=(0,0,0), s=(1,1,1)):
    n, k = 48, 12; v = [((r+d*math.cos(b))*math.cos(a), (r+d*math.cos(b))*math.sin(a), d*math.sin(b)) for a in [2*math.pi*i/n for i in range(n)] for b in [2*math.pi*j/k for j in range(k)]]
    f = [(i*k+j, (i+1)%n*k+j, (i+1)%n*k+(j+1)%k, i*k+(j+1)%k) for i in range(n) for j in range(k)]; q = bpy.data.meshes.new('ring'); q.from_pydata(v, [], f); q.update()
    o = _objekt(q, l, rot); o.scale = s; return fertig(o, m, e)
def schlauch(punkte, r, m, e=None):
    """Weiche Röhre durch Punkte. r = Zahl oder Liste je Punkt."""
    c = bpy.data.curves.new('schlauch','CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 8; c.use_fill_caps = True
    s = c.splines.new('BEZIER'); s.bezier_points.add(len(punkte)-1)
    for i, p in enumerate(punkte):
        b = s.bezier_points[i]; b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'; b.radius = r[i] if hasattr(r,'__len__') else r
    o = bpy.data.objects.new('schlauch', c); bpy.context.scene.collection.objects.link(o); return fertig(o, m, e)
def netz(v, f, m, e=None):
    d = bpy.data.meshes.new('n'); d.from_pydata(v, [], f); d.update(); o = bpy.data.objects.new('n', d)
    bpy.context.scene.collection.objects.link(o); return fertig(o, m, e)

class Arm:
    """Arm aus Schulter, Ellbogen, Hand. setze() bewegt ihn."""
    def __init__(self, p, stoff, bund, haut, e, dick=1):
        self.s = -1 if p[0][0] < 0 else 1; self.d = dick
        self.rohr = schlauch(p, [.125*dick,.105*dick,.092*dick], stoff, e); kugel(p[0], .128*dick, stoff, e)
        self.bund = kugel((0,0,0), .098*dick, bund, e); self.hand = kugel((0,0,0), .098*dick, haut, e); self.daumen = kugel((0,0,0), (.036,.036,.055), haut, e); self.setze(p)
    def setze(self, p):
        for b, c in zip(self.rohr.data.splines[0].bezier_points, p): b.co = c; b.handle_left_type = b.handle_right_type = 'AUTO'
        a, b = Vector(p[-1]), Vector(p[-2]); d = (a-b).normalized(); h = a+d*.085*self.d
        self.bund.location = a; self.hand.location = h; self.daumen.location = h+Vector((-self.s*.075,-.045,.03)); self.ende = h
class Figur:
    def __init__(self, w, K, beine, arme, strähne=None): self.w, self.K, self.beine, self.arme, self.strähne = w, K, beine, arme, strähne
    def ort(self, x, y, z=0, dreh=None):
        self.w.location = (x,y,z)
        if dreh is not None: self.w.rotation_euler[2] = dreh
    def trab(self, t, f=3.4, neigung=.20, arme=True):
        """Zügiger Trab. Wird nach ort() aufgerufen."""
        p = 2*math.pi*f*t; self.w.location.z += .10*abs(math.sin(p)); self.w.rotation_euler[0] = neigung; self.w.rotation_euler[1] = .05*math.sin(p)
        self.K.rotation_euler = (-neigung*.8+.05*math.sin(2*p+.6), 0, .04*math.sin(p))
        for i, b in enumerate(self.beine): b.rotation_euler[0] = (1 if i else -1)*.85*math.sin(p)
        if arme:
            for i, a in enumerate(self.arme):
                s = a.s; q = (-1 if i else 1)*math.sin(p); y = -.02+.24*q; a.setze(((s*.40,0,1.24),(s*.60,y+.04,.99),(s*.52,y-.27,1.06-.16*q)))
    def knie_an(self):
        """Tauscht die steifen Beine gegen Beine mit Knie. Die Pantoffeln bleiben."""
        self.rohre = []
        for g in self.beine:
            c = [o for o in g.children if abs(o.location.x) < .001 and abs(o.location.y) < .001]; m = c[0].data.materials[0]
            for o in c: o.hide_render = True
            self.rohre.append((g, g.location.x, schlauch([(0,0,0),(0,0,-.1),(0,0,-.2)], [.165,.140,.118], m, self.w)))
    def renn(self, t, f=3.1, neigung=.26, hub=.13, griff=None):
        """Rennen mit Knien. Blick und Lauf nach -y (vor der Drehung). Nach ort() aufrufen. griff: Punkt (y,z) vor dem Körper, den beide Hände halten."""
        ph = f*t; tau = 2*math.pi; flug = .5-.5*math.cos(2*tau*ph-.9); h = hub+.13*flug; self.w.location.z += h
        self.w.rotation_euler[0] = neigung+.03*math.sin(2*tau*ph); self.w.rotation_euler[1] = .055*math.sin(tau*ph); n = self.w.rotation_euler[0]
        self.K.rotation_euler = (-neigung*.75+.06*math.sin(2*tau*ph+.8), 0, .05*math.sin(tau*ph))
        lok = lambda y, z: (y*math.cos(n)+z*math.sin(n), -y*math.sin(n)+z*math.cos(n))   # aufrecht -> geneigt
        for i, (g, x, rohr) in enumerate(self.rohre):
            q = (ph+.5*i) % 1; S = .36
            if q < S: r = q/S; y = -.40+.86*r; z = .11+.10*max(0,r-.6)/.4; k = -.25*(1-r)**2+.75*max(0,r-.55)/.45           # Fuß am Boden, wandert nach hinten
            else: r = (q-S)/(1-S); u = r*r*(3-2*r); y = .46-.86*u; z = .21-.10*r+.40*math.sin(math.pi*min(1,r*1.12))**1.0*(1-.35*r) if r < .89 else .11+.02*(1-r); k = .75+.55*math.sin(math.pi*r)-1.0*u*1.0   # Ferse hoch, Knie nach vorn
            hy, hz = 0, .56; fy, fz = lok(y, z-h); dy, dz = fy-hy, fz-hz; d = min(.70, math.hypot(dy,dz)); L = .37; w_ = math.atan2(dy,-dz); beug = math.sqrt(max(0,L*L-d*d/4)); my, mz = hy+dy/2, hz+dz/2
            ky, kz = my-beug*math.cos(w_), mz-beug*math.sin(w_)
            for b, c in zip(rohr.data.splines[0].bezier_points, ((x*.95,hy,hz+.04),(x*1.12,ky,kz),(x,fy,fz+.03))): b.co = c; b.handle_left_type = b.handle_right_type = 'AUTO'
            k -= n; g.rotation_euler[0] = k; g.location = (x, fy-.38*math.sin(k), fz+.38*math.cos(k))
        for i, a in enumerate(self.arme):
            s = a.s
            if griff: hy, hz = lok(griff[0], griff[1]-self.w.location.z); a.setze(((s*.40,0,1.24),(s*.63,hy*.45+.06,(1.24+hz)/2-.10),(s*.24,hy,hz)))
            else: q = math.cos(tau*(ph+.5*i)); a.setze(((s*.40,0,1.24),(s*.62,.12-.24*q,1.0),(s*.46,-.16-.32*q,1.06+.20*q)))
    def steh(self):
        self.w.rotation_euler[0] = self.w.rotation_euler[1] = 0
        for b in self.beine: b.rotation_euler[0] = 0
    def zeige(self, an):
        for o in self.w.children_recursive: o.hide_render = not an
def gelenk(name, e=None, ort=(0,0,0)):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.parent = e; o.location = ort; return o

# --- Rüdiger ---------------------------------------------------------------
PROFIL = [(.44,.0),(.45,.34),(.55,.47),(.70,.53),(.88,.51),(1.05,.45),(1.22,.37),(1.36,.28),(1.46,.19)]
def radius(z):
    for (a,ra),(b,rb) in zip(PROFIL, PROFIL[1:]):
        if a <= z <= b:
            t = (z-a)/(b-a); t = t if a < .5 else t; return ra+(rb-ra)*t
    return PROFIL[-1][1]
def r_glatt(z): return sum(radius(min(1.46,max(.452,z+d))) for d in (-.06,-.03,0,.03,.06))/5
def flicken(z0, z1, breite, abstand, m, e, n=40, k=14):
    """Fläche auf der Körpervorderseite; breite(z) = halbe Breite."""
    v, f = [], []
    for i in range(n+1):
        z = z0+(z1-z0)*i/n; r = r_glatt(z)+abstand; w = breite(z)
        for j in range(k+1):
            a = (w*(2*j/k-1))/r; v.append((r*math.sin(a), -r*math.cos(a), z))
    for i in range(n):
        for j in range(k): q = i*(k+1)+j; f.append((q, q+1, q+k+2, q+k+1))
    return netz(v, f, m, e)
KNOPF_Z = [.69+.108*i for i in range(7)]
class Mund:
    """Mund mit Lippen, Zähnen und Zunge auf der Kopfrundung. mund(auf, laechel, schief, rund): alles 0..1, laechel auch negativ."""
    def __init__(s, K, form, zc, w, lippe, dick=.017, grund=0, offset=.004):
        A,B,C,cy,cz = form; n = 36; k = 8; m = 16
        fl = lambda x, z: cy-B*math.sqrt(max(.04, 1-(x/A)**2-((z-cz)/C)**2))
        def punkte(ho, hu, l, r, br):
            W = w*br; v = []; kr = lambda x: (l if x < 0 else r)*min(1.2, abs(x)/W)**2
            for i in range(n):
                a = 2*math.pi*i/n; c,q = math.cos(a),math.sin(a); d = dick*(.42+.58*abs(q)**.6)*(1.0 if q > 0 else 1.18); x = (W+d*.4)*c; z = zc+((ho if q > 0 else hu)*abs(q)**.75+d*.85*min(1,abs(q)*3))*(1 if q > 0 else -1)+kr(x)
                for j in range(k): b = 2*math.pi*j/k; xx = x+d*math.cos(b)*c*.6; zz = z+d*math.cos(b)*(1 if q > 0 else -1)*min(1,abs(q)*2+.25); v.append((xx, fl(xx,zz)-offset-d*(.35+.65*math.sin(b)), zz))
            for (o0,o1,br_,vor) in ((1,-1,1,.003),(1,.25,.86,.008),(-.25,-1,.62,.007)):   # Mundhöhle, obere Zähne, Zunge
                for i in range(m+1):
                    c = -1+2*i/m; x = W*br_*c; q = math.sqrt(max(0,1-(c*br_)**2))**.75; zo,zu = ho*q,-hu*q; mi,ha = (zo+zu)/2,(zo-zu)/2
                    for o in (o0,o1): z = zc+mi+ha*o+kr(x); v.append((x, fl(x,z)-offset-vor, z))
            return v
        f = [(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)]; mi = [0]*len(f); b0 = n*k
        for q in range(3): f += [(b0+2*i,b0+2*i+1,b0+2*i+3,b0+2*i+2) for i in range(m)]; mi += [q+1]*m; b0 += 2*(m+1)
        G = (.0015,.0015,grund,grund,1); o = netz(punkte(*G), f, lippe, K); s.o = o; [o.data.materials.append(x) for x in (mat('mundhoehle',(.035,.006,.008),.7),mat('zaehne',(.88,.85,.78),.25),mat('zunge',(.62,.13,.12),.45))]
        for p,x in zip(o.data.polygons, mi): p.material_index = x; p.use_smooth = x == 0
        o.shape_key_add(name='Basis'); s.k = {}
        for name,P_ in {'auf':(.022,.088,grund,grund,1),'laechel':(.0015,.0015,grund+.050,grund+.050,1.14),'schief':(.0015,.0015,grund-.004,grund+.060,1.08),'rund':(.0015,.0015,grund,grund,.58)}.items():
            q = o.shape_key_add(name=name); [setattr(q.data[i],'co',c) for i,c in enumerate(punkte(*P_))]; q.slider_min = -1.5; q.slider_max = 1.5; q.value = 0; s.k[name] = q
    def __call__(s, auf=0, laechel=0, schief=0, rund=0):
        for n,v in (('auf',auf),('laechel',laechel),('schief',schief),('rund',rund)): s.k[n].value = v
def sprich_ham(t, a):
    """Lippen für „Das ham wa gleich.“ ab Sekunde a. Gibt (auf, laechel, schief, rund) zurück."""
    t -= a; P_ = ((-.06,0,0),(.07,.62,.1),(.17,.10,.25),(.27,.85,.05),(.37,.0,0),(.43,.12,.5),(.52,.62,.1),(.60,.15,.2),(.72,.95,.0),(.84,.35,.45),(.95,.10,.2),(1.06,0,0))
    if not P_[0][0] < t < P_[-1][0]: return 0,0,0,0
    i = next(i for i in range(len(P_)-1) if P_[i+1][0] >= t); q = (t-P_[i][0])/(P_[i+1][0]-P_[i][0]); q = q*q*(3-2*q); auf,br = (P_[i][j]+(P_[i+1][j]-P_[i][j])*q for j in (1,2)); return auf,br*.5,0,.35 if .40 < t < .50 else 0
def ruediger(knoepfe=1, antenne=.2, arm_l=((-.40,0,1.24),(-.60,-.06,1.0),(-.60,-.16,.74)), arm_r=((.40,0,1.24),(.60,-.06,1.0),(.60,-.16,.74)), blick=(0,0), brauen=0, kopf_dreh=0):
    """knoepfe 0-6 = geschlossene Knöpfe von unten, antenne 0-1 = Aufrichtung der Strähne."""
    w = bpy.data.objects.new('Ruediger', None); bpy.context.scene.collection.objects.link(w)
    jacke = mat('jacke', PETROL, .85, 'strick'); leiste = mat('leiste', (.007,.10,.12), .85); hemd = mat('hemd', CREME, .7)
    hose = mat('hose', AUBERGINE, .8); haut = mat('haut', HAUT, .42, sss=.12); haar = mat('haar', GRAU, .6); dunkel = mat('dunkel', DUNKEL, .15)
    knopf = mat('knopf', ORANGE, .22); weiss = mat('weiss', (.9,.88,.84), .12); leder = mat('leder', (.22,.075,.03), .45)
    # Körper als Drehkörper
    n, k, v, f = 60, 72, [], []
    for i in range(n+1):
        z = .452+(1.46-.452)*i/n; r = r_glatt(z)
        if i < 5: r *= (.80+.2*math.sin(i/5*math.pi/2))
        for j in range(k): a = 2*math.pi*j/k; v.append((r*math.sin(a), -r*math.cos(a), z))
    for i in range(n):
        for j in range(k): f.append((i*k+j, i*k+(j+1)%k, (i+1)*k+(j+1)%k, (i+1)*k+j))
    f += [tuple(range(k))[::-1], tuple(range(n*k, n*k+k))]; netz(v, f, jacke, w)
    # Ausschnitt: je mehr Knöpfe zu, desto kleiner das V
    offen = KNOPF_Z[knoepfe-1]+.04 if knoepfe else .50
    auf = lambda z: .008+.20*max(0,(z-offen)/(1.46-offen))**.8*min(1,(1.46-offen)/.5+.35)
    flicken(offen, 1.455, auf, .012, hemd, w)
    flicken(.50, 1.45, lambda z: .062, .010, leiste, w) if knoepfe == 6 else flicken(.50, offen+.01, lambda z: .062, .010, leiste, w)
    for s in (-1, 1):   # Blenden links und rechts am V
        pts = [(s*(auf(z)+.02), -math.sqrt(max(.001, (r_glatt(z)+.014)**2-(auf(z)+.02)**2)), z) for z in [offen+(1.45-offen)*i/9 for i in range(10)]]
        schlauch(pts, .026, leiste, w)
    for i in range(6):
        z = KNOPF_Z[i]; zu = i < knoepfe; x = 0 if zu else auf(z)+.02; r = r_glatt(z)+(.03 if zu else .05)
        y = -math.sqrt(r*r-x*x); neig = math.atan((r_glatt(z+.02)-r_glatt(z-.02))/.04)
        o = zylinder((x, y, z), .043, .024, knopf, w, (math.pi/2+neig, 0, math.asin(x/r)), .008)
        for a in range(4):
            u = a*math.pi/2+math.pi/4; zylinder((.013*math.cos(u), .013*math.sin(u), .0135), .0055, .006, dunkel).parent = o
    z = KNOPF_Z[6]; r = r_glatt(z)+.045   # loser Faden, wo Knopf sieben fehlt
    x = auf(z)+.02; y = -math.sqrt(r*r-x*x)
    for d in (-1, 1): schlauch([(x,y,z),(x+.012*d,y-.022,z-.012),(x+.02*d,y-.02,z-.045)], .0045, knopf, w)
    for s in (-1, 1):   # Hemdkragen
        o = quader((s*.115,-.20,1.44), (.17,.025,.10), hemd, w, .012, (.55, s*.5, s*.45))
    ring((0,0,.585), .512, .022, leder, w); quader((.30,-.45,.585), (.27,.13,.17), leder, w, .05, (0,0,.55)); quader((.335,-.515,.61), (.17,.02,.012), knopf, w, .004, (0,0,.55))
    # Beine und Pantoffeln, je an einem Hüftgelenk
    beine = []
    for s in (-1, 1):
        g = gelenk('Huefte', w, (s*.19,0,.52)); beine.append(g)
        zylinder((0,0,-.17), .125, .44, hose, g, bevel=.02)
        kugel((s*.01,-.10,-.425), (.145,.25,.10), karo(), g); quader((s*.01,-.09,-.498), (.25,.46,.045), mat('sohle',(.05,.035,.03),.8), g, .02)
        ring((s*.005,.0,-.375), .115, .038, mat('futter',(.80,.62,.42),1), g)
    arme = [Arm(arm_l, jacke, leiste, haut, w), Arm(arm_r, jacke, leiste, haut, w)]
    # Kopf
    K = bpy.data.objects.new('Kopf', None); bpy.context.scene.collection.objects.link(K); K.parent = w; K.location = (0,0,1.88); K.rotation_euler = (0,0,kopf_dreh)
    kugel((0,0,0), (.50,.48,.49), haut, K); kugel((0,-.50,-.045), (.085,.085,.075), mat('nase',(.86,.36,.25),.4,sss=.12), K)
    for s in (-1, 1):
        kugel((s*.495,.02,-.03), (.055,.095,.12), haut, K); ax = s*.165
        kugel((ax,-.405,.075), .125, weiss, K); kugel((ax+blick[0]*.05,-.512,.052+blick[1]*.05), (.043,.028,.050), dunkel, K)
        lid = kugel((ax,-.405,.075), .134, haut, K)   # schweres Lid: obere Halbkugel
        d = lid.data; b = bmesh.new(); b.from_mesh(d); bmesh.ops.delete(b, geom=[q for q in b.verts if q.co.z < -.01], context='VERTS'); b.to_mesh(d); b.free()
        lid.rotation_euler = (.10, s*.10, 0); so = lid.modifiers.new('d','SOLIDIFY'); so.thickness = .05
        schlauch([(ax-.115,-.475,.235+brauen*(.03 if s<0 else -.03)), (ax,-.505,.262+brauen*.03*(1 if s>0 else .3)), (ax+.115,-.475,.235+brauen*(.03 if s>0 else -.03))], [.020,.031,.020], haar, K)
        # Haarkranz
        for i in range(9):
            t = i/8; a = .12+t*1.42; kugel((s*.475*math.cos(a), .455*math.sin(a)+.03, .06+.05*math.sin(t*3)), (.10,.10,.135), haar, K)
    MU = Mund(K, (.50,.48,.49,0,0), -.235, .118, mat('mund_r',(.58,.20,.15),.45), .017, -.012)
    # Lesebrille auf der Stirn
    ge = mat('gestell', (.10,.018,.09), .2)
    for s in (-1, 1):
        ring((s*.135,-.375,.375), .098, .013, ge, K, (.72,0,s*.18)); schlauch([(s*.232,-.33,.375),(s*.42,-.12,.27),(s*.505,.03,.07)], .010, ge, K)
    schlauch([(-.04,-.405,.385),(0,-.415,.40),(.04,-.405,.385)], .011, ge, K)
    # Antenne: liegende bis senkrechte Haarsträhne
    q = antenne; P0 = Vector((.02,.10,.475)); pts = []
    for i in range(6):
        t = i/5; lieg = Vector((-.42*t,-.02*t,.05*math.sin(t*2.6)-.10*t*t)); steh = Vector((.05*math.sin(t*5),0,.46*t)); pts.append(P0+lieg*(1-q)+steh*q)
    strähne = schlauch(pts, [.030,.027,.023,.018,.013,.006], haar, K)
    F_ = Figur(w, K, beine, arme, strähne); F_.mund = MU; return F_

# --- Requisiten -------------------------------------------------------------
def tonne(ort=(0,0,0), farbe=(.018,.018,.024)):
    e = bpy.data.objects.new('Tonne', None); bpy.context.scene.collection.objects.link(e); m = mat('tonne'+str(farbe), farbe, .38); g = mat('griff', (.05,.05,.06), .3)
    o = quader((0,0,.62), (.66,.66,1.02), m, e, .07)
    for v in o.data.vertices:
        if v.co.z < 0: v.co.x *= .84; v.co.y *= .84
    quader((0,-.02,1.17), (.74,.77,.09), m, e, .04); zylinder((0,.40,1.12), .028, .5, g, e, (0,math.pi/2,0)); quader((0,-.335,.80), (.30,.02,.18), mat('schild',CREME,.6), e, .015)
    for s in (-1,1): zylinder((s*.30,.27,.13), .13, .07, g, e, (0,math.pi/2,0), .02)
    e.location = ort; return e
def taube(ort, dreh=0):
    e = bpy.data.objects.new('Taube', None); bpy.context.scene.collection.objects.link(e); g = mat('taube',(.24,.27,.34),.6); d = mat('dunkel',DUNKEL,.15)
    kugel((0,.02,.14), (.105,.16,.105), g, e); kugel((0,-.09,.29), (.066,.070,.066), g, e); kugel((0,-.06,.21), (.062,.066,.08), mat('hals',(.03,.22,.18),.3), e)
    kugel((0,.19,.13), (.055,.11,.022), mat('fluegel',(.12,.13,.18),.6), e)
    for s in (-1,1): kugel((s*.10,.05,.15), (.022,.13,.07), mat('fluegel',(.12,.13,.18),.6), e); kugel((s*.052,-.125,.305), .016, mat('auge',(1,.35,.05),.2), e); kugel((s*.060,-.134,.305), .009, d, e); zylinder((s*.035,0,.03), .009, .07, mat('fuss',(.8,.2,.12),.5), e)
    bpy.ops.mesh.primitive_cone_add(radius1=.018, depth=.06, location=(0,-.175,.285), rotation=(math.pi/2,0,0)); fertig(bpy.context.object, d, e)
    e.location = ort; e.rotation_euler = (0,0,dreh); return e
def vorgarten():
    random.seed(7); wand = mat('wand',(.80,.42,.24),.85); weiss = mat('rahmen',(.85,.80,.70),.6); glas = mat('glas',(.03,.09,.14),.08)
    bpy.ops.mesh.primitive_plane_add(size=80); fertig(bpy.context.object, mat('rasen',(.12,.30,.045),.95,'gras'))
    quader((0,-1.2,.01), (60,3.4,.06), mat('gehweg',(.42,.36,.32),.9), bevel=.02); quader((0,-4.9,.0), (60,4,.04), mat('strasse',(.07,.07,.09),.9), bevel=.01)
    for i in range(-14,15): quader((i*1.1,-1.2,.041), (.02,3.4,.003), mat('fuge',(.22,.18,.17),1), bevel=0)
    H = 7
    quader((-1.0,H+2,2.6), (7,4,5.2), wand, bevel=.08); quader((-1.0,H-.04,.25), (7.05,.1,.5), mat('sockel',(.30,.14,.12),.9), bevel=.02)
    d = netz([(-4.9,H-.5,5.0),(2.9,H-.5,5.0),(2.9,H+2,7.6),(-4.9,H+2,7.6),(-4.9,H+4.5,5.0),(2.9,H+4.5,5.0)], [(0,1,2,3),(3,2,5,4),(0,3,4),(1,5,2)], mat('dach',(.30,.055,.05),.8)); d.modifiers.new('s','SOLIDIFY').thickness = .2
    for x,z in ((-3.2,1.9),(1.2,1.9),(-3.2,4.0),(-1.0,4.0),(1.2,4.0)):
        quader((x,H-.03,z), (1.35,.14,1.45), weiss, bevel=.03); quader((x,H-.09,z), (1.10,.08,1.20), glas, bevel=.01); quader((x,H-.14,z), (.06,.05,1.2), weiss, bevel=.01); quader((x,H-.22,z-.78), (1.5,.34,.10), weiss, bevel=.02)
        for i in range(5): kugel((x-.55+i*.27,H-.3,z-.62), .13, mat('blume%d'%(i%2), ((.95,.18,.05),(.95,.62,.45))[i%2], .7))
    quader((-1.0,H-.04,1.15), (1.25,.16,2.35), weiss, bevel=.03); quader((-1.0,H-.11,1.12), (1.02,.1,2.15), mat('tuer',PETROL,.4), bevel=.03); kugel((-.62,H-.2,1.1), .06, mat('knopf',ORANGE,.22))
    quader((-1.0,3.6,.03), (1.1,6.4,.06), mat('gehweg',(.42,.36,.32),.9), bevel=.02)
    z = mat('zaun',(.86,.78,.64),.7)
    for i in range(-22,23):
        x = i*.27
        if -1.75 < x < -.25: continue
        quader((x,.95,.48), (.15,.05,.86), z, bevel=.022)
    for a,b in ((-6,-1.7),(-.25,6)):
        for h in (.28,.68): quader(((a+b)/2,.99,h), (b-a,.05,.09), z, bevel=.015)
    for x,y,s in ((3.9,4.6,1.1),(-6.6,5.0,1.3),(6.8,8,1.8),(-9,10,2.2),(9.5,12,2.4)):
        zylinder((x,y,s*.8), .13*s, s*1.7, mat('stamm',(.13,.055,.03),.9))
        for _ in range(9): kugel((x+random.uniform(-.7,.7)*s, y+random.uniform(-.6,.6)*s, s*(2.1+random.uniform(-.5,.7))), s*random.uniform(.45,.72), mat('laub%d'%random.randint(0,2), random.choice([(.10,.26,.05),(.16,.34,.05),(.07,.21,.07)]), .9))
    for i in range(24):
        x = random.uniform(-5,5)
        if abs(x+1) < .9: continue
        kugel((x,H-.6-random.uniform(0,.4),.25), random.uniform(.25,.42), mat('laub0',(.10,.26,.05),.9))

def licht_tag():
    s = bpy.data.lights.new('Sonne','SUN'); s.energy = 6.2; s.angle = .035; s.color = (1,.83,.62); o = bpy.data.objects.new('Sonne', s); o.rotation_euler = (.88,-.12,-.75); bpy.context.scene.collection.objects.link(o)
    r = bpy.data.lights.new('Kante','AREA'); r.energy = 130; r.size = 2; r.color = (1,.72,.45); o = bpy.data.objects.new('Kante', r); o.location = (2.6,2.6,3.2); o.rotation_euler = (Vector((0,0,1.3))-o.location).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
    w = bpy.data.worlds.new('Welt'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    co, sep, ramp = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(co.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0])
    ramp.color_ramp.elements[0].color = (1,.86,.68,1); ramp.color_ramp.elements[1].color = (.10,.42,.86,1); ramp.color_ramp.elements[1].position = .55; bg.inputs[1].default_value = 1.15
def kamera(ort, ziel, brennweite=35, blende=None, fokus=None):
    c = bpy.data.cameras.new('Kamera'); o = bpy.data.objects.new('Kamera', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
    o.location = ort; o.rotation_euler = (Vector(ziel)-Vector(ort)).to_track_quat('-Z','Y').to_euler(); c.lens = brennweite
    if blende: c.dof.use_dof = True; c.dof.aperture_fstop = blende; c.dof.focus_distance = (Vector(fokus or ziel)-Vector(ort)).length
    return o
def rendern(pfad, hoehe=1920, samples=48, threads=2):
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 4
    r.resolution_x, r.resolution_y = hoehe*9//16, hoehe; r.threads_mode = 'FIXED'; r.threads = threads; r.image_settings.file_format = 'PNG'
    s.view_settings.view_transform = 'AgX'
    for l in ('AgX - Punchy','Punchy'):
        try: s.view_settings.look = l; break
        except TypeError: pass
    r.filepath = pfad; bpy.ops.render.render(write_still=True)

# --- Weitere Figuren -----------------------------------------------------------
def statist(jacke, haar, haut=HAUT, hose=(.05,.06,.12), haarform='kurz', dick=1, groesse=1, augen=1, laecheln=0):
    w = gelenk('Statist'); h = mat('haut'+str(haut), haut, .45, sss=.1); j = mat('j'+str(jacke), jacke, .8); hs = mat('h'+str(hose), hose, .8); hr = mat('hr'+str(haar), haar, .7); d = mat('dunkel', DUNKEL, .15)
    kugel((0,0,.88), (.42*dick,.38*dick,.52), j, w); kugel((0,0,.62), (.44*dick,.40*dick,.30), j, w); beine = []
    for s in (-1,1):
        g = gelenk('Huefte', w, (s*.17,0,.52)); beine.append(g); zylinder((0,0,-.2), .115, .5, hs, g, bevel=.02); kugel((0,-.08,-.43), (.13,.22,.09), d, g)
    arme = [Arm(((s*.36*dick,0,1.16),(s*.55*dick,-.05,.94),(s*.52*dick,-.18,.74)), j, j, h, w) for s in (-1,1)]
    K = gelenk('Kopf', w, (0,0,1.72)); kugel((0,0,0), (.44,.42,.44), h, K); kugel((0,-.43,-.04), (.06,.06,.055), h, K)
    for s in (-1,1): kugel((s*.145,-.392,.07), (.042,.030,.068*augen), d, K); kugel((s*.435,.02,-.03), (.045,.08,.10), h, K); schlauch([(s*.09,-.40,.20),(s*.21,-.375,.205)], .014, hr, K)
    schlauch([(-.09,-.405,-.18+.05*laecheln),(0,-.42,-.18-.03*laecheln),(.09,-.405,-.18+.05*laecheln)], .010, mat('mund',(.20,.03,.03),.5), K)
    if haarform == 'kurz': halb((0,.03,.03), (.462,.445,.455), hr, K, .12, .25)
    elif haarform == 'bob': halb((0,.05,.04), (.48,.46,.48), hr, K, .02, .5); [kugel((s*.40,.06,-.12), (.10,.25,.28), hr, K) for s in (-1,1)]
    elif haarform == 'muetze': halb((0,.0,.06), (.465,.45,.44), hr, K, .1, 0); quader((0,-.46,.15), (.52,.26,.035), hr, K, .015)
    w.scale = (groesse,)*3; return Figur(w, K, beine, arme)
def halb(l, s, m, e, ab=0, kipp=0):
    import bmesh
    o = kugel(l, s, m, e); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[q for q in b.verts if q.co.z < ab], context='VERTS'); b.to_mesh(o.data); b.free()
    o.rotation_euler = (-kipp, 0, 0); return o
def fruehauf():
    w = gelenk('Fruehauf'); weiss = mat('anzug', (.92,.92,.90), .35); haut = mat('haut_f', (.80,.44,.24), .3, sss=.1); hr = mat('scheitel', (.10,.055,.03), .25); d = mat('dunkel', DUNKEL, .15)
    zylinder((0,0,1.30), .27, 1.35, weiss, w, bevel=.12); quader((0,-.268,1.3), (.02,.02,1.1), mat('naht',(.35,.35,.36),.5), w, .004); beine = []
    for s in (-1,1):
        g = gelenk('Huefte', w, (s*.13,0,.68)); beine.append(g); zylinder((0,0,-.3), .095, .66, weiss, g, bevel=.02); kugel((0,-.08,-.61), (.10,.2,.075), weiss, g)
    arme = [Arm(((s*.25,0,1.82),(s*.45,-.05,1.5),(s*.40,-.2,1.25)), weiss, weiss, haut, w, .8) for s in (-1,1)]
    K = gelenk('Kopf', w, (0,0,2.42)); kugel((0,0,0), (.33,.33,.47), haut, K); kugel((0,-.34,-.04), (.05,.075,.065), haut, K)
    for s in (-1,1):
        kugel((s*.125,-.275,.09), (.078,.055,.088), mat('weiss',(.9,.88,.84),.12), K); kugel((s*.122,-.327,.09), (.032,.02,.038), d, K); kugel((s*.325,.02,0), (.035,.07,.09), haut, K)
        schlauch([(s*.06,-.30,.225),(s*.13,-.29,.265),(s*.2,-.25,.225)], .015, hr, K)
    halb((0,.02,.07), (.35,.355,.44), hr, K, .32, .22); schlauch([(-.12,-.24,.42),(-.09,0,.525),(-.09,.2,.47)], .016, haut, K)
    schlauch([(-.15,-.272,-.13),(-.08,-.312,-.18),(0,-.325,-.195),(.08,-.312,-.18),(.15,-.272,-.13)], .026, mat('zahn',(.95,.94,.9),.1), K)
    return Figur(w, K, beine, arme)

# --- Orte und Effekte ------------------------------------------------------------
def leucht(name, farbe, staerke):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); e = n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*farbe,1); e.inputs[1].default_value = staerke
    n.links.new(e.outputs[0], n.nodes.new('ShaderNodeOutputMaterial').inputs[0]); return m
def schrift(text, ort, groesse, m, e=None, rot=(math.pi/2,0,0), tiefe=.004):
    import pathlib
    p = str(pathlib.Path(__file__).parent.parent/'schrift'/'Baloo2-ExtraBold.ttf'); c = bpy.data.curves.new('t','FONT'); c.body = text; c.font = bpy.data.fonts.load(p, check_existing=True); c.size = groesse; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = tiefe; c.space_line = .82
    o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m); o.parent = e; o.location = ort; o.rotation_euler = rot; return o
def zettel(text, groesse=.34):
    e = gelenk('Zettel'); quader((0,0,0), (1.5,.02,1.7), mat('papier',(.95,.87,.68),.9), e, .008); schrift(text, (0,-.016,0), groesse, mat('tinte',AUBERGINE,.6), e)
    quader((0,-.012,.74), (.5,.02,.16), mat('klebe',(.95,.35,.08),.6), e, .005); return e
def welt(farbe, staerke=1, oben=None):
    w = bpy.data.worlds.new('Welt'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); bg.inputs[1].default_value = staerke; bg.inputs[0].default_value = (*farbe,1)
    if oben:
        co, sep, ramp = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(co.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0])
        ramp.color_ramp.elements[0].color = (*farbe,1); ramp.color_ramp.elements[1].color = (*oben,1); ramp.color_ramp.elements[1].position = .55
    return bg
def sonne(rot=(.88,-.12,-.75), energie=6, farbe=(1,.83,.62), winkel=.035):
    s = bpy.data.lights.new('Sonne','SUN'); s.energy = energie; s.angle = winkel; s.color = farbe; o = bpy.data.objects.new('Sonne', s); o.rotation_euler = rot; bpy.context.scene.collection.objects.link(o); return o
def flaeche(ort, ziel, energie, groesse=2, farbe=(1,.72,.45)):
    r = bpy.data.lights.new('F','AREA'); r.energy = energie; r.size = groesse; r.color = farbe; o = bpy.data.objects.new('F', r); o.location = ort; o.rotation_euler = (Vector(ziel)-Vector(ort)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def sterne(n=900, r=90, seed=3, groesse=1):
    random.seed(seed); v, f = [], []
    for i in range(n):
        z = random.uniform(-1,1); a = random.uniform(0,6.283); q = math.sqrt(1-z*z); p = Vector((q*math.cos(a), q*math.sin(a), z))*r; g = random.choice([.07,.09,.12,.2])*r/90*groesse; k = len(v)
        for d in ((g,0,0),(-g,0,0),(0,g,0),(0,-g,0),(0,0,g),(0,0,-g)): v.append(p+Vector(d))
        f += [(k+x,k+y,k+z2) for x in (0,1) for y in (2,3) for z2 in (4,5)]
    return netz(v, f, leucht('stern',(1,.93,.82),5))
def planetmat(name, farben, skala=1.6, detail=8, rau=.8, bump=.4, krater=False, leuchten=0, band=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = principled(m); co = nt.nodes.new('ShaderNodeTexCoord'); N = nt.nodes.new('ShaderNodeTexNoise'); N.inputs['Scale'].default_value = skala; N.inputs['Detail'].default_value = detail
    mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(co.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], N.inputs['Vector'])
    if band: mp.inputs['Scale'].default_value = (.35,.35,3.2)
    r = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(N.outputs[0], r.inputs[0]); cr = r.color_ramp
    for i, (pos, f) in enumerate(farben):
        el = cr.elements[i] if i < 2 else cr.elements.new(pos); el.position = pos; el.color = (*f,1)
    nt.links.new(r.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rau; b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .08; h = N.outputs[0]
    if krater:
        V = nt.nodes.new('ShaderNodeTexVoronoi'); V.inputs['Scale'].default_value = 3.2; nt.links.new(co.outputs['Object'], V.inputs['Vector']); R = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(V.outputs['Distance'], R.inputs[0]); e = R.color_ramp.elements
        e[0].position = .16; e[0].color = (0,0,0,1); e[1].position = .30; e[1].color = (1,1,1,1); x = e.new(.42); x.color = (.55,.55,.55,1); h = R.outputs[0]; b.inputs['Strength'].default_value = .9; b.inputs['Distance'].default_value = .16
    nt.links.new(h, b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal'])
    if leuchten: nt.links.new(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = leuchten
    return m
def erde(ort, r):
    g = gelenk('Erde', None, ort); kugel((0,0,0), r, planetmat('erde', [(.0,(.010,.075,.30)),(.50,(.012,.12,.42)),(.515,(.10,.30,.05)),(.62,(.25,.30,.08)),(.72,(.45,.36,.2))], 1.5, 6, .5, .15), g)
    m = planetmat('wolken', [(.50,(1,1,1)),(.62,(1,1,1))], 2.4, 10, 1, .1); nt = m.node_tree; p = principled(m); N = next(n for n in nt.nodes if n.type == 'TEX_NOISE'); R = nt.nodes.new('ShaderNodeValToRGB'); R.color_ramp.elements[0].position = .52; R.color_ramp.elements[1].position = .66; nt.links.new(N.outputs[0], R.inputs[0]); nt.links.new(R.outputs[0], p.inputs['Alpha']); kugel((0,0,0), r*1.012, m, g); return g
def mond(ort, r, delle=False):
    g = gelenk('Mond', None, ort); kugel((0,0,0), r, planetmat('mond', [(.32,(.20,.19,.20)),(.5,(.46,.44,.42)),(.66,(.68,.65,.60))], 2.2, 7, .95, .5, krater=True), g)
    if delle:   # Abdruck in Tonnenform auf der Vorderseite
        k = mat('delle',(.05,.045,.05),1); q = mat('rand',(.62,.59,.55),1); quader((0,-r*.985,.05), (.52,.12,.72), k, g, .05); quader((0,-r*.99,.47), (.66,.13,.10), k, g, .03)
        for x,z,a,b in ((-.32,.05,.10,.86),(.32,.05,.10,.86),(0,-.38,.7,.10),(0,.57,.80,.10),(-.40,.47,.10,.2),(.40,.47,.10,.2)): quader((x,-r*.99,z), (a,.20,b), q, g, .045)
    return g
def flammen(e, ort=(0,0,0), richtung=(0,0,-1), n=26, laenge=1.6, breite=.30, gr=.17):
    """Feuerschweif. Rückgabe: Funktion(t), die ihn animiert."""
    fs = [leucht('f1',(1,.62,.12),7), leucht('f2',(1,.25,.03),5), leucht('f3',(.9,.07,.01),3)]; random.seed(5); L = []
    for i in range(n): L.append((kugel(ort, .1, fs[i%3], e), random.random(), random.uniform(-1,1), random.uniform(-1,1), random.uniform(.6,1.2)))
    d = Vector(richtung).normalized(); a = d.orthogonal().normalized(); b = d.cross(a)
    def f(t, an=1):
        for o,ph,u,v,g in L:
            q = (ph+t*3.4) % 1; o.location = Vector(ort)+d*(q*laenge)+(a*u+b*v)*breite*(1-.5*q); s = max(.001, gr*g*(1-q)*an); o.scale = (s*.9,s*.9,s*1.25)
    return f
def truemmer(liste, seed=1, kraft=5):
    """liste: (Objekt, Startzeit, Stoßrichtung). Rückgabe: Funktion(t)"""
    random.seed(seed); L = [(o, t0, o.location.copy(), Vector(d)*kraft+Vector((random.uniform(-2.5,2.5),random.uniform(-1,2),random.uniform(1.5,5))), [random.uniform(-9,9) for _ in range(3)]) for o,t0,d in liste]
    def f(t):
        for o,t0,p,v,w in L:
            q = max(0, t-t0); o.location = p+v*q+Vector((0,0,-4.9*q*q)); o.rotation_euler = [x*q for x in w]
    return f
def haus(x, y, farbe, b=4, h=4.2, dachfarbe=(.30,.055,.05), front=-1):
    quader((x,y,h/2), (b,b,h), mat('hw'+str(farbe),farbe,.85), bevel=.06); d = mat('hd'+str(dachfarbe),dachfarbe,.8); q = b/2+.25
    netz([(x-q,y-q,h),(x+q,y-q,h),(x+q,y+q,h),(x-q,y+q,h),(x,y-q,h+b*.45),(x,y+q,h+b*.45)], [(0,1,4),(2,3,5),(1,2,5,4),(3,0,4,5),(0,3,2,1)], d).data.shade_flat()
    g = mat('glas',(.03,.09,.14),.08); r = mat('rahmen',(.85,.80,.70),.6)
    for dx in (-.25,.25):
        for z in (.32,.72):
            quader((x+dx*b,y-b/2,z*h), (b*.25,.12,h*.24), r, bevel=.02); quader((x+dx*b,y-b/2-.05,z*h), (b*.20,.08,h*.19), g, bevel=.01)
            for s in (-1,1): quader((x+s*b/2,y+dx*b,z*h), (.12,b*.25,h*.24), r, bevel=.02); quader((x+s*(b/2+.05),y+dx*b,z*h), (.08,b*.20,h*.19), g, bevel=.01)
def hochhaus(x, y, b, h, farbe, eltern=None):
    """Haus mit Fenstern als ein einziges Netz."""
    quader((x,y,h/2), (b,3,h), mat('hh'+str(farbe),farbe,.85), eltern, .08); v, f = [], []; n = int(b/.75)
    for i in range(n):
        for z in range(1, int(h/.95)):
            cx = x-b/2+(i+.5)*b/n; cz = z*.95+.1; k = len(v); v += [(cx-.22,y-1.53,cz-.3),(cx+.22,y-1.53,cz-.3),(cx+.22,y-1.53,cz+.3),(cx-.22,y-1.53,cz+.3)]; f.append((k,k+1,k+2,k+3))
    netz(v, f, mat('glas',(.03,.09,.14),.08), eltern)
