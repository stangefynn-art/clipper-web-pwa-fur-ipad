"""Folge 3: Rüdiger wechselt die Glühbirne. Aufruf wie folge_01.py."""
from szenen import *
def birne(e, s=1, an=0, name='birne'):
    """Glühbirne, Fassung oben, Kolben unten."""
    g = gelenk('Birne',e); g.scale = (s,)*3; m = leucht('glut_'+name,(1,.62,.22),an) if an else mat('birnenglas',(.75,.72,.62),.08); kugel((0,0,-.12),(.13,.13,.14),m,g); zylinder((0,0,.02),.065,.12,m,g); [ring((0,0,.08+i*.035),.06,.014,mat('chrom',(.5,.5,.52),.2),g) for i in range(4)]; return g
def flur(hell=.10, decke=True, birne_an=0):
    """Schmaler Hausflur, Blick nach +y."""
    welt((.30,.36,.60) if hell < .5 else (1,.9,.7),hell); w = mat('flurwand',(.72,.50,.30),.9); boden((.30,.14,.07),'dielen',14)
    quader((0,3.4,2.4),(5.4,.2,4.8),w,None,.01); [quader((s*2.7,-1,2.4),(.2,9,4.8),w,None,.01) for s in (-1,1)]; [quader((s*2.56,-1,.55),(.08,9,1.1),mat('taefer',(.36,.16,.08),.7),None,.01) for s in (-1,1)]; quader((0,3.27,.55),(5.2,.08,1.1),mat('taefer',(.36,.16,.08),.7),None,.01)
    quader((-1.2,3.26,1.35),(1.35,.12,2.7),mat('rahmen',(.85,.80,.70),.6),None,.03); quader((-1.2,3.20,1.32),(1.1,.10,2.5),mat('tuer',PETROL,.4),None,.03); kugel((-.8,3.1,1.3),.06,mat('knopf',ORANGE,.22)); quader((0,-.6,.02),(1.5,5.5,.03),mat('laeufer',(.45,.06,.05),1),None,.01)
    for x,z,b,h in ((1.0,2.2,.9,.7),(1.9,2.7,.5,.6)): quader((x,3.26,z),(b,.06,h),mat('rahmenholz',(.30,.12,.05),.6),None,.02); quader((x,3.22,z),(b-.14,.04,h-.14),mat('bild%s'%x,(.25,.45,.50),.7),None,0)
    if decke: quader((0,-1,4.85),(5.6,9,.1),mat('decke',(.70,.62,.52),.9),None,0); zylinder((0,0,4.55),.012,.6,mat('griff',(.05,.05,.06),.3)); b = birne(None,1.3,birne_an); b.location = (0,0,4.12)
    flaeche((-1.6,-4.6,3.0),(0,0,1.4),70 if hell < .5 else 160,1.6,(.55,.68,1) if hell < .5 else (1,.85,.6)); flaeche((2.2,1.5,3.2),(0,0,1.6),35,1,(1,.62,.35))
def leiter_weg():
    flur(); R = ruediger(0,.15); R.ort(-.75,1.9,.03,.35); m = mat('umriss',(.86,.70,.48),.9); L = gelenk('Umriss',None,(1.25,3.0,0)); [quader((s*.32,0,1.9),(.11,.03,2.9),m,L,.01) for s in (-1,1)]; [quader((0,0,.75+i*.42),(.64,.03,.09),m,L,.01) for i in range(6)]
    [zylinder((1.25+s*.32,2.85,3.45),.03,.35,mat('chrom',(.5,.5,.52),.2),None,(pi/2,0,0)) for s in (-1,1)]; quader((1.25,2.9,1.9),(1.0,.02,.34),mat('papier',(.95,.87,.68),.9),None,.01); schrift('BIN GLEICH\nZURÜCK',(1.25,2.885,1.9),.13,mat('tinte',AUBERGINE,.6)); flaeche((1.2,-.6,3.6),(1.25,3,1.9),60,.7,(1,.8,.55)); k = Kam(36)
    def u(t): R.steh(); R.K.rotation_euler = (-.05,0,.55*e(t,.4,.7)+.10*e(t,1.7,1.9)); k((.1+.35*e(t,0,3),-3.4+.5*e(t,0,3),1.7), (.25,3,1.78), 34, 0, 0, t)
    return u
