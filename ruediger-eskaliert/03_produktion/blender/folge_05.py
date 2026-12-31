"""Folge 5: Rüdiger öffnet ein Gurkenglas. Aufruf wie folge_01.py."""
from szenen import *
from folge_02 import sofa
def durchsichtig(name, farbe, deckung):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); a, b, x, o = n.nodes.new('ShaderNodeBsdfPrincipled'), n.nodes.new('ShaderNodeBsdfTransparent'), n.nodes.new('ShaderNodeMixShader'), n.nodes.new('ShaderNodeOutputMaterial'); a.inputs['Base Color'].default_value = (*farbe,1); a.inputs['Roughness'].default_value = .08; x.inputs[0].default_value = deckung; n.links.new(b.outputs[0],x.inputs[1]); n.links.new(a.outputs[0],x.inputs[2]); n.links.new(x.outputs[0],o.inputs[0]); return m
def glas(e=None, text='GURKEN', rot=False):
    """Einmachglas, 1 Einheit hoch, Boden bei z=0. .deckel ist ein eigenes Gelenk."""
    g = gelenk('Glas',e); zylinder((0,0,.42),.36,.84,durchsichtig('glasrot' if rot else 'glasgruen',(.40,.02,.10) if rot else (.45,.62,.22),.32),g,bevel=.07); random.seed(4); m = mat('bete' if rot else 'gurke',(.30,.01,.06) if rot else (.13,.26,.03),.5)
    G = [kugel((.19*cos(a),.19*sin(a),.40+random.uniform(-.05,.05)),(.16,.16,.15) if rot else (.075,.075,.30),m,g) for a in [i*pi/3.5 for i in range(7)]]
    D = gelenk('Deckel',g,(0,0,.90)); zylinder((0,0,0),.37,.15,mat('deckel',ORANGE,.25),D,bevel=.03); [quader((.372*cos(a),.372*sin(a),0),(.02,.03,.12),mat('deckelrille',(.75,.25,.04),.3),D,0,(0,0,a)) for a in [i*pi/12 for i in range(24)]]
    n = 10; v = [(.367*sin(a),-.367*cos(a),z) for z in (.26,.58) for a in [(-.75+1.5*i/n) for i in range(n+1)]]; netz(v,[(i,i+1,n+2+i,n+1+i) for i in range(n)],mat('papier',(.95,.87,.68),.9),g); schrift(text,(0,-.385,.42),.155,mat('tinte',AUBERGINE,.6),g); return g, D, G
def kueche(hell=1):
    welt((1,.86,.68),.75*hell); boden((.55,.42,.30),'fliesen',16); w = mat('kuechenwand',(.42,.62,.58),.9); quader((0,3.2,2.4),(9,.2,4.8),w,None,.01); [quader((x,2.8,.55),(1.35,.7,1.1),mat('schrank',(.86,.78,.64),.6),None,.03) for x in (-2.8,-1.4,0,1.4,2.8)]; quader((0,2.75,1.14),(7.2,.85,.08),mat('rahmenholz',(.30,.12,.05),.6),None,.02); [kugel((x+.45,2.42,.75),.05,mat('knopf',ORANGE,.22)) for x in (-2.8,-1.4,0,1.4,2.8)]; [quader((x,2.95,3.0),(1.35,.45,1.0),mat('schrank',(.86,.78,.64),.6),None,.03) for x in (-2.8,2.8,1.4)]
    quader((-.75,3.08,2.7),(1.6,.10,1.5),mat('rahmen',(.85,.80,.70),.6),None,.03); quader((-.75,3.02,2.7),(1.4,.08,1.3),leucht('fensterwarm',(1,.72,.40),1.2),None,.01); [zylinder((-2.4+i*.35,2.6,1.32),.11,.28,mat('dose%d'%(i%2),(PETROL,OCKER)[i%2],.5)) for i in range(4)]; flaeche((-2.5,-3.5,3.8),(0,0,1),190*hell,2,(1,.84,.62)); flaeche((3,0,3),(0,0,1.4),70,1,(.7,.85,1))
