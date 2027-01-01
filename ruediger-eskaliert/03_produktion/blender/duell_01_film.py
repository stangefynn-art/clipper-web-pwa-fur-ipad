"""Duell 1: Wer ist schneller auf 100? Aufruf wie folge_01_film.py. Schnittplan: ton/plan_duell_01.json"""
import os; os.environ['RUEDI_PLAN'] = 'plan_duell_01.json'
from folge_01_film import *
from folge_02_film import erde_
from wagen import *
from szenen import gisela
from corsa_e import CorsaE, M4, abtrennen
Corsa,Bmw = CorsaE,M4
def abendhimmel(st=1.15):
    """Sonnenuntergang aus Farbverläufen: Glut am Horizont hinter den Wagen (+y), oben violett, dazu leuchtende Wolkenstreifen."""
    w = bpy.data.worlds.new('Abend'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N,V = nt.nodes,nt.links.new; bg = next(n for n in N if n.type == 'BACKGROUND'); bg.inputs[1].default_value = st; co = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); V(co.outputs['Generated'],sp.inputs[0])
    def ramp(st_):
        n = N.new('ShaderNodeValToRGB'); c = n.color_ramp
        while len(c.elements) < len(st_): c.elements.new(.5)
        for el,(q,f) in zip(c.elements,st_): el.position = q; el.color = (*f,1)
        V(sp.outputs[2],n.inputs[0]); return n
    a = ramp(((0,(1.0,.46,.14)),(.10,(1.0,.34,.13)),(.26,(.72,.24,.24)),(.50,(.27,.16,.34)),(1,(.07,.08,.24)))); b = ramp(((0,(.66,.40,.36)),(.12,(.50,.32,.38)),(.35,(.25,.22,.42)),(.65,(.12,.13,.32)),(1,(.06,.08,.24))))
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.6; mr.inputs['From Max'].default_value = .7; V(sp.outputs[1],mr.inputs[0]); mi = N.new('ShaderNodeMixRGB'); V(mr.outputs[0],mi.inputs[0]); V(b.outputs[0],mi.inputs[1]); V(a.outputs[0],mi.inputs[2])
    ma = N.new('ShaderNodeMapping'); ma.inputs['Scale'].default_value = (1.3,1.3,9); V(co.outputs['Generated'],ma.inputs[0]); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.2; no.inputs['Detail'].default_value = 6; V(ma.outputs[0],no.inputs['Vector']); wr = N.new('ShaderNodeMapRange'); wr.inputs['From Min'].default_value = .52; wr.inputs['From Max'].default_value = .70; wr.inputs['To Max'].default_value = .75; V(no.outputs[0],wr.inputs[0]); wo = N.new('ShaderNodeMixRGB'); V(wr.outputs[0],wo.inputs[0]); V(mi.outputs[0],wo.inputs[1]); wo.inputs[2].default_value = (1.0,.52,.34,1); V(wo.outputs[0],bg.inputs[0])
