"""Standbilder verschiedener Folgen im neuen Look. Aufruf: python umgebung.py <Motiv> <aus.png> [Höhe] [Samples]"""
import stadt
from probe_stadt import *
import folge_02 as f2, folge_03 as f3, folge_04 as f4, folge_05 as f5
def verkehr(ohne=(3,), n=99): A = autos(); parker(A,[(j,3.35,30-j*7.0,0) for j in range(12) if j not in ohne][:n]+[(j*5+2,-3.35,34-j*6.4,pi) for j in range(12) if j not in (3,4)][:n]); weg(A); return A
def muell():
    """Folge 1: mit der Tonne durch die Innenstadt."""
    strasse(); verkehr(); passanten(leute(),GEHER)(.2,9); L = Lauf(.35); L(.42,lambda t: 13.6-V*t); k = Kam(28); k((-1.55,2.7,1.30),(.42,11,2.15),27)
def broetchen():
    """Folge 2: auf dem Bürostuhl bergab, die Politesse läuft mit."""
    strasse(); verkehr((3,4)); passanten(leute(),GEHER)(.2,9); g,R = f2.stuhlfahrer(1,0); g.location = (.35,8.0,.02); g.rotation_euler = (.10,.10,.12); R.strähne.rotation_euler = (.7,0,0); R.K.rotation_euler = (0,0,-.25)
    P = statist((.06,.14,.34),(.03,.05,.12),haarform='muetze',dick=1.0); P.knie_an(); P.ort(-1.15,8.9,0,.25); P.renn(.30,3.1,.2); P.arme[0].setze(((-.36,0,1.16),(-.52,-.25,1.0),(-.22,-.50,1.12))); P.arme[1].setze(((.36,0,1.16),(.50,-.28,1.02),(.14,-.56,1.26))); quader((-.14,-.56,1.15),(.22,.05,.30),mat('papier',(.92,.90,.84),.8),P.w,.01,(-.5,0,0)); P.K.rotation_euler = (.1,0,.45)
    S_ = dunst('staubwolke',(.80,.72,.62),.5); rnd = random.Random(3)
    for i in range(22): u = i/22; kugel((.35+rnd.uniform(-.4,.4)*(1+u),9.0+5*u,.15+.5*u*rnd.random()),.22+.55*u,S_)
    for i in range(40): kugel((.35+rnd.uniform(-.35,.35),8.3+rnd.random()*1.6,.04+rnd.random()**2*.6),rnd.uniform(.012,.028),leucht('funke',(1,.55,.12),14))
    k = Kam(28); k((-1.5,2.4,1.35),(.05,10,2.0),27,.10)