def tisch(y=0): quader((0,y,.84),(2.5,1.1,.10),mat('rahmenholz',(.30,.12,.05),.6),None,.04); [zylinder((x,y+d,.40),.06,.8,mat('rahmenholz',(.30,.12,.05),.6)) for x in (-1.1,1.1) for d in (-.4,.4)]
def halte(R, z=1.32, d=0, y=-.62): R.arme[0].setze(((-.40,0,1.24),(-.70,-.28,1.02),(-.34,y,z-.28))); R.arme[1].setze(((.40,0,1.24),(.72,-.28,1.18+.05*d),(.30-.10*abs(d),y-.10*d,z+.22)))
def dreht():
    kueche(); tisch(-.75); g, D, _ = glas(); g.scale = (.62,)*3; R = ruediger(0,.15); flaeche((0,-.9,4.2),(0,-.75,1),160,.4,(1,.9,.7)); k = Kam(38,2.6); h = bpy.data.materials['haut']; p = principled(h)
    def u(t):
        q = e(t,.5,2.2); w = sin(t*7)*(t>.4); g.location = (0,-.80,.90); D.rotation_euler[2] = 0; g.rotation_euler = (0,.05*w,.08*sin(t*60)*q); R.ort(0,-.05,.02,0); R.steh(); halte(R,1.32,w,-.66); R.w.rotation_euler = (.06*q,.05*w,0); R.K.rotation_euler = (.16,0,.03*sin(t*50)*q); R.K.scale = (1+.05*q,1+.05*q,1+.03*q); p.inputs['Base Color'].default_value = (*mix(HAUT,(.90,.10,.05),q*.8),1); R.strähne.rotation_euler = (0,.4*sin(t*40)*q,0); k((-.2+.3*t*.4,-4.3+.4*q,1.7), (0,0,1.52), 37, 0, .008*q, t, (0,-.5,1.6))
    return u
def mittel():
    """Drei schnelle Versuche: Handschuh, Schraubstock, gutes Zureden."""
    kueche(); tisch(-.75); g, D, _ = glas(); g.scale = (.62,)*3; R = ruediger(1,.25); hs = mat('handschuh',(.95,.75,.05),.35); H = [kugel((0,0,0),(.15,.15,.13),hs) for _ in range(2)]; V = gelenk('Schraubstock'); m = mat('eisen',(.10,.22,.32),.35); [quader((s*.42,0,.34),(.22,.42,.68),m,V,.04) for s in (-1,1)]; quader((0,0,.06),(1.2,.46,.12),m,V,.03); zylinder((.78,0,.40),.04,.6,mat('chrom',(.5,.5,.52),.2),V,(0,pi/2,0)); quader((1.05,0,.40),(.06,.06,.5),mat('chrom',(.5,.5,.52),.2),V,.02); k = Kam(38,2.6)
    def u(t):
        n = 0 if t < .95 else 1 if t < 1.9 else 2; q = t-(0,.95,1.9)[n]; g.location = (0,-.80,.90 if n != 1 else .98); g.rotation_euler = (0,0,.06*sin(t*50)*(n<2)); V.location = (0,-.80,.90) if n == 1 else (0,0,-5); R.ort(0,-.05,.02,0); R.steh(); w = sin(q*13)
        halte(R,1.32,w*(n<2),-.66)
        for a,o in zip(R.arme,H): o.location = a.ende if n == 0 else (0,0,-5)
        if n == 0: [setattr(o,'location',R.w.matrix_world @ a.ende) for a,o in zip(R.arme,H)]
        if n == 2: R.arme[0].setze(STEH_L); R.arme[1].setze(((.40,0,1.24),(.68,-.25,1.05),(.34,-.60,1.15+.03*sin(q*12)))); R.w.rotation_euler = (.38*e(q,0,.25),0,0); R.K.rotation_euler = (.10,.22,.10*sin(q*9))
        else: R.w.rotation_euler = (.05,.06*w,0); R.K.rotation_euler = (.15,0,.05*w)
        k(((-.7,.8,.0)[n],(-3.9,-3.7,-3.5)[n]+.25*q,(1.6,1.45,1.5)[n]), (0,0,(1.5,1.4,1.45)[n]), 37, (.05,-.06,0)[n], stoss(q,.02,.06), t, (0,-.6,1.5))
    return u
