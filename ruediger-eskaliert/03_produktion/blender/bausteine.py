"""Wiederverwendbare Bausteine: Materialien, Grundformen, Rüdiger, Tonne, Taube, Vorgarten, Licht."""
import bpy, math, random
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
def kugel(l, s, m, e=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, location=l); o = bpy.context.object
    o.scale = s if hasattr(s, '__len__') else (s,)*3; return fertig(o, m, e)
def quader(l, s, m, e=None, bevel=.03, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=l, rotation=rot); o = bpy.context.object; o.scale = s
    bpy.ops.object.transform_apply(location=False, rotation=False); return fertig(o, m, e, bevel)
def zylinder(l, r, h, m, e=None, rot=(0,0,0), bevel=0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=l, rotation=rot, vertices=64); return fertig(bpy.context.object, m, e, bevel)
def ring(l, r, d, m, e=None, rot=(0,0,0), s=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=d, location=l, rotation=rot, major_segments=64, minor_segments=16)
    o = bpy.context.object; o.scale = s; return fertig(o, m, e)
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
    # Beine und Pantoffeln
    for s in (-1, 1):
        zylinder((s*.19,0,.33), .125, .40, hose, w, bevel=.02)
        kugel((s*.20,-.10,.095), (.145,.25,.10), karo(), w); quader((s*.20,-.09,.022), (.25,.46,.045), mat('sohle',(.05,.035,.03),.8), w, .02)
        ring((s*.195,.0,.145), .115, .038, mat('futter',(.80,.62,.42),1), w)
    # Arme
    for p in (arm_l, arm_r):
        schlauch(p, [.125,.105,.092], jacke, w); kugel(p[0], .128, jacke, w); a, b = Vector(p[-1]), Vector(p[-2]); d = (a-b).normalized(); s = -1 if p[0][0] < 0 else 1
        kugel(a, .098, leiste, w); h = a+d*.085; kugel(h, .098, haut, w)
        kugel(h+Vector((-s*.075,-.045,.03)), (.036,.036,.055), haut, w)
    # Kopf
    K = bpy.data.objects.new('Kopf', None); bpy.context.scene.collection.objects.link(K); K.parent = w; K.location = (0,0,1.88); K.rotation_euler = (0,0,kopf_dreh)
    kugel((0,0,0), (.50,.48,.49), haut, K); kugel((0,-.50,-.045), (.085,.085,.075), mat('nase',(.86,.36,.25),.4,sss=.12), K)
    for s in (-1, 1):
        kugel((s*.495,.02,-.03), (.055,.095,.12), haut, K); ax = s*.165
        kugel((ax,-.405,.075), .125, weiss, K); kugel((ax+blick[0]*.05,-.512,.052+blick[1]*.05), (.043,.028,.050), dunkel, K)
        lid = kugel((ax,-.405,.075), .134, haut, K)   # schweres Lid: obere Halbkugel
        d = lid.data; import bmesh; b = bmesh.new(); b.from_mesh(d); bmesh.ops.delete(b, geom=[q for q in b.verts if q.co.z < -.01], context='VERTS'); b.to_mesh(d); b.free()
        lid.rotation_euler = (.10, s*.10, 0); so = lid.modifiers.new('d','SOLIDIFY'); so.thickness = .05
        schlauch([(ax-.115,-.475,.235+brauen*(.03 if s<0 else -.03)), (ax,-.505,.262+brauen*.03*(1 if s>0 else .3)), (ax+.115,-.475,.235+brauen*(.03 if s>0 else -.03))], [.020,.031,.020], haar, K)
        # Haarkranz
        for i in range(9):
            t = i/8; a = .12+t*1.42; kugel((s*.475*math.cos(a), .455*math.sin(a)+.03, .06+.05*math.sin(t*3)), (.10,.10,.135), haar, K)
    schlauch([(-.105,-.455,-.215),(0,-.475,-.205),(.105,-.455,-.222)], .0115, mat('mund',(.20,.03,.03),.5), K)
    # Lesebrille auf der Stirn
    ge = mat('gestell', (.10,.018,.09), .2)
    for s in (-1, 1):
        ring((s*.135,-.375,.375), .098, .013, ge, K, (.72,0,s*.18)); schlauch([(s*.232,-.33,.375),(s*.42,-.12,.27),(s*.505,.03,.07)], .010, ge, K)
    schlauch([(-.04,-.405,.385),(0,-.415,.40),(.04,-.405,.385)], .011, ge, K)
    # Antenne: liegende bis senkrechte Haarsträhne
    q = antenne; P0 = Vector((.02,.10,.475)); pts = []
    for i in range(6):
        t = i/5; lieg = Vector((-.42*t,-.02*t,.05*math.sin(t*2.6)-.10*t*t)); steh = Vector((.05*math.sin(t*5),0,.46*t)); pts.append(P0+lieg*(1-q)+steh*q)
    schlauch(pts, [.030,.027,.023,.018,.013,.006], haar, K)
    return w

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
