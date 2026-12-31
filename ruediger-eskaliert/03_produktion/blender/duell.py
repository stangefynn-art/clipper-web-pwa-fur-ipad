"""Rivale Sultan, sein E-Roller und Requisiten für das Duell. Test: python duell.py <aus.png>"""
from umgebung import *
from folge_01_bilder import schnitt, netzkopien, moewe
LILA = (.17,.045,.42); GOLD = lambda: mat('gold',(1,.62,.12),.16)
def gold():
    m = GOLD(); principled(m).inputs['Metallic'].default_value = .9; return m
def sultan(sch=1.06):
    """Lässig, geschniegelt, immer zuerst da. Jogginganzug, Sonnenbrille, Vollbart, Goldkette, Brusttasche."""
    w = gelenk('Sultan'); haut = mat('haut_s',(.56,.29,.15),.42,sss=.1); j = mat('jogg',LILA,.42); st = farbe('orange'); bart = mat('bart',(.018,.012,.012),.75); d = mat('dunkel',DUNKEL,.15); weiss = mat('sneaker',(.88,.88,.90),.35); g = gold()
    kugel((0,0,1.12),(.36,.29,.52),j,w); kugel((0,-.01,1.40),(.41,.28,.26),j,w); kugel((0,0,.78),(.33,.28,.24),j,w); ring((0,0,.70),.300,.035,mat('bund_s',(.09,.02,.24),.7),w,(0,0,0)); schlauch([(0,-.30,.74),(0,-.375,1.02),(0,-.355,1.28),(0,-.23,1.56)],.012,g,w); schlauch([(-.19,-.13,1.60),(0,-.20,1.66),(.19,-.13,1.60)],.06,j,w); schlauch([(-.19,-.13,1.60),(-.17,.12,1.68),(0,.20,1.70),(.17,.12,1.68),(.19,-.13,1.60)],.065,j,w)
    ke = [(.21*sin(a)*1.0,-.21-.11*max(0,cos(a)),1.55-.20*max(0,cos(a))) for a in [-1.5+3.0*q/18 for q in range(19)]]; [kugel(p,.026,g,w) for p in ke]; k = gelenk('Krone',w,(0,-.385,1.30)); quader((0,0,-.02),(.13,.03,.05),g,k,.005); [netz([(x-.03,0,0),(x+.03,0,0),(x,0,.075),(x,.02,.02)],[(0,1,2),(1,3,2),(3,0,2)],g,k) for x in (-.045,0,.045)]
    r = mat('riemen',(.03,.03,.04),.6); schlauch([(-.33,-.05,1.52),(-.12,-.30,1.36),(.14,-.36,1.10),(.31,-.14,.88)],.028,r,w); quader((.17,-.36,1.02),(.30,.12,.19),mat('tasche_s',(.93,.36,.04),.4),w,.05,(0,.55,.35)); quader((.18,-.425,1.03),(.20,.012,.014),g,w,.003,(0,.55,.35))
    B = []
    for s in (-1,1):
        h = gelenk('Huefte',w,(s*.16,0,.70)); B.append(h); schlauch([(0,0,.05),(s*.01,-.02,-.28),(0,.01,-.56)],[.165,.135,.09],j,h); schlauch([(s*.155,0,.02),(s*.135,-.02,-.28),(s*.092,.01,-.54)],.014,st,h); kugel((0,-.09,-.62),(.115,.235,.085),weiss,h); quader((0,-.09,-.68),(.21,.43,.05),weiss,h,.022); kugel((0,-.14,-.585),(.06,.12,.05),mat('lasche',LILA,.6),h)
    A = [Arm(((s*.36,0,1.46),(s*.56,-.05,1.18),(s*.52,-.16,.94)),j,j,haut,w,.88) for s in (-1,1)]
    K = gelenk('Kopf',w,(0,0,2.02)); kugel((0,0,0),(.375,.375,.46),haut,K); kugel((0,-.39,-.03),(.058,.075,.075),haut,K); [kugel((s*.37,.02,-.02),(.045,.08,.11),haut,K) for s in (-1,1)]
    ba = schnitt(kugel((0,-.005,-.02),(.392,.392,.475),bart,K),lambda c: c.z > -.05 or c.y > .16); schlauch([(-.17,-.365,-.185),(-.08,-.42,-.135),(0,-.42,-.15),(.08,-.42,-.135),(.17,-.365,-.185)],[.028,.04,.030,.04,.028],bart,K); m = schlauch([(-.09,-.408,-.236),(.0,-.425,-.238),(.08,-.410,-.215),(.125,-.392,-.172)],.018,mat('lippe',(.45,.13,.10),.45),K)
    for s in (-1,1): schnitt(kugel((0,.02,.02),(.388,.385,.462),mat('fade',(.10,.05,.035),.9),K),lambda c,s=s: c.x*s < .17 or c.z < .0 or c.y < -.12) if s else 0
    schnitt(kugel((0,.045,.05),(.40,.40,.475),bart,K),lambda c: c.z < .24+.10*(c.y < -.1)); [schlauch([(x,-.30+.02*abs(x)*10,.36),(x*1.02,-.22,.50+.02*sin(i*2.1)),(x,.05,.56),(x*.9,.28,.44)],.055,bart,K) for i,x in enumerate((-.24,-.16,-.08,0,.08,.16,.24))]
    gl = mat('glas_s',(.012,.010,.018),.04)   # Sonnenbrille
    for s in (-1,1): quader((s*.150,-.372,.095),(.245,.05,.165),gl,K,.055,(-.06,0,s*.24)); schlauch([(s*.27,-.335,.13),(s*.36,-.15,.10),(s*.375,.03,.05)],.014,g,K); schlauch([(s*.05,-.402,.165),(s*.15,-.402,.185),(s*.27,-.345,.165)],.012,g,K)
    schlauch([(-.05,-.40,.135),(0,-.412,.145),(.05,-.40,.135)],.012,g,K)
    schlauch([(-.25,-.325,.225),(-.15,-.375,.255),(-.05,-.385,.235)],.024,bart,K); schlauch([(.05,-.385,.235),(.12,-.380,.255)],.024,bart,K); schlauch([(.165,-.370,.255),(.25,-.325,.225)],.024,bart,K)   # Strich in der Augenbraue
    w.scale = (sch,)*3; F = Figur(w,K,B,A); F.mund = m; return F