def traktor():
    tag(); boden((.24,.50,.09),'kurzrasen'); [kugel((random.uniform(-60,60),70,-2),(18,9,random.uniform(5,8)),mat('huegel%d'%(i%2),((.10,.30,.05),(.13,.36,.06))[i%2],.9)) for i in range(7)]; haus(-7,22,(.55,.22,.20),5,4); g, D, _ = glas(); g.scale = (1.05,)*3; g.location = (-1.9,0,0); g.rotation_euler = (0,pi/2,0); g.location = (-2.6,0,.55)
    Tr = gelenk('Traktor'); r = mat('traktor',(.62,.06,.03),.35); d = mat('griff',(.05,.05,.06),.3); quader((.7,0,1.05),(1.7,.75,.65),r,Tr,.08); quader((-.45,0,1.0),(.9,1.0,.5),r,Tr,.06); quader((-.45,0,2.35),(1.1,1.15,.10),r,Tr,.04); [quader((x,y,1.75),(.06,.06,1.2),d,Tr,.01) for x in (-.9,0) for y in (-.5,.5)]; zylinder((1.2,.2,1.75),.06,.8,d,Tr); Ra = [(zylinder((x,y,rr),rr,.30,d,Tr,(pi/2,0,0),.05),rr) for x,rr in ((-.5,.80),(1.15,.48)) for y in (-.62,.62)]; [zylinder((x,y*1.27,rr),rr*.45,.05,mat('felge',(.92,.72,.10),.4),Tr,(pi/2,0,0)) for x,rr in ((-.5,.80),(1.15,.48)) for y in (-.62,.62)]; B = statist((.12,.25,.45),(.55,.30,.10),haarform='muetze'); B.w.parent = Tr; B.w.location = (-.45,0,1.05); B.w.rotation_euler[2] = pi/2; B.w.scale = (.62,)*3; sitzen(B)
    Fe = gelenk('Feld'); er = mat('erde2',(.20,.10,.045),1); quader((5.0,3.2,.05),(22,2.4,.22),er,Fe,.05); [quader((5.0,2.3+i*.45,.20),(22,.20,.16),er,Fe,.05) for i in range(5)]; random.seed(2); [kugel((-5+j*.9+random.uniform(-.1,.1),2.3+i*.45,.36),(.13,.13,.13),mat('laub1',(.16,.34,.05),.9),Fe) for i in range(5) for j in range(22)]; S = schlauch([(-2.2,0,.55),(-1.2,0,.6),(-.2,0,.7)],.035,mat('seil',CREME,.7)); R = ruediger(1,.35); St = staub(16,(.40,.28,.16)); k = Kam(29)
    def u(t):
        z = min(1,t/.7); x = 1.35+.25*z+.03*sin(t*30); y = -.2; Tr.location = (x,y,.04*abs(sin(t*24))); Tr.rotation_euler = (0,-.12*z-.03*sin(t*17),0); [o.__setattr__('rotation_euler',(pi/2,t*9,0)) for o,_ in Ra]; Fe.location = (-1.6*max(0,t-1.3)**1.5,0,.05*sin(t*13)*(t>1.3)); Fe.rotation_euler = (0,0,-.04*max(0,t-1.3)); g.location = (-2.6+.03*sin(t*41),y,.62); g.rotation_euler = (0,pi/2,0)
        for p,c in zip(S.data.splines[0].bezier_points,((-1.62,y,.62),(-.5,y,.74+.03*sin(t*50)),(x-1.0,y,.95))): p.co = c; p.handle_left_type = p.handle_right_type = 'AUTO'
        R.ort(-3.15,-.05,.0,pi/2-.5); R.steh(); halte(R,1.05,0,-.60); R.w.rotation_euler[0] = -.10-.03*sin(t*30); R.K.rotation_euler = (0,0,-.5*(e(t,1.5,1.7)))
        for o,ph,u_,s in St: q = (ph+t*1.7)%1; o.location = (x-1.2-1.4*q,y+u_*.8,.2+.9*q*(1.3-q)); o.scale = (max(.001,s*sin(q*pi)),)*3
        k((-.6+.4*t*.4,-9.2,2.0), (-.5,0,1.45), 29, .03*sin(t*3), .012, t)
    return u