def moebelturm():
    welt((.30,.36,.60),.35); boden((.30,.14,.07),'dielen',14); w = mat('flurwand',(.72,.50,.30),.9); quader((0,3.4,8),(9,.2,16),w,None,.01); flaeche((-3,-6,7),(0,0,5),900,3,(1,.82,.60)); flaeche((3,-5,1.5),(0,0,3),160,2,(.55,.68,1)); S = []; h = mat('rahmenholz',(.30,.12,.05),.6); d = mat('klavier',(.02,.02,.025),.12); c = mat('wanne',(.88,.86,.82),.2)
    def st(z): g = gelenk('Teil',None,(0,0,z)); S.append(g); return g
    g = st(0); quader((0,0,.55),(1.0,.9,.12),h,g,.03); quader((0,.40,1.05),(1.0,.12,1.0),h,g,.03); [quader((x,y,.26),(.1,.1,.52),h,g,.01) for x in (-.42,.42) for y in (-.36,.36)]
    g = st(.62); quader((0,0,.62),(1.5,.8,1.24),mat('kommode',PETROL,.5),g,.04); [quader((0,-.41,.25+i*.37),(1.3,.04,.30),mat('schub',(.05,.38,.42),.5),g,.02) for i in range(3)]; [kugel((s*.35,-.46,.25+i*.37),.045,mat('knopf',ORANGE,.22),g) for i in range(3) for s in (-1,1)]
    g = st(1.88); halb((0,0,.62),(1.05,.62,-.60),c,g,0); kugel((0,0,.62),(1.02,.60,.06),c,g); [kugel((s*.55,-.25,.06),.09,mat('messing',(.75,.45,.10),.25),g) for s in (-1,1)]; ente = kugel((.35,-.1,.78),(.16,.12,.12),mat('ente',(.95,.72,.05),.4),g); kugel((.24,-.16,.93),.09,mat('ente',(.95,.72,.05),.4),g)
    g = st(2.56); quader((0,0,.75),(1.7,.70,1.5),d,g,.05); quader((0,-.46,.62),(1.6,.40,.12),d,g,.02); quader((0,-.50,.70),(1.45,.28,.05),mat('tasten',(.92,.90,.85),.3),g,.005); [quader((-.62+i*.14,-.44,.735),(.06,.17,.05),d,g,.004) for i in range(10) if i%7 not in (2,6)]; quader((.4,-.36,1.1),(.5,.02,.34),mat('papier',(.95,.87,.68),.9),g,.005)
    R = ruediger(1,.4); V = taube((0,0,0),.4); k = Kam(32)
    def u(t):
        for i,g in enumerate(S): g.location.x = .06*(i+1)*sin(t*3.2+i*.5); g.rotation_euler[1] = .028*(i+1)*sin(t*3.2+i*.5+.4)
        x = S[3].location.x+.12*sin(t*3.2+2); R.ort(x,0,4.06,.05); R.steh(); R.w.rotation_euler[1] = -.10*sin(t*3.2+1.4); R.arme[1].setze(((.40,0,1.24),(.62,-.05,1.60),(.45,-.05,2.05))); R.arme[0].setze(((-.40,0,1.24),(-.72,-.05,1.25),(-1.0,-.05,1.3+.12*sin(t*3.2)))); R.K.rotation_euler = (-.30*e(t,1.6,2.2),0,0); V.location = (S[3].location.x-.62,-.05,4.07); q = e(t,.3,2.6); k(mix((.5,-7.4,1.1),(-.5,-7.8,4.4),q), mix((0,0,1.3),(.05,0,4.7),q), 30, .05*sin(t*1.6), .01, t)
    return u