def roller():
    """E-Roller, Vorderrad bei -y. Lenker in Griffhöhe."""
    g = gelenk('Roller'); s_ = mat('roller',(.02,.02,.028),.3); o = farbe('orange'); m = farbe('metall'); quader((0,.10,.20),(.30,1.15,.09),s_,g,.04); quader((0,.10,.25),(.24,.95,.02),mat('trittgummi',(.05,.05,.055),.9),g,.004); schlauch([(0,-.42,.22),(0,-.62,.40),(0,-.52,1.42)],[.045,.045,.035],o,g); schlauch([(-.34,-.50,1.42),(0,-.53,1.44),(.34,-.50,1.42)],.026,s_,g); [zylinder((x*.30,-.50,1.42),.042,.15,mat('griffgummi',(.9,.32,.04),.8),g,(0,pi/2,0),.01) for x in (-1,1)]
    R = []
    for y in (-.66,.68): q = gelenk('Rad',g,(0,y,.17)); zylinder((0,0,0),.17,.10,mat('reifen',(.02,.02,.024),.8),q,(0,pi/2,0),.03); zylinder((0,0,0),.10,.115,o,q,(0,pi/2,0),.01); [quader((0,0,0),(.12,.03,.20),s_,q,.005,(a,0,0)) for a in (0,1.05,2.1)]; R.append(q)
    quader((0,-.60,1.12),(.26,.12,.20),s_,g,.03); kugel((0,-.665,1.12),(.07,.03,.07),leucht('rollerlicht',(1,.95,.8),12),g); quader((0,-.36,.62),(.30,.26,.42),mat('box',(.05,.02,.10),.35),g,.05); [zylinder((0,-.495,z),.085,.03,mat('membran',(.93,.36,.04),.5),g,(pi/2,0,0),.01) for z in (.52,.72)]
    BL = [kugel((x*.38,-.50,1.42),.045,leucht('blinker%d'%x,(1,.42,.02),1),g) for x in (-1,1)]; return g,R,BL