def gluehkolben():
    m = bpy.data.materials.new('kolben'); m.use_nodes = True; nt = m.node_tree; N, V = nt.nodes, nt.links.new; p = principled(m); p.inputs['Base Color'].default_value = (.9,.7,.4,1); p.inputs['Roughness'].default_value = .08; l = N.new('ShaderNodeLayerWeight'); l.inputs[0].default_value = .42; r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (1,.72,.30,1); r.color_ramp.elements[1].color = (.50,.13,.015,1); r.color_ramp.elements[1].position = .85; V(l.outputs['Facing'], r.inputs[0]); V(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.9; return m
def birne():
    """Folge 3: nachts mit der Leuchtturmlampe nach Hause."""
    stadt.NACHT = True; strasse(); verkehr(); passanten(leute(),GEHER)(.2,9)
    for j in range(4):
        for s in (-1,1): l = bpy.data.lights.new('L','POINT'); l.energy = 150; l.color = (1,.70,.38); l.shadow_soft_size = .15; o = bpy.data.objects.new('L',l); bpy.context.scene.collection.objects.link(o); o.location = (s*3.7,17-j*9-(4.5 if s<0 else 0)+9,4.0)
    R = ruediger(1,.6); R.knie_an(); R.ort(.35,8.2,0,0); R.renn(.36,3.1,.16); z = R.w.location.z; [a.setze(((a.s*.40,0,1.24),(a.s*.72,-.05,1.70),(a.s*.58,-.10,2.25))) for a in R.arme]; G = f3.grosslampe(None,.95,2.2); G.children[0].data.materials[0] = gluehkolben(); G.location = (.35,7.75,z+3.3); G.rotation_euler = (.12,.14,0)
    l = bpy.data.lights.new('Lampe','POINT'); l.energy = 1500; l.color = (1,.68,.34); l.shadow_soft_size = .8; o = bpy.data.objects.new('Lampe',l); bpy.context.scene.collection.objects.link(o); o.location = (.2,6.6,z+3.2); k = Kam(28); k((-1.5,1.9,1.25),(.35,9,2.75),25)
def landhaus(x, y, f, dreh=0, b=6.5):
    N = Netze(); N.q((0,0,2.7),(b,5.6,5.4),f); N.q((0,0,.2),(b+.1,5.7,.4),'grau'); [N.q((0,s*1.75,6.55),(b+.7,4.5,.18),'ziegel') for s in ()]
    g = gelenk('Haus',None,(x,y,0)); g.rotation_euler[2] = dreh
    for s in (-1,1): d = quader((0,s*1.68,6.75),(b+.8,4.35,.16),farbe('ziegel'),g,.02,(-s*.72,0,0)) if False else quader((0,s*1.62,6.62),(b+.8,4.5,.16),farbe('ziegel'),g,.02,(-s*-.68 if s>0 else .68,0,0)); d.rotation_euler = (-s*.68,0,0)
    netz([(s*b/2,q,z) for s in (-1,1) for q,z in ((-2.8,5.4),(2.8,5.4),(0,7.75))],[(0,1,2),(3,5,4)],farbe(f),g)
    for z in (1.75,4.2):
        for q in (-2,-.0,2): 
            if z < 2 and q == 0: N.q((0,-2.84,1.3),(1.2,.12,2.6),'creme'); N.q((0,-2.90,1.25),(1.0,.08,2.4),'tuerkis'); continue
            N.q((q,-2.84,z),(1.2,.12,1.5),'creme'); N.q((q,-2.90,z),(1.0,.03,1.3),'zimmer'); N.q((q,-2.93,z),(1.0,.005,1.3),'glas'); N.q((q,-2.95,z),(.05,.04,1.3),'creme'); N.q((q,-2.95,z+.2),(1.0,.04,.05),'creme'); N.q((q,-2.98,z-.80),(1.3,.3,.08),'creme'); [N.q((q+o*.82,-2.85,z),(.40,.07,1.4),'dunkelgruen') for o in (-1,1)]
    N.q((1.6,.8,7.6),(.6,.6,1.6),'putz3'); N.fertig(g)
def rasen():
    """Folge 4: der Mäher mit vier Laubbläsern zieht ihn quer durchs Dorf."""
    stadt.licht(); rnd = random.Random(5); w = foto('m_wiese','leafy_grass',3.0,(.55,1,.40),.8,1.1,.4); n = 40; H = lambda x,y: .0 if y < 26 else (y-26)**1.35*.030*(1+.5*sin(x*.05+1)); netz([(-90+180*i/n,-20+190*j/n,H(-90+180*i/n,-20+190*j/n)) for j in range(n+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],w)
    hoch = [grasbueschel(70,.34,i,.011,.30) for i in range(4)]; kurz = [grasbueschel(70,.10,i+9,.011,.30) for i in range(3)]; DR = 1.05; ex, ey = -sin(DR), cos(DR); spur = lambda x,y: abs((x-.9)*ey-(y-6)*ex) < .72 and (x-.9)*ex+(y-6)*ey > -.6
    P = [(rnd.uniform(-11,12),1.2+25*rnd.random()**1.5,0,rnd.uniform(.8,1.3)) for _ in range(6200)]; saeen(hoch,[p for p in P if not spur(p[0],p[1])]); saeen(kurz,[(.9+ex*q+ey*w,6+ey*q-ex*w,0,1) for q,w in [(rnd.uniform(-.6,24),rnd.uniform(-.75,.75)) for _ in range(800)]])
    bl = [busch(q,3+i,60,.045) for i,q in enumerate(((.92,.90,.86),(.95,.62,.05),(.80,.10,.06)))]
    for _ in range(150):
        x,y = rnd.uniform(-9,10),rnd.uniform(4.5,24)
        if not spur(x,y): c,_z = kopie(bl[rnd.randrange(3)]); c.location = (x,y,.30); c.scale = (.30,)*3
    for i,(x,y,f,d) in enumerate(((-9,30,'putz0',.2),(0.5,33,'putz5',-.05),(9.5,29,'putz2',-.25),(-17,38,'putz3',.3),(18,37,'putz1',-.3))): landhaus(x,y,f,d)
    kirche(-3.5,52); B = [baum(11),baum(12),baum(17)]
    for i in range(46):
        x,y = rnd.uniform(-34,34),rnd.uniform(25,75)
        if min(math.hypot(x-a,y-b) for a,b in ((-9,30),(.5,33),(9.5,29),(-17,38),(18,37),(-3.5,52))) > 5.0: c,_z = kopie(B[i%3]); c.location = (x,y,H(x,y)-.1); g = rnd.uniform(1.2,2.1); c.scale = (g,g,g)
    for i in range(24): x = -13+i*1.12; quader((x,25.4,.5),(.10,.06,1.0),farbe('weiss'),None,.01); quader((x+.5,25.4,.65),(1.1,.04,.08),farbe('weiss'),None,.01)
    for q in B+bl: q.location = (0,300,-50)
    for q in hoch+kurz: q.location = (0,300,-50)
    g,Ra,_ = f4.maeher(True)
    for o in list(g.children): 
        if o.data and o.data.materials and o.data.materials[0].name.split('.')[0] in ('f1','f2','f3'): o.hide_render = True
    [strahlflamme(g,(x,.72,z),(0,1,.06),1.1,.13) for x,z in ((-.32,.62),(.32,.62),(-.32,.95),(.32,.95))]; GR = gelenk('Gespann',None,(.9,6.0,0)); GR.rotation_euler[2] = DR; g.parent = GR; g.location = (0,0,.16); g.rotation_euler = (-.10,.04,0); R = ruediger(1,.5); f4.fliegt(R,.4); R.w.parent = GR; R.w.rotation_euler = (1.22,.06,0); R.K.rotation_euler = (-1.0,0,-.35); R.w.location = (0,3.02,.84)
    for _ in range(420): a = rnd.random(); o = hoch[0]; q = quader((.9+ex*(5*a-.4)+rnd.gauss(0,.35+.9*a),6+ey*(5*a-.4)+rnd.gauss(0,.3),.35+1.9*a*rnd.random()+rnd.random()*.3),(.012,.10,.004),blattmat('halm',(.12,.27,.035)),None,0,(rnd.random()*6,rnd.random()*6,rnd.random()*6))
    k = Kam(28); k((-2.1,.2,1.9),(-.15,7.2,1.55),30)
def gurkenglas():
    """Folge 5: der Deckel sitzt."""
    himmel('himmel_tag.jpg',2.2,1.2); LI = sonne((0,0,0),7,(1,.80,.55),.012); LI.rotation_euler = Vector((.62,-.80,-.62)).to_track_quat('-Z','Y').to_euler(); ho = farbe('holz'); wa = foto('m_kueche','white_stucco',2.0,(.62,.80,.72),.3,1.0,.2); fl = foto('m_fl','rectangular_paving',2.4,(1,.92,.84),.4,1.6,.2,0,False,.6); quader((0,0,-.05),(10,9,.1),fl,None,0)
    for x,z,b,h in ((-3.45,2.4,3.1,4.8),(2.45,2.4,5.1,4.8),(-1.0,.65,1.8,1.3),(-1.0,4.15,1.8,1.3)): quader((x,3.2,z),(b,.25,h),wa,None,0)
    [quader((s*4.4,0,2.4),(.2,6.6,4.8),wa,None,0) for s in (-1,1)]; quader((0,0,4.85),(10,9,.1),farbe('weiss'),None,0)
    N = Netze(); N.q((-1,3.05,1.30),(2.1,.40,.09),'holz'); [N.q((-1+s*.92,3.08,2.4),(.12,.14,2.3),'creme') for s in (-1,1)]; [N.q((-1,3.08,z),(1.94,.17,.12),'creme') for z in (1.40,2.75,3.50)]; N.q((-1,3.08,2.4),(.08,.10,2.2),'creme'); N.q((-1,3.09,2.4),(1.8,.004,2.1),'glas')
    for i in range(6): x = -3.7+i*1.42; N.q((x,2.72,.55),(1.36,.75,1.1),'tuerkis'); N.q((x,2.33,.58),(1.18,.04,.92),'putz2'); N.k((x+.42,2.28,.86),.045,'gelb')
    N.q((0,2.70,1.14),(8.8,.88,.09),'holz'); [N.q((1.0+.31*i,3.06,1.36+.31*j),(.295,.03,.295),('weiss','creme','weiss','tuerkis')[(i*3+j*5)%4]) for i in range(11) for j in range(4)]; [N.q((2.5,2.92,z),(2.9,.36,.06),'holz') for z in (2.85,3.55)]
    rnd = random.Random(2)
    for z in (2.88,3.58):
        for i in range(9): h = rnd.uniform(.2,.42); N.z((1.25+i*.31,2.90,z+h/2),.11,h,('orange','weiss','gelb','tuerkis','rot','holz')[(i*5+int(z*3))%6],20); N.z((1.25+i*.31,2.90,z+h+.02),.115,.05,'holz',20)
    N.z((1.6,2.6,1.36),.22,.34,'rot',28); N.z((1.6,2.6,1.55),.235,.04,'metall',28); N.k((1.6,2.6,1.60),.04,'metall'); [N.z((2.5+.2*i,2.62,1.30),.085,.22,('gelb','orange','weiss')[i],20) for i in range(3)]; [N.q((3.0+.02*i,2.95,1.75),(.02,.3,.44),'holz') for i in range(3)]
    N.z((-1.55,2.9,1.45),.15,.24,'putz0',24,.19); N.z((-.45,2.9,1.45),.15,.24,'orange',24,.19); N.fertig(); [setattr(busch(q,3+i,700,.045),'location',(x,2.9,1.78)) for i,(q,x) in enumerate((((.85,.07,.05),-1.55),(None,-.45)))]
    quader((0,-.75,.86),(2.7,1.15,.09),ho,None,.03); [quader((x,-.75+d,.41),(.10,.10,.82),ho,None,.02) for x in (-1.2,1.2) for d in (-.45,.45)]; g,D,G_ = f5.glas(); g.scale = (.64,)*3; g.location = (0,-.80,.905)
    q = quader((.85,-.85,.915),(.42,.32,.012),foto('tuch','knitted_fleece',.5,(1,.35,.12),.6,4,.1),None,0); [quader((-.85+.08*i,-.75+.05*i,.93+.012*i),(.34,.03,.014),mat('chrom',(.5,.5,.52),.2),None,.005,(0,0,.4+i*.2)) for i in range(3)]
    R = ruediger(1,.8); p = principled(bpy.data.materials['haut']); p.inputs['Base Color'].default_value = (.90,.17,.09,1); R.ort(0,-.05,.02,0); f5.halte(R,1.32,.4,-.66); R.K.rotation_euler = (.16,0,.05); R.K.scale = (1.05,1.05,1.03); [setattr(q,'visible_glossy',False) for q in (flaeche((-1.8,-3.6,3.2),(0,-.3,1.4),210,1.6,(1,.90,.76)), flaeche((2.6,-2,2.4),(0,-.3,1.5),60,1.2,(.65,.82,1)), flaeche((1.5,1.2,4.6),(1.2,2.8,1.2),120,1.5,(1,.86,.66)))]; k = Kam(33,4); k((-.35,-4.6,1.72),(.0,0,1.62),33,0,0,0,(0,-.5,1.7))
def schirm(o, ort, f, s=1, karton=True, dreh=0):
    A = gelenk('Paket',None,ort); A.scale = (s,)*3; A.rotation_euler = (.05*sin(o),.07*cos(o*2),dreh); n = 16; v, F = [], [[],[]]
    for j in range(7): a = j/6*1.35; v += [(1.25*sin(a)*cos(i*2*pi/n),1.25*sin(a)*sin(i*2*pi/n),2.0+1.15*cos(a)-(.08 if j == 6 and i%2 else 0)) for i in range(n)]
    for j in range(6):
        for i in range(n): F[(i//2)%2].append((j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n))
    [netz(v,q,mat('seide'+c,FARBEN[c],.55),A) for q,c in zip(F,(f,'creme'))]; N = Netze(); [schlauch([(sx*.34,sy*.28,.5),(1.2*cos(a),1.2*sin(a),2.24)],.008,farbe('creme'),A) for sx,sy,a in ((-1,-1,1.25*pi),(1,-1,1.75*pi),(-1,1,.75*pi),(1,1,.25*pi))]
    if karton: pappe(A)
    return A
def pappe(A, s=1): m = foto('m_pappe','white_stucco',1.2,(.50,.30,.15),.3,1.0,.25); quader((0,0,.22),(.74,.60,.52),m,A,.02); quader((0,0,.22),(.12,.606,.526),mat('klebeband',(.70,.52,.28),.25),A,.02); quader((.20,-.303,.30),(.22,.006,.16),mat('papier',(.92,.90,.84),.8),A,0)
def pakete():
    """Folge 6: zehntausend Pakete kommen pünktlich."""
    strasse(); verkehr(()); passanten(leute(),GEHER)(.2,60); c = ('rot','orange','blau','gelb','tuerkis'); V_ = [schirm(i*1.7,(0,300,-60),c[i]) for i in range(5)]; rnd = random.Random(12)
    for i in range(230):
        y = 11.5+44*rnd.random()**1.1; x = rnd.uniform(-6.2,6.2)*(1+max(0,y-20)*.02); z = rnd.uniform(1.5,8+.42*(y-8)); 
        if y < 17 and abs(x-.4) < 2.3 and z > 4.5: continue
        o,_z = kopie(V_[i%5]); o.location = (x,y,z); s = rnd.uniform(.6,.95); o.scale = (s,)*3; o.rotation_euler = (rnd.uniform(-.12,.12),rnd.uniform(-.12,.12),rnd.uniform(0,6.3))
    A = schirm(2.0,(.45,9.7,6.9),'orange',1.0,False,.18); m = foto('m_pappe','white_stucco',1.2,(.50,.30,.15),.3,1.0,.25); [quader(l,g,m,A,.01) for l,g in (((0,-.60,0),(1.36,.04,1.0)),((0,.60,0),(1.36,.04,1.0)),((-.67,0,0),(.04,1.2,1.0)),((.67,0,0),(.04,1.2,1.0)),((0,0,-.48),(1.34,1.2,.04)))]; [quader(l,g,m,A,.01,r_) for l,g,r_ in (((0,-.82,.40),(1.34,.46,.03),(.55,0,0)),((-.90,0,.38),(.48,1.18,.03),(0,-.5,0)),((.90,0,.38),(.48,1.18,.03),(0,.5,0)))]; quader((0,-.625,0),(.16,.01,1.0),mat('klebeband',(.70,.52,.28),.25),A,0); schrift('OBEN',(-.36,-.634,-.10),.19,mat('tinte',AUBERGINE,.6),A); schrift('ZERBRECHLICH',(.0,-.640,-.34),.15,mat('rotdruck',(.6,.04,.03),.6),A)
    R = ruediger(2,.8); R.w.parent = A; R.w.location = (0,.02,-.92); R.w.scale = (.96,)*3; [setattr(o,'hide_render',True) for g in R.beine for o in g.children]; [a.setze(((a.s*.40,0,1.24),(a.s*.66,-.20,1.28),(a.s*.52,-.56,1.44))) for a in R.arme]; R.K.rotation_euler = (.12,0,-.10); k = Kam(28); k((-1.35,3.2,7.9),(.35,11,7.55),26)
M = {f.__name__: f for f in (muell,broetchen,birne,rasen,gurkenglas,pakete)}
def los():
    neu(); gpu = grafikkarte(); M[sys.argv[1]](); s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; c = s.cycles; c.device = 'GPU' if gpu else 'CPU'; h = int(sys.argv[3]) if len(sys.argv) > 3 else 1920; c.samples = int(sys.argv[4]) if len(sys.argv) > 4 else 64
    c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 16; c.sample_clamp_indirect = 6; r.resolution_x, r.resolution_y = h*9//16, h; r.image_settings.file_format = 'PNG'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = float(os.environ.get('RUEDI_EV','-.08')); r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('RUEDI_KERNE') or os.cpu_count()); t = time.time(); r.filepath = str(pathlib.Path(sys.argv[2]).resolve()); bpy.ops.render.render(write_still=True); print('BILD', sys.argv[1], round(time.time()-t,1))
if __name__ == '__main__': los()