def dachluke():
    nacht(.9); flaeche((-4,-7,7),(0,0,2),800,3,(1,.80,.55)); flaeche((3,3,4),(0,0,1.5),200,1.5,(.5,.65,1)); d = mat('ziegel',(.36,.06,.045),.8); D = gelenk('Dach'); D.rotation_euler = (.62,0,0); random.seed(3); T_ = []
    for j in range(-6,8):
        for i in range(-9,10):
            x, y = (i+.5*(j%2))*.46, j*.42
            if abs(j) > 5 and abs(i) > 7: continue
            if x*x+(y-.1)**2 < .62: T_.append((x,y)); continue
            quader((x,y,.03*(i%2)),(.44,.52,.07),d,D,.02,(-.10,0,0))
    Tr = [(quader((x*.7,y*.6,.2+y*.4),(.42,.42,.07),d,None,.02),.42,(x*.8,-.6+y*.3,.8)) for x,y in T_]; f = truemmer(Tr,4,3); R = ruediger(1,.5); V = taube((1.25,-.25,.0),.9); St = staub(16,(.45,.30,.24)); [haus(-9+6*i,16,(.20,.16,.24),4,2.5) for i in range(4)]; k = Kam(36)
    def u(t):
        q = raus(t,.40,.55); R.ort(0,.1,-2.35+1.30*q,0); R.steh(); R.K.rotation_euler = (0,0,.75*e(t,1.2,1.4)-.35*e(t,2.2,2.5)); f(t); V.location = (1.25,-.35,-.10+.35*max(0,sin((t-.42)*9))*(.42<t<.77)); V.rotation_euler[2] = .3-1.3*e(t,1.3,1.35)
        for o,ph,u_,s in St: p = max(0,min(1,(t-.42)/1.1)); o.location = (u_*(.5+p*1.2),-.4,.1+ph*1.2*p); o.scale = (max(.001,s*1.1*(1-p)*(t>.42)),)*3
        k((-.5+.6*e(t,0,3.3),-5.4+.7*e(t,.5,3),1.0), (.15,0,.62), 36, 0, stoss(t,.42,.14), t)
    return u
def leuchtturm(x, y, s=1, licht=6):
    e = gelenk('Turm',None,(x,y,0)); e.scale = (s,)*3; [zylinder((0,0,.9+i*1.5),.95-.08*i,1.5,mat('lt%d'%(i%2),(ORANGE,CREME)[i%2],.7),e) for i in range(5)]; zylinder((0,0,7.75),.95,.18,mat('griff',(.05,.05,.06),.3),e); zylinder((0,0,8.35),.48,1.1,leucht('ltlicht',(1,.78,.40),licht) if licht else mat('glas',(.03,.09,.14),.08),e); bpy.ops.mesh.primitive_cone_add(radius1=.72,depth=.7,location=(0,0,9.2)); fertig(bpy.context.object,mat('dach',(.30,.055,.05),.8),e); return e
def strahl(e, ort, l=40, r=3.0, name='strahl', st=.35):
    """Lichtkegel als halb durchsichtige Fläche, zeigt nach +x."""
    if name in bpy.data.materials: m = bpy.data.materials[name]
    else:
        m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); a, b, x, o = n.nodes.new('ShaderNodeEmission'), n.nodes.new('ShaderNodeBsdfTransparent'), n.nodes.new('ShaderNodeMixShader'), n.nodes.new('ShaderNodeOutputMaterial'); a.inputs[0].default_value = (1,.82,.48,1); a.inputs[1].default_value = 1.5; x.inputs[0].default_value = st; n.links.new(b.outputs[0],x.inputs[1]); n.links.new(a.outputs[0],x.inputs[2]); n.links.new(x.outputs[0],o.inputs[0])
    g = gelenk('Strahl',e,ort); N = 16; netz([(0,.15*cos(2*pi*i/N),.15*sin(2*pi*i/N)) for i in range(N)]+[(l,r*cos(2*pi*i/N),r*sin(2*pi*i/N)) for i in range(N)],[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)],m,g); return g
def laterne(x, y, h=3.6, an=5):
    g = mat('griff',(.05,.05,.06),.3); zylinder((x,y,h/2),.055,h,g); zylinder((x,y,.15),.13,.3,g); kugel((x,y,h+.12),(.22,.22,.24),leucht('laternenlicht',(1,.72,.35),an)); zylinder((x,y,h+.36),.24,.06,g); flaeche((x,y-.1,h),(x,y-.1,0),90,.4,(1,.68,.32))
def ausblick():
    nacht(.8); boden((.05,.08,.06),'nachtwiese'); netz([(-80,34,.02),(80,34,.02),(80,140,.02),(-80,140,.02)],[(0,1,2,3)],mat('nachtmeer',(.02,.05,.11),.15)); quader((0,0,.03),(20,3,.08),mat('gehweg',(.42,.36,.32),.9),None,.02); laterne(1.25,.5); LT = leuchtturm(-.9,38,1.05); S1 = strahl(LT,(0,0,8.35),50,4); R = ruediger(1,.45); flaeche((-2,-4,3),(0,0,1.5),110,1.5,(.6,.72,1)); k = Kam(33)
    def u(t): S1.rotation_euler[2] = t*2.1-2.6; q = e(t,1.3,1.7); R.ort(-.15,.35,.07,1.0+1.5*q); R.steh(); R.K.rotation_euler = (-.42*(1-q),0,.45*(1-q)+.2*q); z = e(t,1.3,3.2); k(mix((-.7,-5.0,1.6),(.7,-5.6,2.2),z), mix((.4,.5,2.3),(-.1,8,2.7),z), 32, 0, 0, t)
    return u