def fahrer(S, lehn=.10, hand=(.27,-.46,1.40)):
    """Sultan steht seitlich entspannt auf dem Roller, eine Hand am Lenker."""
    S.beine[0].rotation_euler[0] = -.30; S.beine[1].rotation_euler[0] = .32; S.w.rotation_euler[0] = lehn
def verschraenkt(S, q=1, sonst=None):
    """Arme vor der Brust verschränkt, Kinn oben: Sultans Aura-Haltung."""
    for a,z,y,x in zip(S.arme,(1.24,1.15),(-.50,-.44),(.24,-.24)): v = ((a.s*.36,0,1.46),(a.s*.62,-.24,1.14),(x,y,z)); a.setze(v if q >= 1 or not sonst else armmix(sonst[0 if a.s < 0 else 1],v,q))
def flakon(e=None):
    g = gelenk('Flakon',e); quader((0,0,0),(.15,.09,.20),mat('flakon',(.36,.10,.75),.08),g,.03); quader((0,0,.13),(.07,.06,.07),gold(),g,.01); kugel((0,-.02,.18),(.03,.03,.025),gold(),g); return g
def handtuch(e=None, ort=(0,0,0)):
    g = gelenk('Handtuch',e,ort); n = 24; st = [farbe('orange'),farbe('weiss'),farbe('tuerkis')]
    for k in range(9): v = [(-.46+.102*(k+i),y,.02*sin(y*9+k)+.012*sin(k*2.0)) for y in [-.62+1.24*q/n for q in range(n+1)] for i in (0,1)]; o = netz(v,[(2*q,2*q+1,2*q+3,2*q+2) for q in range(n)],st[(0,1,2,1)[k%4]],g); o.modifiers.new('d','SOLIDIFY').thickness = .02
    return g
def beinrad(R, n=7):
    """Cartoon-Beine bei Höchsttempo: Pantoffeln als Rad, dazu ein verwischter Ring. Gibt Funktion(t, an) zurück."""
    L = []; ka = karo(); du = dunst('beinwisch',(.42,.10,.12),.42)
    for s in (-1,1):
        g = gelenk('Beinrad',R.w,(s*.20,0,.44)); [(lambda q: (kugel((0,-.02,-.36),(.13,.24,.10),ka,q),schlauch([(0,0,0),(0,.02,-.30)],[.10,.07],mat('hose',AUBERGINE,.8),q)))(gelenk('Schritt',g)) for _ in range(n)]; c = [q for q in g.children]; [setattr(q,'rotation_euler',(2*pi*i/n,0,0)) for i,q in enumerate(c)]
        w = zylinder((0,0,0),.52,.20,du,g,(0,pi/2,0),.08); L.append((g,s))
    def f(t, an=1, tempo=5.3):
        for g,s in L: g.rotation_euler[0] = -2*pi*tempo*t+s*.4; g.scale = (max(.001,an),)*3
        if hasattr(R,'rohre'):
            for h,_,r in R.rohre: r.scale = (max(.001,1-an),)*3; h.scale = (max(.001,1-an),)*3
    return f
def welle_ring(m='stosswelle', r=1.0):
    """Druckwelle: heller Ring, wird beim Abspielen größer und dünner."""
    o = ring((0,0,0),1,.10,dunst(m,(.95,.97,1),.55)); return o