def lok(farbe, s):
    g = gelenk('Lok'); m = mat('lok'+str(farbe),farbe,.35); d = mat('griff',(.05,.05,.06),.3); zylinder((s*.6,0,1.25),.52,2.2,m,g,(0,pi/2,0),.05); quader((-s*.95,0,1.55),(1.2,1.25,1.7),m,g,.06); quader((-s*.95,0,2.46),(1.45,1.45,.14),d,g,.04); quader((-s*.95,-.64,1.85),(.7,.04,.55),leucht('fensterwarm',(1,.62,.28),1.5),g,.01); zylinder((s*1.3,0,2.05),.15,.7,d,g); quader((0,0,.62),(3.2,1.1,.22),d,g,.03); Ra = [zylinder((x,-.62,.42),.40,.12,mat('knopf',ORANGE,.22),g,(pi/2,0,0),.02) for x in (-1.1,-.1,.9)]; St = [quader((0,0,0),(.07,.05,.66),mat('schild',CREME,.6),o,0) for o in Ra]; [o.__setattr__('rotation_euler',(pi/2,0,0)) for o in St]; return g, Ra
def loks():
    welt((1,.80,.60),1.1,(.10,.40,.85)); sonne((.85,.1,-.5)); boden((.42,.34,.27),'schotter'); [quader((x*.55,0,.05),(.24,2.1,.10),mat('rahmenholz',(.30,.12,.05),.6),None,.01) for x in range(-24,25)]; [quader((0,y,.14),(30,.09,.12),mat('chrom',(.5,.5,.52),.2),None,.01) for y in (-.55,.55)]; [haus(-12+6*i,15,[(.80,.42,.24),(.10,.34,.38),(.85,.66,.38)][i%3],4) for i in range(5)]; A, Ra = lok((.05,.28,.34),-1); B, Rb = lok((.55,.05,.03),1); g, D, _ = glas(); g.scale = (.9,)*3; sm = staub(24,(.78,.75,.72)); se = mat('seil',CREME,.7); S = [schlauch([(s*.45,0,1.2),(s*.8,0,1.2),(s*1.2,0,1.0)],.04,se) for s in (-1,1)]; R = ruediger(1,.45); F = [flammen(None,(s*2.6,-.7,.25),(-s,0,.25),10,1.0,.12,.06) for s in (-1,1)]; k = Kam(29)
    def u(t):
        w = .10*sin(t*11); A.location = (-2.75+w*.4,0,.18); B.location = (2.75+w*.4,0,.18); [setattr(o,'rotation_euler',(pi/2,-t*15,0)) for o in Ra]; [setattr(o,'rotation_euler',(pi/2,t*15,0)) for o in Rb]; [f(t) for f in F]; g.location = (-.40+w,0,1.2+.03*sin(t*37)); g.rotation_euler = (0,pi/2,.04*sin(t*29)); A.rotation_euler[1] = -.04+.01*sin(t*31); B.rotation_euler[1] = .04+.01*sin(t*27)
        for s,o in zip((-1,1),S):
            for p,c in zip(o.data.splines[0].bezier_points,((s*.42+w,0,1.2),(s*.8,0,1.22),(s*1.25,0,1.0))): p.co = c; p.handle_left_type = p.handle_right_type = 'AUTO'
        R.ort(0,-1.5,.02,.5*sin(t*1.5)); R.steh(); R.arme[0].setze(((-.40,0,1.24),(-.74,-.1,1.45),(-.95,-.15,1.85))); R.arme[1].setze(((.40,0,1.24),(.74,-.1,1.45),(.95,-.15,1.85+.1*sin(t*12))))
        for i,(o,ph,u_,s) in enumerate(sm): q = (ph+t*.8)%1; c = -1 if i%2 else 1; o.location = (c*(4.0+.3*u_-.8*q),0,2.7+2.6*q); o.scale = (s*(.5+2.2*q)*(1-q*.6),)*3
        k((.8*sin(t*.8),-11.5+.8*e(t,0,3.6),2.0), (0,0,1.85), 27, .04*sin(t*4), .02, t)
    return u