def waerter():
    welt((.12,.17,.34),.7); boden((.12,.13,.16),'steinboden',12); N = 26; netz([(3.2*cos(pi*i/N),3.2*sin(pi*i/N)-.3,z) for z in (0,5) for i in range(N+1)],[(i,i+1,N+2+i,N+1+i) for i in range(N)],mat('turmwand',(.62,.58,.52),.9)); g = mat('griff',(.05,.05,.06),.3); zylinder((-.95,1.2,.5),.42,1.0,g); zylinder((-.95,1.2,1.08),.55,.12,mat('messing',(.75,.45,.10),.25)); schlauch([(-.95,1.2,1.1),(-.7,1.0,1.5),(-.5,.8,1.25)],.025,mat('knopf',ORANGE,.22))
    W = statist((.05,.10,.20),(.82,.82,.80),haarform='muetze',dick=1.1); [kugel((x,-.33+abs(x)*.25,-.27),(.13,.13,.13),mat('bart',(.82,.82,.80),.8),W.K) for x in (-.22,-.08,.08,.22)]; zylinder((1.75,2.05,1.55),.09,.05,mat('papier',(.95,.87,.68),.9),None,(pi/2,0,0)); flaeche((-2.4,-2.4,3.6),(0,1,1),130,1.2,(.6,.72,1)); flaeche((2.2,-1.5,2.2),(.5,1,1.2),40,.6,(1,.7,.4)); k = Kam(34)
    def u(t): W.ort(-.3+.35*t,1.75-.02*t,0,2.7); W.steh() ; p = sin(t*7); W.arme[0].setze(((-.38,0,1.16),(-.55,-.35,1.35+.15*p),(-.35+.1*p,-.72,1.55+.3*p))); W.arme[1].setze(((.38,0,1.16),(.55,-.35,1.25-.15*p),(.35+.1*p,-.72,1.35-.3*p))); W.K.rotation_euler = (0,0,-.3+.9*e(t,2.0,2.2)-.9*e(t,3.0,3.2)); k((.5,-5.0+.35*t*.5,1.7), (.15,1,1.45), 34, 0, 0, t)
    return u
def grosslampe(e, s=1, an=7):
    g = gelenk('Grosslampe',e); g.scale = (s,)*3; c = mat('messing',(.75,.45,.10),.25); kugel((0,0,0),(.92,.92,.95),leucht('grosslicht%s'%an,(1,.74,.34),an),g); [ring((0,0,z),.90-abs(z)*.35,.035,c,g) for z in (-.55,0,.55)]; zylinder((0,0,1.02),.42,.34,c,g); [ring((0,0,1.2+i*.10),.30,.045,mat('chrom',(.5,.5,.52),.2),g) for i in range(4)]; return g
def fernlicht():
    nacht(.8); boden((.05,.05,.07),'nachtasphalt'); W = stadt_nacht(); R = ruediger(1,.6); G = grosslampe(None,.95,5); flaeche((-2,-5,2),(0,0,1.2),150,2,(1,.72,.40)); L = bpy.data.lights.new('Lampe','POINT'); L.energy = 900; L.color = (1,.72,.38); L.shadow_soft_size = .8; Lo = bpy.data.objects.new('Lampe',L); bpy.context.scene.collection.objects.link(Lo); k = Kam(29)
    def u(t): W.location.x = -10*t; R.ort(0,0,.02,1.15); R.trab(t,4.8,.20,False); z = R.w.location.z; [a.setze(((a.s*.40,0,1.24),(a.s*.72,.05,1.70),(a.s*.58,.05,2.25))) for a in R.arme]; G.location = (.18,0,z+3.35+.05*sin(t*20)); G.rotation_euler = (.1*sin(t*6),.12*sin(t*9),t); Lo.location = (.2,-.3,z+3.3); k((-.6+1.0*e(t,0,3),-8.6,1.6), (.15,0,2.25), 29, .08+.03*sin(t*2), .018, t)
    return u