def abend(nacht=False):
    """Tiefe Abendsonne die Straße entlang, nasser Asphalt mit Pfützen."""
    abendhimmel(); LI = sonne((0,0,0),8.5,(1,.62,.32),.02); LI.rotation_euler = Vector((.05,.90,-.34)).to_track_quat('-Z','Y').to_euler()
    m = foto('m_asphalt','asphalt_02',4.0,(.62,.62,.66),.30,1.0,.45,0,False,1.0); nt = m.node_tree; N,V = nt.nodes,nt.links.new; ro = principled(m).inputs['Roughness']; alt = ro.links[0].from_socket; co = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .38; n.inputs['Detail'].default_value = 4; V(co.outputs['Object'],n.inputs['Vector']); k = N.new('ShaderNodeMapRange'); k.inputs['From Min'].default_value = .42; k.inputs['From Max'].default_value = .62; k.inputs['To Min'].default_value = .10; k.inputs['To Max'].default_value = .62; V(n.outputs[0],k.inputs[0]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; V(alt,mu.inputs[0]); V(k.outputs[0],mu.inputs[1]); V(mu.outputs[0],ro)
stadt.licht = abend
def stadt_(frei=()):
    """Innenstadt zum Fahren, Richtung -y. frei: (Seite, von, bis) ohne geparkte Autos."""
    strasse(46,-165); A = autos(); L = [(j,3.35,30-j*7.0,0) for j in range(26)]+[(j+2,-3.35,33-j*6.4,pi) for j in range(28)]; parker(A,[q for q in L if not any(q[1]*s > 0 and a < q[2] < b for s,a,b in frei)]); weg(A); return passanten(leute(),GEHER)
def linie(y=-2.9):
    w,d = farbe('strich'),mat('dunkel',DUNKEL,.15); [quader((-2.25+.5*i,y-.25*j,.022),(.5,.25,.012),w if (i+j)%2 else d,None,0) for i in range(10) for j in range(2)]
def eieruhr(e, ort=(0,-.22,1.87), s=1):
    g = gelenk('Eieruhr',e,ort); g.scale = (s,)*3; w = farbe('weiss'); o = farbe('orange'); kugel((0,0,.15),(.15,.15,.17),o,g); D_ = gelenk('Oben',g,(0,0,.17)); kugel((0,0,0),(.158,.158,.175),w,D_); [quader((.158*sin(a),-.158*cos(a),.01),(.012,.012,.05),mat('dunkel',DUNKEL,.15),D_,0,(0,0,a)) for a in [2*pi*i/12 for i in range(12)]]; quader((0,-.165,-.02),(.03,.02,.07),farbe('rot'),g,0); return D_
def rollator(e):
    g = gelenk('Rollator',e,(0,-.62,0)); m = mat('chrom',(.5,.5,.52),.2); r = mat('reifen',(.02,.02,.024),.8); R = []
    for s in (-1,1): schlauch([(s*.30,.34,1.02),(s*.30,.20,1.04),(s*.30,-.22,.16)],.03,m,g); schlauch([(s*.30,.12,.85),(s*.30,.34,.16)],.03,m,g); R += [zylinder((s*.30,y,.12),.12,.06,r,g,(0,pi/2,0),.01) for y in (-.24,.36)]
    quader((0,.02,.62),(.56,.30,.04),farbe('rot'),g,.01); quader((0,-.14,.78),(.50,.22,.26),farbe('tuerkis'),g,.04); return R
def motor(e):
    """Rasenmähermotor auf der Haube und Messerkasten vor der Stoßstange."""
    g = gelenk('Motor',e,(0,-1.50,1.22)); r = farbe('rot'); m = mat('chrom',(.5,.5,.52),.2); quader((0,0,.20),(.72,.62,.34),r,g,.08); [quader((0,0,.42+.05*i),(.50,.46,.022),m,g,0) for i in range(5)]; zylinder((0,0,.72),.24,.10,r,g,bevel=.03); ZU = gelenk('Zug',g,(.18,0,.72)); kugel((0,0,0),(.07,.05,.05),farbe('orange'),ZU); schlauch([(-.30,.10,.45),(-.52,.14,.60),(-.60,.16,.95)],.065,m,g)
    K = gelenk('Messer',e,(0,-2.95,.34)); zylinder((0,0,0),.78,.26,r,K,bevel=.06); zylinder((0,0,.16),.30,.10,mat('dunkel',DUNKEL,.15),K); M = gelenk('Blatt',K,(0,0,-.17)); quader((0,0,0),(1.7,.14,.02),m,M,0); [quader((s*.35,.55,.06),(.08,.7,.08),m,K,.01) for s in (-1,1)]; return g,M,ZU
def brille_(e=None):
    g = gelenk('Brille',e); m = mat('brille_f',(.20,.02,.14),.2); [ring((s*.20,0,0),.15,.030,m,g,(pi/2,0,0)) for s in (-1,1)]; schlauch([(-.06,0,.04),(0,-.02,.07),(.06,0,.04)],.022,m,g); [schlauch([(s*.34,0,.02),(s*.37,.25,.03),(s*.36,.45,-.04)],.018,m,g) for s in (-1,1)]; return g
def dachturbine(c): g,F,fl = turbine(c.A,(0,.62,2.78),1.0); [quader((s*.42,.15+.8*i,2.00),(.09,.09,.5),mat('chrom',(.5,.5,.52),.2),c.A,.01) for s in (-1,1) for i in (0,1)]; return g,F,fl
def test():
    """Corsa kriecht los. Innen: Rüdiger höchst konzentriert, draußen überholt Gisela mit dem Rollator."""
    P = stadt_(); linie(); D = DA['test']; c = Corsa(); U_ = eieruhr(c.A,(-.30,.10,1.83),.95); s1,s2 = satz('test',1),satz('test',2); G = gisela(True); RO = rollator(G.w); sp = Spur(n=12,funken=0); k = Kam(30); y = lambda t: -.045*max(0,t-.8)**2
    def u(t):
        Y = y(t); P(t,Y); c(-1.0,Y,t,.3*max(0,t-.8)); c.A.rotation_euler = (-.02*(t > .8)+.005*sin(t*37),.007*sin(t*29),0); sp(t,y,-1.0,0,.35,.4); [setattr(o,'scale',(.001,)*3) for L in sp.G for o in L]; U_.rotation_euler = (0,0,-2*t); inn = s1-.05 <= t < s2-.05; q = e(t,s1,s2-.2)
        gy = 5.6+1.0*(1-e(t,0,s1)) if t < s1 else mix((Y+4.4,0,0),(Y-1.1,0,0),(t-s1)/(s2-s1))[0]; gy = gy if t < s2 else Y-1.1-1.25*(t-s2); G.ort(1.25,gy,0,0); geh(G,t,2.1); [a.setze(((a.s*.42,0,1.16),(a.s*.52,-.14,1.05),(a.s*.34,-.36,1.14))) for a in G.arme]; G.K.rotation_euler = (0,0,-.9*e(t,s1+.5,s1+.9)*(1-e(t,s2-.1,s2+.3)))
        bl = e(t,s1+1.1,s1+1.4); c.F.K.rotation_euler = (.05,0,(.95*bl if inn else .30*(t < s1)+.55*(t >= s2)*(1-e(t,s2+.9,s2+1.2)))); z = c.innen(inn,(-.66,-1.06,-.28),(.22,.1,-.50))
        if inn: k(z[0],z[1],19-1*q,.02,.006,t)
        elif t < s1: k(mix((1.9,-9.4,2.0),(.9,-7.6,1.5),e(t,0,1.1)), mix((-.5,0,1.35),(-.6,0,1.4),e(t,0,1.1)), 29, .0, .004, t)
        else: k((.35,Y-6.2,1.35), (.1,Y,1.45), 27, .0, .004, t)
    return u
def auftritt():
    """Der BMW driftet quer neben Rüdiger, das Fenster ist unten. Standbild, Strahlen, Name."""
    P = stadt_(); linie(); D = DA['sultan']; s0 = satz('sultan'); tf = s0-.10; c = Corsa(); b = Bmw(); U_ = eieruhr(c.A,(-.30,.10,1.83),.95); ST = ueberstrahl(None,9.5); sp = Spur((.62,.45,.78),(.45,.10,1.0),44,24,2.4); F = flaeche((.2,-7.5,2.6),(-.9,-2.5,1.4),0,2.0,(1,.95,.9)); F.visible_glossy = False; k = Kam(30); yb = lambda t: -3.3+34*(1-raus(t,.25,tf)); gl = [quader((0,0,0),(.03,.02,.5),leucht('blinkstern',(1,.93,.7),25),None,0) for _ in (0,1)]
    def u(t):
        T_ = min(t,tf); q = raus(T_,.25,tf); P(T_,yb(T_)); dr = .55*sin(pi*q); b(-1.0,yb(T_),T_,26*(1-q),-1.02*e(T_,tf-.60,tf-.02)-dr*.3,0,.06*sin(q*pi)); c(1.75,1.1,T_,0,.10); U_.rotation_euler = (0,0,-2*T_); sp(T_,yb,-1.0,20,1-q**4)
        b.WS.hide_render = t > tf-.5; c.F.K.rotation_euler = (0,0,-.1-.75*e(T_,tf-.5,tf-.2)); b.haltung(e(t,tf-.15,tf+.12)); b.F.K.rotation_euler = (-.14*e(t,tf,tf+.2),0,.55*(1-e(T_,tf-.35,tf-.1))+1.05*e(T_,tf-.3,tf))
        p = raus(t,tf,tf+.16); a = 1-e(t,D-.20,D-.05); ST.location = (-.5,.4,1.6); ST.rotation_euler = (0,.35*t,0); ST.scale = (max(.001,p*a),)*3; F.data.energy = 120*p*a; b_ = math.exp(-((t-tf-.75)/.10)**2); bpy.context.view_layer.update(); kp = b.F.K.matrix_world@Vector((.16,-.52,.06)); [(setattr(o,'location',kp),setattr(o,'rotation_euler',(0,i*pi/2+.4+t*2,0)),setattr(o,'scale',(max(.001,b_),)*3)) for i,o in enumerate(gl)]
        z = raus(t,tf,tf+.14); kw = b.F.K.matrix_world.translation; na = (kw.x+.35,kw.y-2.35+.30*e(t,tf+.14,D),kw.z+.02); zi = (kw.x+.02,kw.y,kw.z-.16); F.location = (kw.x+.9,kw.y-2.6,kw.z+.9); F.rotation_euler = (kw-F.location).to_track_quat('-Z','Y').to_euler(); k(mix(mix((-.3,-11.6,1.9),(-.2,-10.6,1.7),e(t,0,tf)),na,z), mix((.1,0,1.45),zi,z), 29+5*z, -.05*p*a, .05*math.exp(-(t-tf)*7) if t >= tf else .006, t)
    return u
def halmfeld(x0, x1, y0, y1, n, h, seed, m):
    r = random.Random(seed); v,f = [],[]
    for _ in range(n):
        x,y = r.uniform(x0,x1),r.uniform(y0,y1); w = r.uniform(0,6.3); H = h*r.uniform(.6,1.2); c_,s_ = cos(w),sin(w); b = .3*H; i = len(v)
        for q,br in ((0,1),(.5,.8)): v += [(x+c_*b*q*q-s_*.022*br,y+s_*b*q*q+c_*.022*br,H*q),(x+c_*b*q*q+s_*.022*br,y+s_*b*q*q-c_*.022*br,H*q)]
        v.append((x+c_*b,y+s_*b,H)); f += [(i,i+1,i+3,i+2),(i+2,i+3,i+4)]
    return netz(v,f,m)
def maeher():
    """Rüdiger zieht den Motor an, der Corsa fräst eine Bahn durch die hohe Wiese."""
    stadt.licht(); wi = foto('m_wiese','leafy_grass',5.0,(.75,1.15,.40),.8,1.1,.4); quader((0,-60,-.1),(166,330,.2),wi,None,0); umland(70,False,8); luftdunst(); hm = material_halm(); N = Netze(); [N.q((-9+.9*i,-64,.55),(.14,.06,1.1),'creme') for i in range(0)]; N.fertig(None,0)
    y0 = -3.6; SG = [halmfeld(-1.05,1.05,y0-.8*(i+1),y0-.8*i,300,.85,i,hm) for i in range(46)]; [halmfeld(a,b,y0-38,y0+13,n,.85,90+j,hm) for j,(a,b,n) in enumerate(((1.15,7,11000),(-7,-1.15,11000),(7,16,7000),(-16,-7,7000)))]; quader((0,y0-12,.012),(2.2,62,.02),foto('m_bahn','leafy_grass',3.0,(1.5,1.9,.6),.4,1.3,.2),None,0); BL = busch((.95,.42,.04),5,120,.06); [(setattr(q,'location',(x,y,.2)),setattr(q,'scale',(1.1,)*3)) for x,y in ((-4,-9),(5,-14),(-6,-20),(4,-24),(7,-6)) for q,_ in (kopie(BL),)]; BL.location = (0,0,-50)
    c = Corsa(); g,M,ZU = motor(c.A); D = DA['maeher']; s1 = satz('maeher',1); ta = s1-.35; y = lambda t: -11.5*max(0,t-ta)**1.25; rn = random.Random(3); SC = [(quader((0,0,0),(.05,.012,.20),hm,None,0),rn.random(),rn.uniform(-1,1),rn.uniform(.5,1.3)) for _ in range(110)]; RA = [(kugel((0,0,0),1,dunst('abgas',(.30,.29,.28),.22)),i/12) for i in range(12)]; k = Kam(28)
    def u(t):
        Y = y(t); an = e(t,.95,1.1); fa = e(t,ta,ta+.3); c(0,Y,t,11*fa); z = e(t,.45,.65)-e(t,.70,1.0); w = an*.016; c.A.location.z += w*sin(t*75); c.A.rotation_euler = (.02*an*sin(t*61)-.03*fa,.02*an*sin(t*83),0); g.rotation_euler = (0,.05*an*sin(t*90),0); ZU.location = mix((.18,0,.72),(.34,.75,1.10),z); M.rotation_euler = (0,0,t*47*an); c.F.K.rotation_euler = (.22*(1-fa),0,.35*(1-fa)*sin(t*1.5))
        for i,o in enumerate(SG): o.scale = (1,1,1) if y0-.8*(i+.5) < Y-3.3 else (1,1,.07)
        for o,p,b,s_ in SC: r = (t/.75+p)%1; s = fa; o.location = (b*(.6+3.2*r),Y-2.7+6*r,.3+s_*(7.0*r-6.5*r*r)); o.rotation_euler = (9*r+p*6,7*r*b,p*9); o.scale = (max(.001,s*(1 if o.location.z > .05 else 0)),)*3
        for o,p in RA: r = (t/.7+p)%1; o.location = (-.60-.3*r,Y-1.1+2.2*r*fa,2.05+1.2*r); o.scale = (max(.001,an*(.10+.34*r)*(1-r)**.5),)*3
        q = e(t,ta-.2,ta+.5); k(mix((-2.2,-7.9,1.9),(-3.6,Y-7.6,4.9),q), mix((0,-.8,1.55),(.2,Y+1.2,1.15),q), 28, .03*sin(t*2)*q, .004+.016*fa, t)
    return u
def material_halm():
    from material import blattmat; return blattmat('halm_h',(.20,.38,.05))
def dosen(e=None, ort=(0,0,0)):
    g = gelenk('Dose',e,ort); zylinder((0,0,0),.085,.30,mat('dose_f',(.10,.85,.35),.18),g,bevel=.015); [zylinder((0,0,z),.075,.015,mat('chrom',(.5,.5,.52),.2),g) for z in (-.155,.155)]; netz([(-.045,-.088,.02),(.015,-.090,.11),(.0,-.090,.025),(.05,-.088,.025),(-.015,-.090,-.10),(.0,-.090,-.005)],[(0,1,2),(3,4,5),(0,2,5),(2,3,5)],mat('dunkel',DUNKEL,.15),g); return g
def dose():
    """Sultan kippt Dosen in den Tank, der BMW bekommt Herzklopfen und hüpft."""
    P = stadt_(((1,-12,10),(-1,-12,10))); b = Bmw('RÜD 56',False); D = DA['dose']; s1 = satz('dose',1); S = sultan(1.06); dz = dosen(); rn = random.Random(5); DL = [dosen() for _ in range(9)]; [(setattr(o,'location',(-rn.uniform(1.3,3.2),-rn.uniform(1.5,4.0),.09 if i%3 else .16)),setattr(o,'rotation_euler',(pi/2 if i%3 else 0,0,rn.uniform(0,6)))) for i,o in enumerate(DL)]; TR = [(kugel((0,0,0),(.022,.022,.05),leucht('saft',(.25,1,.35),2.5)),i/9) for i in range(9)]; kl = quader((1.08,1.52,.96),(.03,.26,.24),mat('dunkel',DUNKEL,.15),b.A,.03); dk = quader((1.19,1.34,.96),(.22,.03,.24),mat('lack_bmw',(.012,.008,.022),.10),b.A,.02); H_ = leucht('herz',(1,.03,.08),2.4)
    def herz(): g = gelenk('Herz'); [kugel((x*.11,0,.06),(.15,.10,.15),H_,g) for x in (-1,1)]; netz([(-.245,0,.02),(.245,0,.02),(0,0,-.30),(0,-.09,0),(0,.09,0)],[(0,2,3),(3,2,1),(0,4,2),(4,1,2)],H_,g); return g
    HE = [(herz(),i) for i in range(6)]; k = Kam(30)
    def u(t):
        P(t,0); f = max(0,t-s1+.1); an = e(t,s1-.15,s1+.25); ph = 2*pi*(2.2*f+1.1*f*f); puls = max(0,sin(ph))**3; hu = .34*an*abs(sin(ph/2)) if t > s1 else 0; b(0,0,t,0,pi,.05*an*sin(ph/2+1),.07*an*sin(ph/2),hu); b.A.scale = (1+.07*puls*an,1+.03*puls*an,1+.10*puls*an); b.glut_.scale = (1,1,1)
        S.ort(-2.35,-1.05,0,-.95); S.steh() if hasattr(S,'steh') else 0; ho = 1-e(t,s1-.35,s1-.1); S.arme[0].setze(armmix(((-.36,0,1.46),(-.62,-.24,1.14),(.24,-.50,1.24)),((-.36,0,1.46),(-.50,-.42,1.42),(-.20,-.78,1.36)),ho)); S.arme[1].setze(armmix(((.36,0,1.46),(.62,-.24,1.14),(-.24,-.44,1.15)),((.36,0,1.46),(.60,-.10,1.2),(.46,-.20,.98)),ho)); S.K.rotation_euler = (.14*ho-.14*(1-ho),0,.55*(1-ho)); bpy.context.view_layer.update(); p = S.w.matrix_world@Vector((-.16,-.86,1.42)); fl = e(t,s1-.35,s1-.05); dz.location = p if fl <= 0 else (p.x-1.2*fl,p.y-1.0*fl,p.z+.6*fl-1.7*fl*fl); dz.rotation_euler = (0,2.05*ho,.3+6*fl)
        for o,r0 in TR: r = (t*2.2+r0)%1; o.location = (p.x+.16+.42*r,p.y-.06-.12*r,p.z-.02-.52*r*r-.05*r); o.scale = (.03,.03,.07) if ho > .9 and t > .2 else (.001,)*3
        for o,i in HE: r = ((t-s1)*.9+i/6)%1; o.location = (-.9+1.8*((i*37)%6)/5,-.3+.3*i%2,1.3+1.9*r); v = an*min(1,r*6)*(1-r)**.3; o.scale = (max(.001,v*(1.5+.8*puls)),)*3; o.rotation_euler = (0,.25*sin(t*6+i),0)
        q = e(t,s1-.3,s1+.15); k(mix((-3.9,-6.3,1.75),(-3.3,-8.3,1.9),q), mix((-1.15,-1.0,1.25),(-.55,-.4,1.35),q), 29, .0, .004+.02*puls*an, t)
    return u
def rollfeld(luecke=True):
    """Flughafen: Flugzeug von vorn, rechts fehlt das Triebwerk."""
    stadt.licht(); quader((0,-20,-.1),(166,230,.2),foto('rollf','concrete_pavers',5.0,(.95,.93,.90),.4,1.25,.3),None,0); umland(70,False,8); luftdunst(); [quader((x,-20,.01),(.35,200,.01),farbe('gelb'),None,0) for x in (-4.5,)]; G = flieger(); G.location = (2.5,27,4.05); m = farbe('metall'); r = mat('reifen',(.02,.02,.024),.8)
    for x,y in ((0,-11),(-2.6,2),(2.6,2)): zylinder((x,y,-2.6),.16,1.9,m,G); [zylinder((x+s*.32,y,-3.55),.50,.30,r,G,(0,pi/2,0),.08) for s in (-1,1)]
    if luecke:
        for o in list(G.children):
            if abs(o.location.x-5.6) < .01: bpy.data.objects.remove(o)
        quader((5.6,-.6,-.75),(.16,1.6,.5),m,G,.03); [schlauch([(5.6+.15*i,-1.0,-.9),(5.5+.3*i,-1.2,-1.5),(5.35+.5*i,-1.1,-2.0-.2*i)],.05,farbe(f),G) for i,f in enumerate(('rot','gelb','blau'))]
    return G
def turbine_():
    G = rollfeld(); c = Corsa(); tg,F,fl = dachturbine(c); D = DA['turbine']; s1 = satz('turbine',1); k = Kam(28); FU = [(kugel((0,0,0),1,leucht('funke',(1,.55,.12),14)),i/16,random.Random(i).uniform(-1,1)) for i in range(16)]; AU_ = statist((1,.25,.02),(.42,.38,.34),dick=1.1,hose=(.80,.20,.02))
    def u(t):
        q = raus(t,0,.75); c(-.6,7.5*(1-q),t,9*(1-q),.10); F.rotation_euler = (0,3*t*t*6,0); fl(t,.0 if t < s1 else .35*e(t,s1,s1+.5)); c.F.K.rotation_euler = (-.05,0,-.15+.75*(e(t,s1-.3,s1)-e(t,s1+1.1,s1+1.4))); c.F.strähne.rotation_euler = (-.3*min(1,t/2)+.15*sin(t*30),0,0); AU_.ort(7.3,23.8,0,-.15); AU_.K.rotation_euler = (-.45,0,.25*sin(t*3)); [a.setze(((a.s*.42,0,1.16),(a.s*.72,-.10,1.50),(a.s*.30,-.10,2.0))) for a in AU_.arme]
        for o,p,b in FU: r = (t*1.7+p)%1; o.location = (8.1+.6*b*r,25.5-.3*r,2.6-2.4*r*r); o.scale = (.05*(1-r),)*3
        z = e(t,s1-.30,s1+.25); k(mix((-3.4,-9.4,1.7),(3.0,-3.0,1.9),z), mix((-.5,0,2.6),(7.5,24.5,3.0),z), 27+33*z, .0, .006, t)
    return u
def feuerkulisse():
    strasse(46,-165); A = autos(); parker(A,[(j,3.35,30-j*7.0,0) for j in range(7)]+[(j+2,-3.35,33-j*6.4,pi) for j in range(7)]); weg(A); c = Corsa(); g,F,fl = dachturbine(c); return c,lambda t: (c(-.2,-5.6,t,0),setattr(c.A,'rotation_euler',(.008*sin(t*71),.008*sin(t*83),0)),F.__setattr__('rotation_euler',(0,t*30,0)),fl(t,.5,2.4))
def los():
    """Start. Brille und Klorolle bleiben in der Luft stehen und kommen später nach."""
    P = stadt_(((1,-13,2),)); linie(); c = Corsa(); tg,F,fl = dachturbine(c); b = Bmw('RÜD 56'); D = DA['los']; s0,s1 = satz('los'),satz('los',1); tk = s0-.12; tz = s1+.62; BR = brille_(); KR = gelenk('Rolle2'); zylinder((0,0,0),.13,.20,mat('haekel',(1,.35,.55),.9),KR); kugel((0,0,.12),(.12,.12,.10),mat('haekel',(1,.35,.55),.9),KR); GS = [quader((0,0,0),(.34,1,.02),glut('strasse_gl',(1,.25,.03),5),None,0) for _ in range(2)]; DR = [welle_ring() for _ in range(2)]; sp = Spur(n=60,hinten=2.0); rn = random.Random(2); PA = [(quader((0,0,0),(.22,.30,.008),mat('papier',(.90,.88,.82),.9),None,0),rn.uniform(-3,3),rn.uniform(-3,5),rn.uniform(.5,1.5)) for _ in range(18)]; k = Kam(27); yc = lambda t: 0 if t < tk else -60*(t-tk)-260*(t-tk)**2
    def u(t):
        Y = max(-400,yc(t)); P(min(t,tk),0); d = t-tk; an = e(t,.1,tk); c(1.15,Y,t,0 if d < 0 else 60); c.A.location.z += .02*an*sin(t*80)*(d < 0); c.A.rotation_euler = (.05*an if d < 0 else -.06,.012*sin(t*70)*an,0); F.rotation_euler = (0,9*t*t,0); fl(t,.15+.5*an if d < 0 else 1.6,2.4 if d < 0 else 5); c.F.K.rotation_euler = (0,0,-.35*(1-e(t,tk-.5,tk-.2))); b(-1.15,0,t,0); b.F.K.rotation_euler = (-.10,0,.30-.75*e(t,tk+.10,tk+.30)+.6*e(t,tz,tz+.2))
        sp(t,lambda q: max(-60,yc(q)) if q > tk-.9 else 300,1.15,40,1 if 0 < d < 1.1 else .0); L = min(160,max(.01,-yc(t))) if d > 0 else .01; [(setattr(o,'location',(1.15+x*.93,1.4-L/2,.03)),setattr(o,'scale',(max(.001,1-.55*e(d,.6,1.8)) if d > 0 else .001,L,1))) for o,x in zip(GS,(-1,1))]; [druck(o,t,tk+.05*i,(1.15,.5-1.0*i,1.4),3.6,.4,(pi/2,0,0)) for i,o in enumerate(DR)]
        for o,x,y,h in PA: r = max(0,min(1,d/1.9)); o.location = (x,y-3.0*r,.04+h*(7*r-6.6*r*r)) if 0 < r < 1 else (0,0,-9); o.rotation_euler = (8*r*h,5*r,x*r*3)
        z = max(0,t-tz); zy = -40*z*z-90*z**3; ze = e(t,tk+.02,tk+.10); w = .05*sin((t-tk)*3); BR.location = (1.15+c.fx,-.05+zy,1.62+w) if d > 0 else (0,0,-9); BR.rotation_euler = (.10*sin(t*4),.06*sin(t*3),.0); KR.location = (.80,1.5+zy*.9,1.5+.05*sin(t*3.6)) if d > 0 else (0,0,-9); BR.scale = (1.0,)*3; KR.scale = (1.3,)*3
        q = e(t,tk+.25,tk+.9); k(mix((3.7,-7.9,1.6),(2.45,-3.9,1.75),q), mix((.25,0,2.0),(.35,.3,1.65),q), 26+4*q, .0, .004+.012*an*(d < 0)+(.11*math.exp(-d*5) if d >= 0 else 0), t)
    return u
class Fahrt:
    """Kopf an Kopf durch die Stadt. f(t, dc, db): dc/db = Vorsprung(t) von Corsa und BMW (negativ = weiter vorn). f.Y(t) = Mitte des Rennens."""
    def __init__(s, v=42, y0=36, xc=1.25, xb=-1.25):
        s.v,s.y0,s.xc,s.xb = v,y0,xc,xb; s.P = stadt_(((1,-200,60),(-1,-200,60))); s.c = Corsa(); s.tg,s.TF,s.fl = dachturbine(s.c); s.b = Bmw('RÜD 56'); s.s1,s.s2 = Spur(),Spur((.62,.45,.78),(.45,.10,1.0)); s.FL = flaeche((0,0,-50),(0,1,-50),0,1.6,(1,.82,.66))
    def Y(s, t): return s.y0-s.v*t
    def __call__(s, t, dc=lambda t: 0, db=lambda t: 0, flamme=3.4, an=1):
        Y = s.Y(t); s.yc,s.yb = Y+dc(t),Y+db(t); s.P(t,Y); s.c(s.xc,s.yc,t,s.v,.012*sin(t*5)); s.b(s.xb,s.yb,t,s.v,.012*sin(t*6+1)); s.c.A.rotation_euler = (-.012,.010*sin(t*9),0); s.b.A.rotation_euler = (-.010,.008*sin(t*8+2),0); s.TF.rotation_euler = (0,t*60,0); s.fl(t,1,flamme); s.s1(t,lambda q: s.Y(q)+dc(q),s.xc,s.v,an); s.s2(t,lambda q: s.Y(q)+db(q),s.xb,s.v,an); s.c.F.strähne.rotation_euler = (.4+.2*sin(t*47),0,0); s.aufheller((.3,Y-6.5,4.6),(0,Y,.9),190); return Y
    def aufheller(s, ort, ziel, energie=240):
        """Weiches Licht, das mit der Kamera mitfährt, damit der schwarze Wagen Form bekommt."""
        s.FL.location = ort; s.FL.rotation_euler = (Vector(ziel)-Vector(ort)).to_track_quat('-Z','Y').to_euler(); s.FL.data.energy = energie
    def innen(s, wer, an, *a): (s.c if wer == 'c' else s.b).innen(False) if not an else None; return (s.c if wer == 'c' else s.b).innen(an,*a) if an else None
def schnitt_(t, *zeiten):
    """Nummer der laufenden Einstellung innerhalb einer Szene."""
    Kam.nr = sum(t >= z for z in zeiten); return Kam.nr
def greif(W, q, punkt, zz=None):
    """Rechte Hand vom Lenkrad zum Punkt im Wagen. q = 0..1"""
    F = W.F.w; f = F.scale[0]; punkt = (punkt[0],punkt[1]+.075,punkt[2]-.015); h = tuple((punkt[i]-F.location[i])/f for i in range(3)); a = W.F.arme[0]; lk = ((-.38,-.02,1.26),(-.62,-.40,1.12),(-.27,-.80,1.40)); a.setze(armmix(lk,((-.38,-.02,1.26),(-.66,-.34,1.06),h),q))
def hebelblick(k, W, t, w=.010, zoom=0, dx=0):
    if not hasattr(W,'LH'): W.LH = flaeche((.45,.15,1.42),(.02,-.30,.80),32,.35,(1,.80,.62)); W.LH.parent = W.A
    p,z = W.blick('hebel'); k(mix(p,z,.10+zoom),z,20,.03*sin(t*3)+dx,w,t)
def rad_nah(k, x, y, seite, t, vorn=True, dist=1.75, w=.02):
    """Ganz tief neben dem Rad, Fahrbahn rast durch."""
    yr = y+(-1.45 if vorn else 1.55); k((x+seite*dist,yr-2.3,.36),(x+seite*.8,yr+.10,.66),21,.05*seite,w,t)
def blick():
    """Gleichauf. Sultan dreht langsam den Kopf, Rüdiger schaut zurück. Keiner verzieht das Gesicht."""
    f = Fahrt(30,30); k = Kam(28); D = DA['blick']; s0,s1 = satz('blick'),satz('blick',1); z1 = s0+.05; z2 = s1-.05; z3 = D-.95; GL = quader((0,0,0),(.03,.02,.34),leucht('blinkstern',(1,.93,.7),25),f.b.A,0)
    def u(t):
        Y = f(t,lambda q: .15*sin(q*2),lambda q: -.35+.15*sin(q*2.3)); n = schnitt_(t,z1,z2,z3); f.b.haltung(0); f.b.F.K.rotation_euler = (-.14,0,-.05+1.05*e(t,z1+.25,z1+1.0)); f.c.F.K.rotation_euler = (.02,0,-1.0*e(t,z2+.15,z2+.6)); GL.scale = (.001,)*3; f.c.innen(n == 2); f.b.innen(n in (1,3))
        if n == 0: k(mix((-.5,Y-8.6,.62),(.35,Y-6.6,.72),e(t,0,z1)),(0,Y,1.05),24,.04*sin(t*3),.016,t)
        elif n == 1:
            p,z = f.b.innen(True,(-.60,-1.00,-.34),(-.02,0,-.52)); k(mix(p,z,.12*e(t,z1,z2)),z,20,.02,.006,t); b_ = math.exp(-((t-z1-1.15)/.12)**2); GL.location = (f.b.fx+.12,f.b.fy-.34,1.22); GL.scale = (b_+.001,)*3; GL.rotation_euler = (0,t*3,0)
        elif n == 2: p,z = f.c.innen(True,(-.52,-.98,-.34),(-.04,0,-.52)); k(mix(p,z,.14*e(t,z2,z3)),z,20,-.02,.010,t)
        else: f.b.F.K.rotation_euler = (-.20,0,1.0-.95*e(t,z3+.1,z3+.5)); p,z = f.b.innen(True,(-.34,-.80,-.42),(0,0,-.47)); k(p,z,22,.03,.006,t)
    return u
def gang2():
    """Hand an den Hebel, Hinterrad qualmt, der BMW springt nach vorn."""
    f = Fahrt(40); H = abtrennen(f.b.D['Plastic'][0],(-.02,-.42,.788),(.12,-.26,.95)); D = DA['gang2']; s0,s1 = satz('gang2'),satz('gang2',1); tg = s0+1.15; z1 = tg+.18; z2 = s1-.05; k = Kam(28); ST = Spur((.80,.74,.72),(.45,.10,1.0),60,0,1.0); db = lambda q: -3.2*raus(q,z2+.1,z2+1.1); [setattr(o,'scale',(.001,)*3) for L in ST.G for o in L]
    def u(t):
        Y = f(t,lambda q: 0,db); n = schnitt_(t,z1,z2); g = e(t,tg-.07,tg+.03); H.location = (0,-.07*g,-.02*g); f.b.haltung(0); greif(f.b,e(t,s0+.35,s0+.95),(.05,-.335-.07*g,.935-.01*g)); f.b.F.K.rotation_euler = (-.16,0,.1); f.b.innen(n == 0); ST(t,lambda q: f.Y(q)+db(q),f.xb,40,1.1*(n > 0),.9); [setattr(o,'scale',(.001,)*3) for L in ST.G for o in L]
        if n == 0: hebelblick(k,f.b,t,.006+stoss(t,tg,.03),.12*e(t,0,tg))
        elif n == 1: (rad_nah(k,f.xb,f.yb,-1,t,False,2.3,.03),f.aufheller((f.xb-2.6,f.yb+.6,1.9),(f.xb-1,f.yb+1.5,.9),70))
        else: k((.25+.3*sin(t),Y-11.6+1.2*e(t,z2,D),.60),(-.35,f.yb+1.0,1.10),29,.07*sin(t*2.2),.02+stoss(t,z2+.1,.06),t)
    return u
def blinker(W, x):
    o = [kugel((x*k_,y,z),(.05,.16,.06),leucht('blink_gr',(1,.40,.02),22),W.A) for k_,y,z in ((1,-1.98,.93),(1,2.05,1.12),(1.06,-.95,.92))]; L = bpy.data.lights.new('Bl','POINT'); L.energy = 0; L.color = (1,.45,.05); q = bpy.data.objects.new('Bl',L); bpy.context.scene.collection.objects.link(q); q.parent = W.A; q.location = (x*1.5,0,.9); return lambda t: (an := (t*2.6)%1 < .55, [setattr(j,'hide_render',not an) for j in o], setattr(L,'energy',160*an))
def gang3():
    """Rüdiger schaltet wie beim Einparken, blinkt und zieht vorbei."""
    f = Fahrt(42); f.c.rt = 0; D = DA['gang3']; s0,s1 = satz('gang3'),satz('gang3',1); tg = s0+1.05; z1 = tg+.22; z2 = s1-.10; k = Kam(28); bl = blinker(f.c,-.93); B2 = [o for o in f.c.SHO]; dc = lambda q: 2.6-7.4*e(q,z1-.1,D)
    def u(t):
        Y = f(t,dc,lambda q: -.6); n = schnitt_(t,z1,z2); g = e(t,tg-.08,tg+.03); [setattr(o,'location',(.02*g,-.06*g,0)) for o in B2]; f.c.haltung(0); greif(f.c,e(t,s0+.25,s0+.85),(.01+.02*g,-.235-.06*g,.885)); f.c.F.K.rotation_euler = (.05,0,-.1); f.b.F.K.rotation_euler = (-.1,0,.1+.7*e(t,z2+.4,z2+.9)); f.c.innen(n == 0); bl(t) if t > z1-.2 else bl(.9/2.6)
        if n == 0: hebelblick(k,f.c,t,.008+stoss(t,tg,.03),.12*e(t,0,tg))
        elif n == 1: k((3.7,f.yc-2.9+2.2*e(t,z1,z2),.75),(.4,f.yc+.5,1.05),22,-.05,.022,t)
        else: q = e(t,z2,D-.3); k(mix((-.15,f.yc-5.6,.85),(-.9,f.yc-4.1,1.0),q),mix((.9,f.yc+.5,1.05),(.55,f.yc-.4,1.0),q),27,.05,.016,t)
    return u
def gang4():
    """Zack, vierter. Dahinter rollt sich die Straße samt Mittelstreifen auf."""
    f = Fahrt(40,34); H = abtrennen(f.b.D['Plastic'][0],(-.02,-.42,.788),(.12,-.26,.95)); D = DA['gang4']; s0,s1 = satz('gang4'),satz('gang4',1); tg = s0+.85; z1 = tg+.20; z2 = s1+.15; W = gelenk('Walze'); as_ = foto('walze_as','worn_asphalt',3.0,(.9,.9,.95),.6,1.0,.3); R_ = 3.1; v = f.v; zylinder((0,0,0),R_,11.0,as_,W,(0,pi/2,0),.0); [quader((0,(R_+.02)*cos(a),(R_+.02)*sin(a)),(.18,.06,1.3),farbe('strich'),W,0,(a,0,0)) for a in [2*pi*i/6 for i in range(6)]]; sg = mat('dunkel',DUNKEL,.15)
    for s in (-1,1): [ring((s*5.52,0,0),r,.10,sg if i%2 else farbe('strich'),W,(0,pi/2,0)) for i,r in enumerate((.5,1.0,1.5,2.0,2.5,3.0))]
    er = quader((0,0,0),(11.0,160,.03),mat('erdreich',(.16,.08,.035),.95),None,0); rn = random.Random(6); BR_ = [(quader((0,0,0),(rn.uniform(.2,.6),rn.uniform(.2,.5),.12),as_,None,.01),rn.random(),rn.uniform(-1,1),rn.uniform(.5,1.2)) for _ in range(34)]; ST = Spur((.50,.38,.28),n=50,funken=0,hinten=0); k = Kam(25); db = lambda q: -1.0-2.6*raus(q,tg,tg+1.0)+2.0*e(q,z2,D)
    def u(t):
        Y = f(t,lambda q: 0,db); n = schnitt_(t,z1,z2); g = e(t,tg-.07,tg+.03); H.location = (0,-.07*g,-.02*g); f.b.haltung(0); greif(f.b,e(t,s0+.10,s0+.60),(.05,-.335-.07*g,.935-.01*g)); f.b.innen(n == 0); w = Y+15-3.0*e(t,z1,D); W.location = (0,w,R_*.96); W.rotation_euler = (v*t/R_,0,0); er.location = (0,w+80,.03); ST(t,lambda q: f.Y(q)+13.0,0,v,1,4.5); [setattr(o,'scale',(.001,)*3) for L in ST.G for o in L]
        for o,p,x,h in BR_: r = (t/.9+p)%1; o.location = (5.0*x,w-2.5+5*r,1.0+h*(9*r-8.5*r*r)); o.rotation_euler = (9*r+p*5,6*r,4*r)
        f.c.F.K.rotation_euler = (.04,0,-.2); f.b.F.K.rotation_euler = (-.14,0,.1)
        if n == 0: hebelblick(k,f.b,t,.008+stoss(t,tg,.04),.14*e(t,0,tg))
        elif n == 1: k((.35*sin(t*1.7),Y-9.4,1.25),(.0,Y+3,2.15),23,.05*sin(t*2.3),.022,t)
        else: k(mix((-4.6,Y-4.5,3.9),(-3.9,Y-9.0,2.2),e(t,z2,D)),(.3,Y+5.5,1.9),20,-.06,.024,t)
    return u
def gang5():
    """Der fünfte Gang ist eingestaubt und voller Spinnweben."""
    f = Fahrt(42); D = DA['gang5']; s0,s1 = satz('gang5'),satz('gang5',1); tg = s0+1.30; z1 = s1+.10; z2 = z1+1.05; k = Kam(28); w = mat('spinnweb',(.85,.85,.88),.9); A = f.c.A; rn = random.Random(4); KN = (.01,-.235,.86); EN = [(-.16,-.42,.74),(.16,-.44,.76),(-.14,-.05,.66),(.13,-.02,.66),(-.02,-.50,1.02),(-.20,-.24,.70),(.18,-.22,.70)]; NZ = [schlauch([KN,mix(KN,q,.5)[:2]+(mix(KN,q,.5)[2]-.02,),q],.0022,w,A) for q in EN]+[schlauch([mix(KN,q,f_) for q in EN[:4]],.0018,w,A) for f_ in (.3,.5,.7)]
    SP = gelenk('Spinne',A); kugel((0,0,0),(.016,.020,.014),mat('dunkel',DUNKEL,.15),SP); [schlauch([(0,0,0),(s*.022,.01*i-.015,.014),(s*.036,.014*i-.02,-.008)],.002,mat('dunkel',DUNKEL,.15),SP) for s in (-1,1) for i in range(4)]
    DU = [(quader((0,0,0),(.011,.002,.008),mat('staubschicht',(.55,.51,.45),.98),A,0),rn.uniform(-1,1),rn.uniform(-1,1),rn.uniform(.3,1)) for _ in range(90)]; dc = lambda q: 1.6-5.5*raus(q,z2,D); S_ = [kugel((KN[0]+rn.uniform(-.05,.05),KN[1]+rn.uniform(-.05,.05),KN[2]-.01+rn.uniform(-.03,.02)),.022,mat('staubschicht',(.55,.51,.45),.98),A) for _ in range(9)]
    def u(t):
        Y = f(t,dc,lambda q: -1.2,3.4+2.2*e(t,z2,z2+.3)); n = schnitt_(t,z1,z2); g = e(t,tg-.10,tg+.04); q = e(t,s0+.55,s0+1.15); [setattr(o,'location',(.03*g,-.06*g,0)) for o in f.c.SHO]; f.c.haltung(0); greif(f.c,q,(.01+.03*g,-.235-.06*g,.885)); weg_ = t > s0+1.10; [setattr(o,'hide_render',weg_) for o in NZ+S_]; SP.location = mix((-.06,-.33,.84),(-.34,-.52,.98),e(t,s0+.85,s0+1.35)); r = max(0,t-s0-1.05)
        for o,a,b,h in DU: q_ = raus(r,0,.9); o.location = (KN[0]+a*.34*q_,KN[1]+b*.26*q_,KN[2]-.03+.34*h*q_-.10*r*r); o.rotation_euler = (r*4*a,r*5*b,a*6); o.scale = (1 if 0 < r < 2.2 else .001,)*3
        f.c.innen(n in (0,1)); f.c.F.K.rotation_euler = (.10*(1-e(t,z1+.2,z1+.5)),0,-.15+.10*e(t,z1+.3,z1+.6))
        if n == 0: hebelblick(k,f.c,t,.006+stoss(t,tg,.04),.20*e(t,0,tg))
        elif n == 1: p,z = f.c.innen(True,(-.42,-.90,-.38),(0,0,-.50)); k(mix(p,z,.15*e(t,z1,z2)),z,21,.02,.012,t)
        else: k((3.3,f.yc+6.4-1.5*e(t,z2,D),.70),(.2,f.yc-1.0,1.5),21,-.06,.03+stoss(t,z2,.08),t)
    return u
def tacho(e, ort):
    """Rundes Zusatzinstrument auf dem Armaturenbrett, Blick nach hinten. Gibt (Gelenk, Nadel) zurück."""
    g = gelenk('Tacho',e,ort); d = mat('dunkel',DUNKEL,.15); w = leucht('tacho_w',(.95,.97,1),2.2); rt_ = leucht('tacho_r',(1,.08,.03),5); zylinder((0,0,0),.125,.06,d,g,(pi/2,0,0),.01); ring((0,.03,0),.122,.008,mat('chrom',(.5,.5,.52),.2),g,(pi/2,0,0)); zylinder((0,.031,0),.114,.002,mat('tacho_f',(.006,.006,.010),.4),g,(pi/2,0,0))
    for i in range(13): a = -2.2+4.4*i/12; quader((-.100*sin(a),.034,.100*cos(a)),(.005,.003,.020),rt_ if i > 9 else w,g,0,(0,-a,0))
    for i,tx in enumerate(('0','100','200','300','400')): a = -2.2+4.4*i/4; schrift(tx,(-.072*sin(a),.034,.072*cos(a)),.030,w,g,(pi/2,0,pi),.001)
    zylinder((0,-.01,-.13),.02,.06,d,g); N = gelenk('Nadel',g,(0,.040,0)); quader((0,0,.040),(.008,.004,.095),rt_,N,0); zylinder((0,0,0),.014,.008,d,N,(pi/2,0,0)); return g,N
def gang6():
    """Die Nadel dreht durch, fliegt weg, der Tacho hängt seine Kündigung raus. Sultan schaut kurz hin."""
    f = Fahrt(44); H = abtrennen(f.b.D['Plastic'][0],(-.02,-.42,.788),(.12,-.26,.95)); D = DA['gang6']; s0,s1 = satz('gang6'),satz('gang6',1); tg = s0+.90; z1 = tg+.20; z2 = D-.95; k = Kam(28); G,N = tacho(f.b.A,(.02,-.66,1.30)); ze = gelenk('Kuend',G,(0,.06,0)); quader((0,0,-.0),(.235,.004,.165),mat('papier',(.90,.88,.82),.9),ze,.002); schrift('ICH\nKÜNDIGE',(0,.005,0),.062,farbe('rot'),ze,(pi/2,0,pi),.001); tf = s1+.25; db = lambda q: .4-3.0*raus(q,tg,tg+1.2)
    def u(t):
        Y = f(t,lambda q: -.8,db); n = schnitt_(t,z1,z2); g = e(t,tg-.07,tg+.03); H.location = (0,-.07*g,-.02*g); f.b.haltung(0); greif(f.b,e(t,s0+.10,s0+.60)*(1-e(t,z1,z1+.3)),(.05,-.335-.07*g,.935-.01*g)); a = -2.2+3.4*e(t,z1-.1,z1+.35)+.10*sin(t*70)+26*max(0,t-z1-.35)**2; r = max(0,t-tf); N.rotation_euler = (0,-a if r == 0 else 9*r,0); N.location = (.25*r,.040+.9*r,1.1*r-2.4*r*r) if r < .8 else (0,0,-9); p_ = raus(t,s1+.45,s1+.70); ze.scale = (1,1,p_+.001); ze.rotation_euler = (0,.05*sin(t*6),0); ze.location = (0,.06,-.02*(1-p_)); G.rotation_euler = (0,.04*sin(t*55)*(t < tf)*(t > z1),0)
        f.b.innen(n > 0); f.b.F.K.rotation_euler = (-.10+.12*e(t,z2+.1,z2+.3),0,.0-.45*e(t,z2+.10,z2+.35)+.45*e(t,z2+.62,z2+.85)); M = f.b.A.matrix_world; w_ = lambda p: tuple(M@Vector(p))
        if n == 0: f.b.innen(False); hebelblick(k,f.b,t,.010+stoss(t,tg,.04),.14*e(t,0,tg))
        elif n == 1: bpy.context.view_layer.update(); z = e(t,z1,z2); k(w_(mix((-.05,.08,1.42),(-.02,-.08,1.37),z)),w_((.02,-.66,1.30)),30,.03*sin(t*5),.006+stoss(t,tf,.02),t)
        else: p,z = f.b.innen(True,(-.50,-.92,-.36),(-.02,0,-.50)); k(p,z,21,-.02,.010,t)
    return u
def gang7():
    """Der Hebel geht dahin, wo nur noch ein Klebezettel ist. Danach ist der Corsa ein Feuerstreif."""
    f = Fahrt(25,40); D = DA['gang7']; s0,s1 = satz('gang7'),satz('gang7',1); tg = s0+1.25; z1 = s1+.10; z2 = s1+1.55; k = Kam(28); Z = gelenk('Klebe',f.c.A,(-.07,-.40,.985)); Z.rotation_euler = (-.25,0,-.25); quader((0,0,0),(.15,.004,.15),mat('klebe_g',(1,.80,.12),.8),Z,.002); schrift('7',(0,.005,.0),.14,mat('dunkel',DUNKEL,.15),Z,(pi/2,0,pi),.001); DR = [welle_ring() for _ in range(3)]; GS = [quader((0,0,0),(.34,1,.02),glut('strasse_gl',(1,.25,.03),5),None,0) for _ in range(2)]; dc = lambda q: 1.2-3*max(0,q-z1)-17*max(0,q-z1-.25)**2; FU = [(kugel((0,0,0),.010,leucht('funke',(1,.55,.12),14),f.c.A),random.Random(i).uniform(-1,1),random.Random(i+50).uniform(.2,1)) for i in range(14)]
    def u(t):
        Y = f(t,lambda q: max(-130+f.v*q-f.y0,dc(q)),lambda q: -.6,3.4+5*e(t,z1,z1+.3)); n = schnitt_(t,z1,z2); g = e(t,tg-.35,tg-.05); g2 = raus(t,tg,tg+.10); d = (-.13*g-.05*g2,-.05*g-.04*g2,.02*g); [setattr(o,'location',d) for o in f.c.SHO if 'material.006' not in o.name]; f.c.haltung(0); greif(f.c,e(t,s0+.20,s0+.75),(.01+d[0],-.235+d[1],.885+d[2])); f.c.F.K.rotation_euler = (.03,0,-.1); f.b.F.K.rotation_euler = (-.1,0,.9*(1-e(t,z1+.5,z1+.9))); f.c.innen(n == 0)
        for o,a,h in FU: r = max(0,t-tg); o.location = (-.13+a*.5*r,-.33+.35*h*r,.84+1.0*h*r-2.2*r*r); o.scale = (1 if 0 < r < .5 else .001,)*3
        L = min(120,max(.01,-dc(t)+2)) if t > z1+.25 else .01; [(setattr(o,'location',(f.xc+x*.93,f.yc+1.4+L/2,.03)),setattr(o,'scale',(1 if L > .1 else .001,L,1))) for o,x in zip(GS,(-1,1))]; [druck(o,t,z1+.25+.07*i,(f.xc,f.yc+1.5*i,1.3),4.0,.45,(pi/2,0,0)) for i,o in enumerate(DR)]
        if n == 0: hebelblick(k,f.c,t,.006+stoss(t,tg,.05),.14*e(t,0,tg),0)
        elif n == 1: k((3.6,Y-4.6,.70),(.3,Y+.2-1.2*e(t,z1+.25,z1+.6),1.25),20,-.06,.02+stoss(t,z1+.25,.13),t)
        else: k((-.25,Y+8.2,2.7),(.45,Y-14,1.0),27,.03,.028,t)
    return u
def bremsen():
    """Beide schauen sich kurz an. Dann rutschen sie, was das Zeug hält."""
    P = stadt_(((1,-200,60),(-1,-200,60))); c = Corsa(); tg_,F,fl = dachturbine(c); b = Bmw('RÜD 56'); D = DA['bremsen']; s0 = satz('bremsen'); z1 = s0+.25; z2 = z1+.85; z3 = D-.35; sp = Spur((.74,.70,.68),(1,.30,.04),60,30,-1.2); sb = Spur((.66,.56,.74),(.45,.10,1.0),60,30,-1.2); k = Kam(28); v = 30; yk = lambda t: -2+v*(z2-t) if t < z2 else -2-16*raus(t,z2,z3)
    def u(t):
        n = schnitt_(t,z1,z2); Y = yk(t); q = e(t,z2,z3-.2); br = t > z2; P(t,Y); wi = .10*sin(t*16)*(1-q)*br; c(1.30,Y,t,v*(1-q),wi,-.07*br*(1-e(t,z3,z3+.3)),0); b(-1.5,Y-1.0*q,t,v*(1-q),-1.25*e(t,z2+.1,z3-.1),-.03*br*(1-q),.05*br*(1-q)); F.rotation_euler = (0,t*40*(1-.8*q),0); fl(t,1-.96*q,3.0); [s_(t,yk,x,v,1.5*(1-e(t,z3-.1,z3+.3)) if br else .6) for s_,x in ((sp,1.3),(sb,-1.5))]; b.haltung(0); c.haltung(e(t,z1+.1,z1+.3) if n == 1 else .0)
        c.F.K.rotation_euler = (.05,0,-.05-.95*(e(t,.1,.4)-e(t,z1+.55,z1+.75))); b.F.K.rotation_euler = (-.12,0,.95*(e(t,.15,.45)-e(t,z1-.2,z1+.1))); c.innen(n == 1); b.innen(n == 0)
        if n == 0: p,z = b.innen(True,(-.55,-.98,-.35),(-.02,0,-.50)); k(p,z,20,.02,.010,t)
        elif n == 1: p,z = c.innen(True,(-.50,-.96,-.35),(-.02,0,-.50)); k(p,z,20,-.02,.014,t)
        else: k(mix((.25,-27.5,.60),(.1,-26.6,.95),q),(-.1,mix((0,Y,0),(0,Y-.3,0),q)[1],1.05),29,.05*sin(t*3)*(1-q),.02+.05*math.exp(-((t-z3+.1)/.12)**2),t)
    return u
def pointe():
    """Der Blitzer spuckt den Strafzettel aus, Schwenk auf Sultans Kennzeichen."""
    P = stadt_(((1,-9,6),(-1,-9,6))); c = Corsa(); tg,F,fl = dachturbine(c); b = Bmw('RÜD 56'); D = DA['pointe']; s0,s1 = satz('pointe'),satz('pointe',1); B_ = gelenk('Blitzer',None,(-3.1,-.6,0)); zylinder((0,0,1.0),.08,2.0,mat('mast',(.05,.055,.07),.4),B_); K = gelenk('BK',B_,(0,0,2.45)); quader((0,0,0),(.70,.60,1.05),mat('blitzkasten',(.95,.30,.04),.35),K,.07); [kugel((0,-.30,o),(.17,.06,.17),mat('linse',(.02,.05,.08),.05) if o < 0 else leucht('blitzlicht',(1,.97,.9),30),K) for o in (.24,-.16)]; quader((.35,0,-.38),(.05,.44,.06),mat('dunkel',DUNKEL,.15),K,0)
    ZT = [gelenk('Zettel%d'%i) for i in range(16)]; w = mat('papier',(.90,.88,.82),.9); [(quader((0,0,0),(.24,.40,.012),w,g,0),quader((-.02,0,.010),(.05,.28,.004),farbe('rot' if i%4 == 0 else 'grau'),g,0)) for i,g in enumerate(ZT)]; te = .45; tx = quader((0,0,0),(1.25,.02,.34),w,None,.01); tt = schrift('BUSSGELD 9.800 €',(0,-.014,-.04),.135,farbe('rot'),tx); LI_ = flaeche((-2.4,-5,3.0),(-1.3,0,2),0,1,(1,.98,.92)); k = Kam(28)
    weg_ = lambda s: mix(mix((-2.70,-.6,2.07),(-1.95,-.35,2.15),min(1,s*2.2)),(-1.30,-.75-1.6*max(0,s-.45),1.86-1.0*max(0,s-.45)*1.3),max(0,min(1,(s-.3)*1.4)))
    def u(t):
        P(t,0); c(-1.25,0,t,0,.05); b(1.30,-.5,t,0,-.12); fl(t,0); b.haltung(e(t,.3,.6)); b.F.K.rotation_euler = (-.16,0,-.15+.45*e(t,s0+.4,s0+.8)-.35*e(t,s1,s1+.3)); LI_.data.energy = 2600*math.exp(-((t-.18)/.05)**2); K.rotation_euler = (.12*math.exp(-max(0,t-te)*2)*sin(t*40)*(t > te),0,.35)
        q = e(t,te,s0+1.2)
        for i,g in enumerate(ZT): s = q*1.08-.062*i; p = weg_(max(0,s)); p2 = weg_(max(0,s)+.03); d = Vector(p2)-Vector(p); g.location = Vector(p)+Vector((0,0,.03*sin(i*1.7+t*5))); g.rotation_euler = d.to_track_quat('Y','Z').to_euler() if d.length > 1e-6 else (0,0,0); g.scale = (1,1,1) if s > 0 else (.001,)*3
        h = raus(t,s0+.7,s0+.95); tx.location = mix((-1.3,-1.9,1.5),(-1.25,-2.45,1.42),h); tx.scale = (max(.001,h),)*3; tx.rotation_euler = (-.15,.04*sin(t*6),.05); c.F.K.rotation_euler = (.45*e(t,s0+.6,s0+.9)*(1-e(t,s1+.5,s1+.8)),0,-.3*(1-e(t,s0+.4,s0+.7))+.85*e(t,s1+.5,s1+.8))
        z = e(t,s1-.30,s1+.15); z2 = e(t,s1+1.0,s1+1.35); k(mix(mix((-.5,-9.4,1.95),(-1.05,-4.9,.92),z),(1.15,-5.3,.86),z2), mix(mix((-.35,0,1.75),(-1.22,-2.6,.95),z),(1.30,-3.0,.95),z2), 27+2*z, .03*z, .003+stoss(t,.18,.03)+stoss(t,s1+.2,.02), t)
    return u
BAU = {'test':test,'sultan':auftritt,'knopf':nahe('knopf',(1.0,-4.6,0),.05,0,lambda: (stadt_(((-1,-8,6),)),linie(),Corsa(fahrer=False)(-1.3,.2,0,0,.25))),'maeher':maeher,'dose':dose,'turbine':turbine_,'ham2':ham_innen(lambda: satz('ham2'),feuerkulisse),'los':los,'blick':blick,'gang2':gang2,'gang3':gang3,'gang4':gang4,'gang5':gang5,'gang6':gang6,'gang7':gang7,'bremsen':bremsen,'pointe':pointe,'ham3':ham3}
SCHNITTE = [(n,a,b,BAU[n]) for n,a,b in PLAN['schnitt']]
if __name__ == '__main__': werkzeug.haupt(SCHNITTE)