def abteil():
    welt((.9,.85,.75),.6); w = mat('abteil',(.36,.16,.08),.6); quader((0,1.6,1.6),(6,.12,3.6),w,None,.01); boden((.20,.07,.08),'teppich',10); quader((0,1.52,2.15),(2.0,.08,1.35),mat('rahmen',(.85,.80,.70),.6),None,.04); quader((0,1.47,2.15),(1.8,.05,1.15),leucht('himmelfenster',(.55,.78,1),1.3),None,.02); H = gelenk('Draussen'); [quader((x*1.6,1.44,1.85),(.5,.02,.5),mat('h%d'%(x%2),((.80,.42,.24),(.10,.34,.38))[x%2],.8),H,.01) for x in (0,)]; sofa(None,0,1.0,(.45,.06,.05)); M = statist((.30,.30,.36),(.62,.62,.66),dick=1.05); sitzen(M,-1.3); quader((.0,-.40,.95),(.34,.20,.26),mat('koffer',(.35,.14,.06),.5),M.w,.04); L = gelenk('Lampe',None,(1.05,1.35,2.3)); kugel((0,0,0),.12,leucht('laternenlicht',(1,.72,.35),3),L); flaeche((-1.5,-3,3),(0,.6,1.5),110,1.4,(1,.85,.65)); k = Kam(36)
    def u(t):
        w = .02*sin(t*31); M.ort(0,.80+w,.18,0); a = e(t,.8,1.1)-e(t,2.0,2.3); M.arme[0].setze(((-.38,0,1.16),(-.60,-.22,1.0+.1*a),mix((-.30,-.42,.92),(-.12,-.50,1.22),a))); M.arme[1].setze(((.38,0,1.16),(.58,-.2,.98),(.26,-.42,.92))); M.K.rotation_euler = (.30*a,0,-.6*(e(t,2.4,2.6))); H.location.x = .04*sin(t*22); k((0,-4.9,1.75), (0,.8,1.72), 37, .008*sin(t*31), .010, t)
    return u
def ruhig():
    welt((.55,.72,.35),.7); flaeche((-1.5,-3,3),(0,0,0),90,2,(1,1,.8)); flaeche((2,3,1),(0,0,0),260,3,(.75,1,.45)); m = mat('gurke',(.13,.26,.03),.45); random.seed(7); G = []
    for x,y,z,r in ((-.62,0,.15,.25),(.15,-.2,-.25,-.15),(.78,.3,.35,.35),(-.2,.7,.75,-.4),(.45,.9,-.85,.5),(-.85,.8,-.7,-.3)):
        o = gelenk('Gurke'); kugel((0,0,0),(.24,.24,.62),m,o); [kugel((.235*cos(a),.235*sin(a),q*.42),.028,mat('warze',(.20,.36,.06),.6),o) for q in (-.8,-.4,0,.4,.8) for a in [i*pi/4+q for i in range(8)]]; G.append((o,x,y,z,r,random.random()*6))
    B = [(kugel((0,0,0),(1,1,1),mat('blase',(.88,.95,.75),.1)),random.uniform(-1.1,1.1),random.uniform(-.5,1),random.random(),random.uniform(.015,.045)) for _ in range(26)]; k = Kam(40,2.5)
    def u(t):
        for o,x,y,z,r,ph in G: o.location = (x+.06*sin(t*.8+ph),y,z+.05*sin(t*1.1+ph)); o.rotation_euler = (.1*sin(t*.5+ph),r+.07*sin(t*.7+ph),t*.15+ph)
        for o,x,y,ph,s in B: o.location = (x+.03*sin(t*3+ph*9),y-.2,-1.6+3.2*((ph+t*.16)%1)); o.scale = (s,)*3
        k((.1*sin(t*.5),-4.2,0), (0,0,0), 42, 0, 0, t, (0,0,0))
    return u