def druck(o, t, t0, ort, gross=6, dauer=.5, dreh=(0,0,0)):
    q = (t-t0)/dauer
    if 0 <= q < 1: s = .3+gross*(1-(1-q)**2); o.location = ort; o.scale = (s,s,s*(1-q)*.9+.01); o.rotation_euler = dreh
    else: o.location = (0,0,-300); o.scale = (.001,)*3
def flieger(e=None):
    """Verkehrsflugzeug, Nase bei -y, Rumpfmitte bei 0. Rumpfradius 2, Flügel in Höhe -.6."""
    g = gelenk('Flieger',e); w = mat('fl_w',(.86,.87,.90),.25); o = mat('fl_o',(.95,.28,.03),.3); t = mat('fl_t',(.02,.20,.24),.3); prof = [(-17,.05),(-16.6,.62),(-15.6,1.22),(-14,1.72),(-12,1.95),(-9,2.0),(9,2.0),(12,1.75),(15,1.10),(18,.42)]; n = 40; v = [(r*sin(a),y,r*cos(a)+.05*max(0,y-9)**1.25) for y,r in prof for a in [2*pi*i/n for i in range(n)]]
    q = netz(v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)],w,g); [setattr(p,'use_smooth',True) for p in q.data.polygons]
    for s in (-1,1):
        quader((s*1.985,-.5,-.35),(.06,22,.30),o,g,0); [quader((s*1.93,-11.2+.95*i,.55),(.10,.42,.58),mat('fl_glas',(.03,.05,.08),.08),g,.10) for i in range(24)]
        vv = [(s*1.6,-3.6,-.75),(s*1.6,2.4,-.75),(s*15.5,5.2,.55),(s*15.5,3.0,.55)]; m_ = netz([(x,y,z+d) for d in (.22,-.12) for x,y,z in vv],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],w,g); netz([(s*15.5,3.0,.6),(s*15.5,5.2,.6),(s*16.1,6.0,2.6),(s*16.1,5.0,2.6)],[(0,1,2,3)],o,g).modifiers.new('d','SOLIDIFY').thickness = .12
        zylinder((s*5.6,-1.5,-1.55),.95,3.2,t,g,(pi/2,0,0),.25); zylinder((s*5.6,-3.05,-1.55),.80,.25,mat('fl_schlund',(.02,.02,.025),.5),g,(pi/2,0,0),.02); quader((s*5.6,-.6,-.75),(.16,2.0,.9),w,g,.03); netz([(s*.5,14.2,1.2),(s*.5,16.8,1.2),(s*6,18.2,1.7),(s*6,17.0,1.7)],[(0,1,2,3)],w,g).modifiers.new('d','SOLIDIFY').thickness = .16
    netz([(0,12.0,2.2),(0,17.4,1.4),(0,19.4,6.6),(0,17.2,6.6)],[(0,1,2,3)],o,g).modifiers.new('d','SOLIDIFY').thickness = .25; quader((0,-15.2,1.02),(1.5,.7,.42),mat('fl_glas',(.03,.05,.08),.08),g,.12,(.62,0,0)); return g
if __name__ == '__main__':
    neu(); stadt.licht(); quader((0,0,-.05),(60,60,.1),farbe('gehweg'),None,0); S = sultan(); S.ort(.75,0,0,-.15); g,R,B = roller(); g.location = (.95,-.05,0); g.location.x = 2.0; g.rotation_euler[2] = -.9; handtuch(None,(.6,-1.5,.03)); R_ = ruediger(3,.3); R_.ort(-.75,0,0,.2); f = beinrad(ruediger(3,.8)); X = [o for o in bpy.context.scene.objects if o.name.startswith('Ruediger')][-1]; X.location = (-2.5,.6,.1); X.rotation_euler = (.3,0,.9); f(.1); k = Kam(35); k((0,-8.2,1.9),(-.2,0,1.25),35)
    s = bpy.context.scene; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = -.08; s.render.resolution_x = 1100; s.render.resolution_y = 800; s.render.engine = 'CYCLES'; s.cycles.samples = 20; s.cycles.use_denoising = True; s.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