def stadt_nacht():
    W = gelenk('Stadt'); random.seed(12); x = -12
    fs = [(.20,.13,.20),(.10,.16,.24),(.24,.17,.16)]
    for i in range(14):
        b = random.uniform(3,4.4); h = random.uniform(3.5,8); quader((x+b/2,8,h/2),(b,3,h),mat('nh%d'%(i%3),fs[i%3],.85),W,.06); v, f = [], []
        for a in range(int(b/.8)):
            for z in range(1,int(h/.95)):
                if random.random() < .45: cx = x+(a+.5)*.8+.15; q = len(v); v += [(cx-.2,6.47,z*.95-.25),(cx+.2,6.47,z*.95-.25),(cx+.2,6.47,z*.95+.25),(cx-.2,6.47,z*.95+.25)]; f.append((q,q+1,q+2,q+3))
        if f: netz(v,f,leucht('nachtfenster',(1,.60,.22),1.6),W)
        x += b+.3
    [quader((-12+j*3,-2.0,.012),(1.5,.14,.01),mat('strich',(.85,.80,.68),.7),W,0) for j in range(20)]; return W
def eindrehen(schwach=False):
    def bau():
        flur(.18,False); quader((0,-1,4.85),(5.6,9,.1),mat('decke',(.70,.62,.52),.9),None,0); m = mat('birnenglas',(.75,.72,.62),.08); G = grosslampe(None,1.0,.55 if schwach else .12); G.location = (0,.2,3.05); zylinder((0,.2,4.62),.16,.34,mat('fassung',(.88,.86,.82),.4)); R = ruediger(1 if not schwach else 1,.6); flaeche((1.8,-3.6,2.0),(0,0,2),80,1,(1,.78,.5)); V = taube((-1.7,1.6,.03),-.6); random.seed(2); P = [(quader((0,0,0),(.12,.10,.04),mat('decke',(.70,.62,.52),.9),None,.01),random.uniform(-.7,.7),random.random()) for _ in range(9)]; k = Kam(30)
        def u(t):
            if schwach: R.ort(-.75,.1,.03,.5); R.steh(); R.arme[0].setze(STEH_L); R.K.rotation_euler = (-.35+.35*e(t,1.2,1.5),0,-.25*(1-e(t,1.2,1.5))); G.scale = (1,1,1); G.rotation_euler = (0,.03*sin(t*2),0); k((.3,-5.6+.3*t,1.6), (0,0,2.25), 30, 0, 0, t); [setattr(o,'location',(9,9,-3)) for o,_,_ in P]; return
            R.ort(0,-.1,.62+.03*sin(t*9),0); R.steh(); w = .8*sin(t*8); [a.setze(((a.s*.40,0,1.24),(a.s*.85,-.05,1.35),(a.s*.80,-.05-.12*a.s*sin(t*8),1.75))) for a in R.arme]; R.w.rotation_euler[2] = .15*sin(t*8); G.rotation_euler = (0,.03*sin(t*16),t*5); G.location.z = 3.12+.05*sin(t*8); R.K.rotation_euler = (-.12,0,0)
            for o,x,ph in P: q = (ph+t*.9)%1; o.location = (x,-.2,4.7-4.6*q*q); o.rotation_euler = (t*5+ph,ph*7,t*4)
            k((-.5+.3*t,-6.3,1.7), (0,0,2.35), 30, .04*sin(t*4), .02, t)
        hocker = quader((0,-.1,.31),(1.0,.8,.62),mat('rahmenholz',(.30,.12,.05),.6),None,.04) if not schwach else None
        return u
    return bau
def blitz(seed, m):
    random.seed(seed); p = [(0,0,0)]
    for i in range(6): p.append((p[-1][0]+random.uniform(-.35,.35),0,p[-1][2]+.42))
    v, f = [], []
    for i,(x,y,z) in enumerate(p): b = .06*(1-i/7)+.012; v += [(x-b,0,z),(x+b,0,z)]
    return netz(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(p)-1)],m)