def hafen():
    welt((1,.80,.60),1.1,(.10,.40,.85)); sonne((.85,.1,-.5)); bpy.ops.mesh.primitive_plane_add(size=300); fertig(bpy.context.object,mat('hafenwasser',(.03,.15,.24),.15)); [quader((s*7.0,2,.2),(8,10,1.0),mat('kai',(.42,.36,.32),.9),None,.05) for s in (-1,1)]; [haus(s*(6.0+i*4.6),8+i*2,[(.55,.22,.20),(.80,.48,.30)][i],4,4.5) for i in range(2) for s in (-1,1)]
def bruecke():
    hafen(); zylinder((0,0,.2),.9,1.2,mat('kai',(.42,.36,.32),.9)); D = gelenk('Bruecke',None,(0,0,.95)); r = mat('knopf',ORANGE,.22); quader((0,0,0),(6.2,1.6,.18),mat('fahrbahn',(.10,.10,.12),.8),D,.03); [quader((0,y,.95),(6.2,.10,.12),r,D,.02) for y in (-.78,.78)]; [quader((-2.9+i*.97,y,.5),(.09,.09,.95),r,D,.01) for i in range(7) for y in (-.78,.78)]; g, De, _ = glas(D); g.location = (0,0,.10); g.scale = (1.0,)*3; Kl = [quader((s*.52,0,1.0),(.28,.55,.22),mat('eisen',(.10,.22,.32),.35),D,.03) for s in (-1,1)]; R = ruediger(1,.5); R.w.parent = D; V = taube((0,0,0),0); V.parent = D; V.location = (2.4,-.78,1.02); k = Kam(28)
    def u(t): q = e(t,.9,3.6); D.rotation_euler[2] = 1.9*q+.02*sin(t*40)*(t>.9); R.ort(-1.25,0,.10,.35); R.steh(); z = e(t,.25,.6); R.arme[1].setze(((.40,0,1.24),(.72,-.18,1.12),mix((.60,-.35,.9),(.92,-.05,.98),z))); R.arme[0].setze(STEH_L); R.K.rotation_euler = (.12,0,.5); [setattr(o,'location',(s*(.52+.35*(1-z)),0,1.0)) for s,o in zip((-1,1),Kl)]; k((1.2-1.6*e(t,0,4),-9.8,3.4), (0,0,1.65), 27, .03*sin(t*2), .008*(t>.9), t)
    return u
def karussell(taxi=False):
    def bau():
        welt((1,.80,.60),1.1,(.10,.40,.85)); sonne((.85,.1,-.5)); boden((.24,.50,.09),'kurzrasen'); zylinder((0,0,.02),9.4,.12,mat('platz',(.42,.36,.32),.9)); zylinder((0,.25,.42),.9,.62,mat('kai',(.42,.36,.32),.9)) if not taxi else None; ring((0,0,.08),6.0,.06,mat('strich',(.85,.80,.68),.7),None); D = gelenk('Stadt'); fs = [(.80,.42,.24),(.85,.66,.38),(.10,.34,.38),(.55,.22,.20),(.80,.48,.30)]; zylinder((0,0,.04),9.2,.14,mat('fahrbahn',(.10,.10,.12),.8),D); N = 9
        for i in range(N): a = i*2*pi/N; h = gelenk('H',D); hochhaus(0,0,3.0,2.8+1.5*((i*7)%3),fs[i%5],h); h.location = (7.4*sin(a),-7.4*cos(a),.1); h.rotation_euler[2] = a
        if not taxi:
            g, De, _ = glas(); g.scale = (1.25,)*3; g.location = (0,-.95,.75); zylinder((0,-.95,.38),.6,.75,mat('kai',(.42,.36,.32),.9)); R = ruediger(2,.7); L = [(quader((0,0,0),(.7,.36,.24),mat('auto%d'%i,f,.3),D,.08),i) for i,f in enumerate(((.70,.08,.04),(.85,.62,.08),(.06,.30,.45),(.8,.78,.72)))]; [setattr(o,'location',(5.3*sin(i*1.6+.3),-5.3*cos(i*1.6+.3),.28)) or setattr(o,'rotation_euler',(0,0,i*1.6+.3)) for o,i in L]; k = Kam(27)
            def u(t): D.rotation_euler[2] = .5*t+.62*t*t; R.ort(0,.25,.75,0); R.steh(); R.w.rotation_euler = (.10,.05*sin(t*9),0); halte(R,1.12,sin(t*9),-.95); R.K.rotation_euler = (0,0,.9*e(t,1.3,1.6)-.9*e(t,2.8,3.0)); k((2.0*sin(t*.5),-14.5+1.2*e(t,0,4),14.5-.6*e(t,0,4)), (0,0,1.3), 36, .05*sin(t*2), .012, t)
            return u
        A = gelenk('Taxi'); y_ = mat('taxi',(.90,.62,.06),.35); quader((0,0,.45),(2.3,1.05,.5),y_,A,.10); quader((-.10,0,.86),(1.3,.95,.5),y_,A,.10); quader((-.10,-.48,.88),(1.1,.03,.34),mat('glas',(.03,.09,.14),.08),A,.02); quader((-.1,0,1.18),(.5,.2,.16),leucht('taxischild',(1,.85,.5),2),A,.03); schrift('TAXI',(-.1,-.11,1.18),.13,mat('tinte',AUBERGINE,.6),A); [zylinder((x,s*.50,.22),.22,.12,mat('griff',(.05,.05,.06),.3),A,(pi/2,0,0),.02) for x in (-.7,.7) for s in (-1,1)]; A.location = (.75,-12.1,.05); F_ = statist((.30,.12,.32),(.30,.13,.05),haarform='bob'); quader((-.50,-.14,.45),(.30,.18,.42),mat('koffer',(.35,.14,.06),.5),F_.w,.04); C = statist((.12,.25,.45),(.10,.05,.03),haarform='muetze'); k = Kam(31)
        def u(t):
            D.rotation_euler[2] = 1.7*t; F_.ort(-.95,-12.7,.05,.3); F_.steh(); C.ort(.55,-13.0,.05,-.4); C.steh(); q = e(t,.9,1.2); F_.arme[1].setze(((.36,0,1.16),(.56,-.2,1.0),mix((.50,-.2,.8),(.52,-.48,1.06),q))); C.arme[0].setze(((-.36,0,1.16),(-.56,-.22,1.0),mix((-.5,-.2,.8),(-.42,-.50,1.02),e(t,.7,1.0)))); F_.K.rotation_euler = (0,0,.7*(e(t,.2,.4))-1.3*e(t,1.6,1.8)+1.2*e(t,2.4,2.6)); k((0,-18.4,1.7), (0,-12,1.62), 34, 0, 0, t)
        return u
    return bau