def laufrad():
    welt((.10,.14,.24),.8); boden((.13,.14,.17),'hallenboden'); flaeche((-3,-7,5),(0,0,2),700,3,(1,.78,.50)); flaeche((4,2,6),(0,0,2),400,2,(.4,.65,1)); [quader((0,7,z),(24,.3,.25),mat('griff',(.05,.05,.06),.3),None,0) for z in (2,5,8)]; [zylinder((x,5.6,2.6),1.0,5.2,mat('kessel',(.30,.33,.38),.35)) for x in (-6,-3.4,3.4,6)]; [ring((x,5.6,z),1.02,.07,mat('knopf',ORANGE,.22),None) for x in (-6,-3.4,3.4,6) for z in (1.2,4)]
    A = gelenk('Rad',None,(0,0,2.35)); c = mat('chrom',(.5,.5,.52),.2); r = 2.15; [ring((0,y,0),r,.09,mat('knopf',ORANGE,.22),A,(pi/2,0,0)) for y in (-.55,.55)]; [zylinder((r*cos(a),0,r*sin(a)),.045,1.1,c,A,(pi/2,0,0)) for a in [i*2*pi/30 for i in range(30)]]; [schlauch([(-r*cos(a),.6,-r*sin(a)),(0,.62,0),(r*cos(a),.6,r*sin(a))],.045,c,A) for a in (0,pi/3,2*pi/3)]; [schlauch([(s*1.7,.75,0),(0,.75,2.35)],.09,mat('griff',(.05,.05,.06),.3)) for s in (-1,1)]
    R = ruediger(2,.9); bl = [blitz(i,leucht('blitz',(.55,.80,1),9)) for i in range(6)]; B = [kugel((x,-.2,4.75),.12,leucht('anz%d'%i,(1,.55,.10),4)) for i,x in enumerate((-1.6,-.8,0,.8,1.6))]; quader((0,.1,4.75),(4.2,.3,.5),mat('griff',(.05,.05,.06),.3),None,.05); k = Kam(29)
    def u(t):
        n = 2+6*min(1,t/2); A.rotation_euler[1] = 3.4*t+1.1*t*t; R.ort(.0,-.05,.29,pi/2); R.trab(t,4+t*.9,.22); R.strähne.rotation_euler = (0,.4*sin(t*33),0)
        for i,o in enumerate(bl): an = (int(t*13)+i*2)%5 < 1+min(2,int(t*1.2)); o.location = ((-1)**i*(2.35+.35*(i//2)),-.1,.3+.9*(i%3)); o.rotation_euler = (0,(-1)**i*(.35+.25*(i%3)),0); o.scale = (1.3,1,1.1) if an else (.001,)*3
        for i,o in enumerate(B): o.scale = (.12,)*3 if t > .35*i+.2 else (.045,)*3
        k((-.7+1.4*e(t,0,3.6),-8.8+.6*t*.4,1.9), (0,0,2.45), 29, .05*sin(t*2.4), .012+.008*t, t)
    return u
DE = [(-1.48, 4.85),(-0.37, 4.56),(-0.3, 4.21),(0.52, 4.04),(0.3, 3.63),(1.18, 3.86),(2.22, 4.39),(2.81, 3.51),(2.96, 2.81),(2.74, 2.28),(3.18, 1.75),(3.11, 1.05),(3.4, 0.47),(3.26, -0.0),(2.29, -0.35),(1.33, -0.76),(1.55, -1.29),(2.52, -2.46),(1.78, -3.16),(1.92, -3.86),(0.81, -4.04),(-0.07, -4.15),(-0.59, -3.92),(-2.07, -3.86),(-2.0, -2.93),(-1.63, -2.22),(-2.74, -1.99),(-3.11, -1.05),(-3.26, -0.0),(-3.11, 0.82),(-2.52, 1.64),(-2.44, 2.92),(-1.41, 3.16),(-1.11, 3.63)]  # grob gezeichneter Umriss
def innen(x, y, P=DE):
    a = False
    for (x1,y1),(x2,y2) in zip(P,P[1:]+P[:1]):
        if (y1>y) != (y2>y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: a = not a
    return a
def landkarte():
    welt((.10,.16,.34),1.2,(.02,.04,.10)); flaeche((-5,-9,10),(0,0,0),1800,4,(.55,.68,1)); netz([(-30,-30,-.35),(30,-30,-.35),(30,30,-.35),(-30,30,-.35)],[(0,1,2,3)],mat('nachtmeer',(.02,.05,.11),.15)); n = len(DE); netz([(x,y,0) for x,y in DE]+[(x*1.02,y*1.02,-.35) for x,y in DE],[tuple(range(n-1,-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat('nachtland',(.16,.34,.26),.9)).data.shade_flat(); random.seed(5); G = []; m = leucht('stadtlicht',(1,.62,.22),7)
    for i in range(7):
        v, f = [], []
        for _ in range(70):
            x, y = random.uniform(-3,3.2), random.uniform(-3.9+i*1.3,-2.6+i*1.3)
            if not innen(x,y): continue
            s = random.choice((.025,.035,.055)); q = len(v); v += [(x-s,y-s,.02),(x+s,y-s,.02),(x+s,y+s,.02),(x-s,y+s,.02)]; f.append((q,q+1,q+2,q+3))
        if f: G.append((netz(v,f,m),i))
    S1 = strahl(None,(-.9,4.3,.02),9,.9,'strahl_hell',.75); S1.rotation_euler = (0,-pi/2+.12,0); hell = kugel((-.9,4.3,.04),.10,leucht('grosslicht7',(1,.74,.34),12)); k = Kam(34)
    def u(t):
        for o,i in G: z = .55+.10*i; o.scale = (1,1,1) if t < z or (z+.08<t<z+.14) else (.0001,)*3
        a = raus(t,1.5,1.62); S1.scale = (max(.001,a),1,1) if a else (.001,)*3; hell.scale = (.10*a+.001,)*3; k((.4*sin(t*.6),-8.2+.8*e(t,0,3.6),10.4), (0,.45,0), 30, 0, stoss(t,1.52,.06), t)
    return u
def schiff():
    """Fährenbug, zeigt nach -y."""
    g = gelenk('Faehre'); w = mat('schiffweiss',(.86,.86,.84),.45); r = mat('schiffrot',(.55,.05,.03),.5); P = [(-2.4,6),(-2.4,1.2),(-1.5,-.5),(0,-1.2),(1.5,-.5),(2.4,1.2),(2.4,6)]
    for a,b,z0,z1,m in ((.80,.86,0,1.1,r),(.86,1.05,1.1,4.3,w)): n = len(P); netz([(x*a,y*a+(1-a),z0) for x,y in P]+[(x*b,y*b+(1-b),z1) for x,y in P],[(i,i+1,n+i+1,n+i) for i in range(n-1)]+[tuple(range(n,2*n))],m,g).data.shade_flat()
    quader((0,3.4,5.1),(3.6,3.0,1.6),w,g,.08); quader((0,1.86,5.35),(3.2,.08,.6),leucht('bruecke',(1,.72,.38),2.5),g,.01); zylinder((0,4.0,6.6),.45,1.4,mat('knopf',ORANGE,.22),g); [ring((x,.05+abs(x)*.55-.95,3.2),.20,.05,mat('messing',(.75,.45,.10),.25),g,(pi/2,0,0)) for x in (-1.3,1.3)]; schrift('MS ZU WEIT',(0,-1.40,3.45),.42,mat('tinte',AUBERGINE,.6),g,(pi/2-.05,0,0)); return g
def anleger():
    vorgarten(); nacht(.7); flaeche((-2.2,5.6,3.2),(.4,-1,1),700,.8,(1,.76,.36)); flaeche((-3,-5,4),(0,0,1.5),170,2,(.6,.72,1)); S = schiff(); S.scale = (.78,)*3; R = ruediger(2,.8); St = staub(20,(.80,.88,.95)); V = taube((-1.0,-.6,.05),.4); M = statist((.05,.10,.20),(.10,.05,.03),haarform='muetze'); M.w.scale = (.55,)*3; k = Kam(30)
    def u(t):
        q = raus(t,.1,1.3); y = 9*(1-q)+.9; S.location = (2.0,y,-.05+.06*sin(t*3)); S.rotation_euler = (0,.02*sin(t*2.4),-.12); M.w.location = (2.0,y+.35,3.35+.06*sin(t*3)); M.w.rotation_euler[2] = .3; M.arme[0].setze(((-.36,0,1.16),(-.7,-.05,1.45),(-.62+.18*sin(t*9),-.1,1.95))); R.ort(-.95,-.35,.04,.25); R.steh(); R.K.rotation_euler = (-.15*e(t,1.0,1.3),0,.6*e(t,1.0,1.3)-.6*e(t,2.5,2.7)); V.rotation_euler[2] = .4+1.0*e(t,1.1,1.15)
        for o,ph,u_,s in St: p = (ph+t*1.2)%1; o.location = (2.0+u_*2.2,y-1.1-.7*p,.1+.9*p*(1-p)*2); o.scale = (max(.001,s*sin(p*pi)*(1-e(t,1.2,2.2))),)*3
        k((.1,-8.0+.5*e(t,1,3.4),1.6), (.45,0,1.95), 30, .03*sin(t*2), stoss(t,1.25,.10), t)
    return u
def hell():
    flur(1.3,False); G = grosslampe(None,.95,9); G.location = (0,1.9,3.5); quader((0,-1,4.85),(5.6,9,.1),mat('decke',(.70,.62,.52),.9),None,0); flaeche((0,1.4,3.6),(0,-1,1.4),260,1.2,(1,.80,.45)); R = ruediger(2,.9); R.ort(-.75,.2,.03,.15); Gi = gisela(True); k = Kam(34)
    def u(t): q = min(1,t/1.0); Gi.ort(1.9-1.05*q,.05,.03,-.55*(1-e(t,1.0,1.2))); Gi.trab(t,2.6,.05) if q < 1 else Gi.steh(); Gi.K.rotation_euler = (-.22*(e(t,1.3,1.5)-e(t,2.0,2.2)),0,.5*e(t,2.0,2.2)); R.steh(); R.K.rotation_euler = (0,0,.45*e(t,.9,1.1)); k((.05,-5.9+.3*t*.6,1.6), (.05,0,1.62), 34, 0, 0, t)
    return u
def schalter():
    flur(.9,False); quader((0,-1,1.6),(5,.1,3.4),mat('flurwand',(.72,.50,.30),.9),None,.0); quader((0,-1.08,1.6),(.62,.06,.62),mat('rahmen',(.85,.80,.70),.6),None,.05); S = gelenk('Wippe',None,(0,-1.13,1.6)); quader((0,0,0),(.40,.07,.42),mat('weiss2',(.93,.92,.88),.3),S,.03); schrift('AUS',(0,-1.12,1.24),.075,mat('tinte',AUBERGINE,.6)); an = schrift('EIN',(0,-1.12,1.95),.075,mat('tinte',AUBERGINE,.6)); f = mat('haut_g',(.88,.56,.42),.42,sss=.1); A = Arm(((1.6,-2.2,1.1),(1.0,-1.9,1.3),(.5,-1.6,1.45)),mat('kittel',AUBERGINE,.8),mat('kittel',AUBERGINE,.8),f,None,1); F = schlauch([(0,0,0),(-.05,.1,.03),(-.10,.2,.05)],.045,f); flaeche((-1.5,-3.5,3),(0,-1,1.6),60,.8,(1,.85,.6)); k = Kam(50,2.8)
    def u(t):
        d = raus(t,.55,.75)-e(t,1.35,1.8); S.rotation_euler = (.16-.32*(t>.74),0,0); y = -1.75+.40*d; A.setze(((1.7,-2.6,.9),(1.15,-2.2,1.25),(.38,y,1.58))); h = A.ende; F.location = (h.x-.03,h.y+.03,h.z+.02); k((-.15+.1*t,-3.5+.25*t*.5,1.68), (0,-1.1,1.6), 46, 0, stoss(t,.74,.03), t, (0,-1.13,1.6))
    return u
abend = lambda: flur(.35)
SCHNITTE = plan([('01',7,auftrag('LICHT IM\nFLUR!\n20:00',.29,None,abend,7)),('02',7,leiter_weg),('K1',2,ritual(1,.95)),('03',3,zoom(1,abend)),('04',8,moebelturm),('05',7,dachluke),('06',8,ausblick),('07',8,waerter),('08',6,fernlicht),('09',7,eindrehen()),('10',5,eindrehen(True)),('K2',2,ritual(2,.95)),('11',3,zoom(2,abend)),('12',8,laufrad),('13',8,landkarte),('14',8,anleger),('15',6,hell),('16',7,schalter),('17',16,schluss('RASEN!\n12:00',.34,16))])
ORT = {'01':'FLUR','02':'FLUR','04':'FLUR','05':'DACH','06':'STRASSE','07':'LEUCHTTURM','08':'INNENSTADT','09':'FLUR','10':'FLUR','12':'KRAFTWERK','13':'DEUTSCHLAND','14':'VORGARTEN','15':'FLUR','16':'FLUR','17':'VORGARTEN'}
if __name__ == '__main__': haupt(SCHNITTE)