def plopp_():
    kueche(.8); tisch(-.75); g, D, _ = glas(); g.scale = (.62,)*3; R = ruediger(2,.8); k = Kam(44,2.6)
    def u(t): z = t > 1.5; d = max(0,t-1.5); g.location = (0,-.80,.90); D.location = (0,0,.90+(.42*sin(min(1,d/.35)*pi/2) if z else 0)); D.rotation_euler = (0,-.35*min(1,d/.3),0); R.ort(0,-.05,.02,0); R.steh(); halte(R,1.32+.20*min(1,d/.35)*z,0,-.66); R.K.rotation_euler = (.22,0,0); k((0,-3.7+.45*e(t,0,1.4),1.5), (0,-.3,1.42+.0), 44, .16*e(t,1.5,1.62), stoss(t,1.5,.012), t, (0,-.8,1.4))
    return u
def gaeste():
    kueche(); tisch(-.35); quader((0,-.35,.90),(2.6,1.2,.03),mat('decke2',(.90,.84,.74),.9),None,.01); g, D, _ = glas(); g.scale = (.5,)*3; g.location = (0,-.45,.92); D.location = (0,0,-5); R = ruediger(2,.5); L = [statist((.55,.20,.36),(.55,.30,.10),haarform='bob'),statist((.20,.36,.18),(.30,.13,.05),dick=1.1)]; [zylinder((x,-.55,.93),.20,.02,mat('schild',CREME,.6)) for x in (-.75,.75)]; W = gelenk('Schraeg'); k = Kam(33)
    def u(t):
        R.ort(0,.55,.02,0); R.steh(); R.arme[0].setze(STEH_L); R.arme[1].setze(STEH_R); R.K.rotation_euler = (.12*e(t,1.5,1.7),0,0)
        for s,F in zip((-1,1),L): q = e(t,0,.7); F.ort(s*(2.2-.75*q),-.05,.02,s*-.7); F.steh(); F.w.rotation_euler[1] = -.5*(1-q)*0; F.K.rotation_euler = (0,-.45*1,-s*.4*e(t,1.6,1.9))
        k((0,-6.6+.3*t*.5,1.7), (0,0,1.42), 33, .42, 0, t)
    return u
def bete():
    kueche(); tisch(-.35); g, D, _ = glas(None,'ROTE BETE',True); g.scale = (.78,)*3; g.location = (0,-.65,.90); D.location = (0,0,-5); R = ruediger(2,.4); k = Kam(42,2.4)
    def u(t): q = raus(t,.35,1.2); g.rotation_euler[2] = 2.9*(1-q); R.ort(0,.65,.02,0); R.steh(); R.K.rotation_euler = (.28*e(t,1.3,1.5),0,0); R.strähne.rotation_euler = (0,-1.2*e(t,1.7,2.2),0); k((0,-4.9+.4*e(t,0,3),1.55), (0,0,1.52), 40, .30, 0, t, mix((0,-.9,1.3),(0,.2,1.8),e(t,1.4,1.7)))
    return u
def start(): kueche(); tisch(1.1); g, D, _ = glas(); g.scale = (.6,)*3; g.location = (.55,1.0,.90)
SCHNITTE = plan([('01',7,auftrag('GURKENGLAS!\n18:00',.25,None,start,7)),('02',7,dreht),('K1',2,ritual(1,.95)),('03',3,zoom(1,kueche)),('04',8,mittel),('05',8,traktor),('06',8,loks),('07',8,abteil),('08',6,ruhig),('09',9,bruecke),('K2',2,ritual(2,.95)),('10',3,zoom(2,hafen)),('11',9,karussell()),('12',8,karussell(True)),('13',7,plopp_),('14',8,gaeste),('15',9,bete),('16',14,schluss('PAKET KOMMT!\n15:00',.24,14))])
ORT = {'01':'KÜCHE','02':'KÜCHE','04':'KÜCHE','05':'ACKER','06':'BAHNHOF','07':'ZUG, WAGEN DREI','08':'IM GLAS','09':'HAFEN','11':'HAFEN','12':'TAXISTAND','13':'KÜCHE','14':'KÜCHE','15':'KÜCHE','16':'VORGARTEN'}
if __name__ == '__main__': haupt(SCHNITTE)
