"""Rüdigers Kleinwagen und Sultans tiefergelegte Limousine beide geschlossen, mit Innenraum und Kamera darin, ohne Markenlogos. Schnauze bei -y. Test: python wagen.py <aus.png>"""
from duell import *
def karosse(st, m, e, p=4, n=32):
    """Runde Blechform aus Querschnitten (y, halbe Breite, Unterkante, Oberkante)."""
    s_ = lambda v: math.copysign(abs(v)**(2/p),v); v = [(w*s_(cos(2*pi*i/n)),y,(a+b)/2+(b-a)/2*s_(sin(2*pi*i/n))) for y,w,a,b in st for i in range(n)]
    o = netz(v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(st)-1) for i in range(n)]+[tuple(range(n)),tuple((len(st)-1)*n+n-1-i for i in range(n))],m,e); [setattr(q,'use_smooth',len(q.vertices) < 5) for q in o.data.polygons]; u = o.modifiers.new('s','SUBSURF'); u.levels = u.render_levels = 1; return o
def kuppel(st, m, e, p=5, n=36):
    """Dasselbe stehend: (z, Mitte y, halbe Breite, halbe Länge)."""
    s_ = lambda v: math.copysign(abs(v)**(2/p),v); v = [(hx*s_(cos(2*pi*i/n)),cy+hy*s_(sin(2*pi*i/n)),z) for z,cy,hx,hy in st for i in range(n)]
    o = netz(v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(st)-1) for i in range(n)]+[tuple((len(st)-1)*n+i for i in range(n))],m,e); [setattr(q,'use_smooth',len(q.vertices) < 5) for q in o.data.polygons]; return o
def schild_(text, e, y, z, hinten=False, x=0):
    g = gelenk('Kennz',e,(x,y,z)); g.rotation_euler[2] = pi if hinten else 0; quader((0,0,0),(.78,.03,.19),farbe('weiss'),g,.015); quader((-.35,-.017,0),(.07,.008,.17),mat('blau_schrift',(.02,.14,.40),.5),g,0); schrift(text,(.03,-.019,0),.15,mat('dunkel',DUNKEL,.15),g); return g
def scheibe(tint=(.55,.68,.72), a=.13):
    n = 'scheibe%.2f%.2f'%(tint[0],a); m = mat(n,tint,.03); p = principled(m); p.inputs['Alpha'].default_value = a; return m
class Wagen:
    def kabine(s, zb, zr, y, wb, wr, lack, polster, himmel, fx, fy, tint=.05):
        """Geschlossenes Dach mit Scheiben, Sitzen, Lenkrad. y = Frontscheibe unten/oben, Heckscheibe oben/unten. Vordere Seitenfenster sind unten."""
        A = s.A; y0,y1,y2,y3 = y; sw = mat('leiste',(.045,.045,.05),.6); cy,hl = (y1+y2)/2,(y2-y1)/2; gl = scheibe((.55,.68,.72),tint); gd = scheibe((.03,.045,.055),.72); q = lambda P_,m: netz(P_,[(0,1,2,3)],m,A); s.zb,s.zr,s.fx,s.fy = zb,zr,fx,fy
        kuppel([(zr-.05,cy,wr+.03,hl+.05),(zr,cy,wr+.05,hl+.07),(zr+.05,cy,wr+.01,hl+.02),(zr+.085,cy,wr-.14,hl-.16)],lack,A,4); quader((0,cy,zr-.055),(2*wr,2*hl,.02),himmel,A,.01); s.WS = q([(-wb+.04,y0,zb),(wb-.04,y0,zb),(wr-.02,y1,zr-.03),(-wr+.02,y1,zr-.03)],gl); s.WS.visible_shadow = False; q([(-wb+.06,y3,zb),(wb-.06,y3,zb),(wr-.04,y2,zr-.03),(-wr+.04,y2,zr-.03)],gl).visible_shadow = False
        quader((0,(y0+y3)/2,zb-.01),(2*wb-.10,y3-y0-.06,.05),mat('innenraum',(.02,.02,.024),.9),A,.01); quader((0,y0+.20,zb+.03),(2*wb-.16,.34,.13),mat('armatur',(.05,.05,.056),.55),A,.05); bm = (y1+y2)/2+.10
        for k in (-1,1):
            schlauch([(k*wb,y0,zb-.02),(k*(wb+wr)/2*1.015,(y0+y1)/2,(zb+zr)/2+.02),(k*wr,y1,zr-.02)],.042,lack,A); schlauch([(k*wb,bm,zb-.02),(k*wr*1.01,bm,zr-.02)],.045,lack,A); schlauch([(k*(wb-.02),y3,zb-.02),(k*(wb+wr)/2,(y2+y3)/2+.02,(zb+zr)/2+.02),(k*wr,y2,zr-.02)],.075,lack,A); quader((k*wb,(y0+y3)/2,zb),(.07,y3-y0,.06),lack,A,.02); q([(k*wb,bm+.03,zb),(k*(wb-.01),y3-.06,zb),(k*wr,y2-.04,zr-.04),(k*wr,bm+.03,zr-.04)],gd)
            si = [quader((k*abs(fx),fy+.42,(zb+zr)/2-.16),(.56,.17,zr-zb-.18),polster,A,.07,(-.14,0,0)),quader((k*abs(fx),fy+.50,zr-.24),(.32,.12,.20),polster,A,.05,(-.14,0,0))]
            if k < 0: s.BS = si
        quader((0,y3-.34,zb+.20),(2*wb-.34,.18,.42),polster,A,.07,(-.2,0,0)); s.LR = gelenk('Lenkrad',A,(fx,y0+.50,zb+.17)); ring((0,0,0),.19,.024,sw,s.LR,(1.15,0,0)); schlauch([(0,0,0),(0,-.20,-.08)],.03,sw,s.LR); [quader((d*.09,0,0),(.18,.02,.035),sw,s.LR,.005,(0,0,0)) for d in (-1,1)]
        L = bpy.data.lights.new('Innen','POINT'); L.energy = 16 if zr > 1.9 else 42; L.shadow_soft_size = .3; L.color = (1,.95,.88); o = bpy.data.objects.new('Innen',L); bpy.context.scene.collection.objects.link(o); o.parent = A; o.location = (-fx*.7,y0+.55,zr-.18); s.IL = L
    def innen(s, an=True, ort=(-.62,-1.02,-.30), ziel=(-.06,.0,-.58)):
        """Kamera auf dem Armaturenbrett, Blick auf den Fahrer. ort/ziel: Abstand vom Fahrerkopf (x, y) und vom Dach (z). Gibt Ort und Ziel in der Welt zurück."""
        s.WS.hide_render = an; s.IL.energy = 20 if an else 16 if s.zr > 1.9 else 42
        if not an: return None
        bpy.context.view_layer.update(); M = s.A.matrix_world; return tuple(M@Vector((s.fx+ort[0],s.fy+ort[1],s.zr+ort[2]))),tuple(M@Vector((s.fx+ziel[0],s.fy+ziel[1],s.zr+ziel[2])))
    """Aufbau A federt über den Rädern. wagen(x, y, t, v, rz, nick, roll, z): v = Tempo für die Räder."""
    def rad(s, x, y, r, felge, speichen=5):
        q = gelenk('Rad',s.g,(x,y,r)); k = 1 if x > 0 else -1; zylinder((0,0,0),r,.24,mat('reifen',(.02,.02,.024),.8),q,(0,pi/2,0),.05); zylinder((k*.115,0,0),r*.66,.03,felge,q,(0,pi/2,0),.01); [quader((k*.135,r*.33*sin(a),r*.33*cos(a)),(.02,.05,r*.62),mat('dunkel',DUNKEL,.15),q,.004,(-a,0,0)) for a in [2*pi*i/speichen for i in range(speichen)]]; kugel((k*.13,0,0),(.03,.05,.05),felge,q); s.R.append(q); s.rr = r
        b = zylinder((x-k*.05,y,r+.03),r+.085,.20,mat('radkasten',(.012,.012,.015),.9),s.A,(0,pi/2,0)); return b
    def __call__(s, x, y, t=0, v=0, rz=0, nick=0, roll=0, z=0, wipp=.012):
        s.g.location = (x,y,z); s.g.rotation_euler = (0,0,rz); s.A.location = (0,0,wipp*sin(t*31)*min(1,v/8)+.006*sin(t*47)); s.A.rotation_euler = (nick,roll,0); [setattr(q,'rotation_euler',(-v*t/s.rr,0,0)) for q in s.R]; return s
class Corsa(Wagen):
    def __init__(s, kennz='RÜD 56', fahrer=True, knoepfe=2, lack=(.80,.62,.36)):
        s.g = gelenk('Corsa'); s.A = gelenk('CAufbau',s.g); s.R = []; A = s.A; l = mat('lack_corsa%.2f'%lack[0],lack,.24); du = mat('leiste',(.045,.045,.05),.6); gl = mat('glas_auto',(.02,.035,.045),.05)
        karosse([(-2.16,.66,.50,.70),(-2.12,.84,.38,.84),(-1.9,.98,.32,.97),(-1.2,1.02,.28,1.10),(-.3,1.03,.28,1.15),(1.2,1.03,.28,1.16),(1.85,1.0,.30,1.14),(2.10,.90,.36,1.02),(2.16,.74,.48,.84)],l,A); s.kabine(1.13,2.08,(-1.02,-.38,1.34,1.90),.93,.77,l,mat('sitz_c',(.30,.20,.12),.85),mat('himmel_c',(.72,.64,.50),.9),.37,.34)
        for k in (-1,1):
            quader((k*1.035,-.05,.66),(.03,3.0,.10),du,A,.02)
            kugel((k*.66,-2.04,.77),(.20,.11,.135),leucht('scheinw_c',(1,.90,.68),3),A); kugel((k*.90,-1.97,.75),(.085,.10,.10),leucht('blinkc%d'%(k > 0),(1,.40,.02),1.2),A); quader((k*.80,2.10,.86),(.20,.07,.30),leucht('rueckl',(1,.05,.02),1.6),A,.05); kugel((k*1.13,-.72,1.24),(.12,.07,.10),l,A); quader((k*1.04,.28,.92),(.02,.17,.035),du,A,.008)
            [s.rad(k*.93,y,.36,mat('radkappe',(.55,.56,.58),.35)) for y in (-1.32,1.36)]
        [karosse([(y-.10,.80,.34,.50),(y,.99,.30,.54),(y+.12,1.0,.30,.54)] if y < 0 else [(y-.12,1.0,.30,.54),(y,.96,.30,.54),(y+.10,.74,.34,.50)],du,A) for y in (-2.12,2.12)]; quader((0,-2.165,.80),(.62,.03,.07),du,A,.02); s.K1 = schild_(kennz,A,-2.25,.44); s.K2 = schild_(kennz,A,2.18,.72,True)
        schlauch([(.60,1.10,2.12),(.66,1.24,2.60),(.70,1.34,3.05)],.014,du,A); s.FS = gelenk('Schwanz',A,(.70,1.34,3.02)); schlauch([(0,0,0),(.02,.16,-.10),(.03,.34,-.30)],[.03,.10,.03],mat('fuchs',(.75,.25,.05),.95),s.FS); kugel((.03,.36,-.33),(.05,.07,.07),farbe('weiss'),s.FS)
        s.KR = gelenk('Klorolle',A,(-.30,1.62,1.30)); zylinder((0,0,0),.13,.20,mat('haekel',(1,.35,.55),.9),s.KR); kugel((0,0,.12),(.12,.12,.10),mat('haekel',(1,.35,.55),.9),s.KR)
        s.F = None
        if fahrer: s.F = ruediger(knoepfe,.5); s.F.w.parent = A; s.F.w.location = (s.fx,s.fy,.36); s.F.w.scale = (.68,)*3; [setattr(b,'scale',(.001,)*3) for b in s.F.beine]; s.haltung()
    def haltung(s, q=0):
        """0 = beide Hände am Lenkrad, 1 = Hände ratlos hoch."""
        [a.setze(armmix(((a.s*.38,-.02,1.26),(a.s*.58,-.36,1.12),(a.s*.25,-.66,1.34)),((a.s*.38,0,1.26),(a.s*.58,-.24,1.28),(a.s*.46,-.48,1.62)),q)) for a in s.F.arme]
class Bmw(Wagen):
    def __init__(s, kennz='SUL 10N', fahrer=True):
        s.g = gelenk('BMW'); s.A = gelenk('BAufbau',s.g); s.R = []; A = s.A; l = mat('lack_bmw',(.012,.008,.022),.10); principled(l).inputs['Coat Weight'].default_value = 1; li = mat('zier_lila',(.30,.05,.75),.25); sw = mat('leiste',(.045,.045,.05),.6); go = gold(); gl = mat('glas_auto',(.02,.035,.045),.05)
        karosse([(-2.50,.72,.30,.58),(-2.44,.94,.20,.72),(-2.1,1.06,.14,.82),(-1.0,1.09,.12,.93),(-.5,1.09,.12,.97),(.4,1.09,.12,.97),(1.75,1.09,.13,1.0),(2.3,1.04,.18,.98),(2.46,.90,.28,.88)],l,A,5.5); s.kabine(.97,1.80,(-.86,-.20,1.02,1.66),.99,.76,l,mat('leder',(.55,.07,.02),.55),mat('himmel_b',(.30,.20,.42),.9),.37,.40)
        for k in (-1,1):
            quader((k*.20,-2.47,.52),(.30,.07,.30),mat('chrom',(.5,.5,.52),.2),A,.06); quader((k*.20,-2.505,.52),(.22,.03,.22),mat('dunkel',DUNKEL,.15),A,.04); [quader((k*.20+x,-2.52,.52),(.016,.02,.20),mat('chrom',(.5,.5,.52),.2),A,0) for x in (-.06,0,.06)]
            [(ring((k*x,-2.40+.06*(x > .7),.60),.095,.020,leucht('angel',(.80,.72,1),9),A),kugel((k*x,-2.37+.06*(x > .7),.60),(.10,.06,.10),gl,A)) for x in (.57,.80)]; kugel((k*.98,-2.20,.58),(.05,.10,.05),leucht('blinkb%d'%(k > 0),(1,.40,.02),1.2),A); quader((k*.72,2.44,.72),(.46,.06,.15),leucht('rueckl',(1,.05,.02),3),A,.04); kugel((k*1.16,-.42,1.04),(.13,.08,.08),l,A)
            [zylinder((k*x,2.48,.26),.06,.16,mat('chrom',(.5,.5,.52),.2),A,(pi/2,0,0)) for x in (.52,.68)]; quader((k*1.10,0,.20),(.05,3.0,.09),li,A,.02); quader((k*.70,2.18,1.10),(.05,.20,.28),sw,A,.01); quader((k*.30,-1.5,.905),(.14,1.9,.012),li,A,0,(-.08,0,0)); [s.rad(k*.99,y,.36,go,7) for y in (-1.55,1.52)]
        quader((0,2.24,1.26),(2.0,.36,.05),l,A,.02,(-.10,0,0)); quader((0,-2.34,.13),(1.7,.34,.05),sw,A,.01); s.glut_ = quader((0,0,.045),(1.95,4.1,.01),leucht('unterboden',(.45,.08,1),9),s.g,0); s.K1 = schild_(kennz,A,-2.54,.28); s.K2 = schild_(kennz,A,2.52,.50,True)
        s.F = None
        if fahrer: s.F = sultan(1.0); s.F.w.parent = A; s.F.w.location = (s.fx,s.fy,.16); s.F.w.scale = (.64,)*3; [setattr(b,'scale',(.001,)*3) for b in s.F.beine]; s.haltung()
    def haltung(s, q=0, lenkt=1):
        """0 = eine Hand oben am Lenkrad, Ellbogen aus dem Fenster; 1 = Arme verschränkt."""
        L,R = s.F.arme[0],s.F.arme[1]; a = ((-.36,0,1.46),(-.56,-.38,1.30),(-.10,-.72,1.56)); b = ((.36,0,1.46),(.78,-.16,1.36),(1.00,-.50,1.40)); z = [((u*.36,0,1.46),(u*.62,-.24,1.14),(x,y,h)) for u,h,y,x in ((-1,1.24,-.50,.24),(1,1.15,-.44,-.24))]; L.setze(armmix(a,z[0],q)); R.setze(armmix(b,z[1],q))
class Spur:
    """Staub, Funken und Glutstreifen hinter einem Wagen. spur(t, y(t), x, v, staerke)"""
    def __init__(s, farbe_=(.80,.72,.62), glutf=(1,.30,.04), n=34, funken=22, hinten=2.3):
        r = random.Random(4); nm = '%.2f%.2f'%(farbe_[0],glutf[0]); s.h = hinten; s.D = [(kugel((0,0,0),1,dunst('wst'+nm,farbe_,.55)),r.random(),r.uniform(-1,1),r.uniform(.18,.5)) for _ in range(n)]; s.F = [(kugel((0,0,0),1,leucht('funke',(1,.55,.12),14)),r.random(),r.uniform(-1,1)) for _ in range(funken)]; s.G = [[kugel((0,0,0),1,glut('wgl'+nm,glutf,7)) for _ in range(9)] for _ in (0,1)]
    def __call__(s, t, y, x=0, v=40, an=1, breit=1):
        for o,p,b,c in s.D: k = math.floor(t/.8-p); t0 = (k+p)*.8; r = (t-t0)/.8; g = c*(.5+2.4*r)*(1-r)**.5*1.7*an; o.location = (x+b*(.9+.6*r)*breit,y(t0)+s.h,.14+.9*r*c*3); o.scale = (max(.001,g),)*3
        for o,p,b in s.F: r = (t/.28+p)%1; o.location = (x+(.8 if b > 0 else -.8)+.5*b*r,y(t)+s.h-.4+v*.07*r,.06+2.4*r*(1-r)*abs(b)); o.scale = (max(.001,.045*(1-r)*an),)*3
        for i,L in enumerate(s.G):
            for j,o in enumerate(L): u = y(t)+.35+.62*j; k = max(.001,(1-j/9)*an); o.location = (x+(i-.5)*1.8,u+s.h-.3,.08+.03*sin(t*60+j)); o.scale = (.15*k,.75 if k > .01 else .001,.08*k)
def turbine(e=None, ort=(0,0,0), s=1):
    """Flugzeugtriebwerk, Einlass bei -y. Gibt (Gelenk, Schaufelrad, Flamme) zurück."""
    g = gelenk('Turbine',e,ort); g.scale = (s,)*3; t = mat('fl_t',(.02,.20,.24),.3); karosse([(-1.35,.60,-.60,.60),(-1.30,.72,-.72,.72),(-.6,.80,-.80,.80),(.5,.74,-.74,.74),(1.1,.52,-.52,.52),(1.35,.44,-.44,.44)],t,g,2); ring((0,-1.34,0),.64,.07,mat('chrom',(.5,.5,.52),.2),g); zylinder((0,-1.37,0),.58,.02,mat('fl_schlund',(.02,.02,.025),.5),g,(pi/2,0,0)); F = gelenk('Schaufeln',g,(0,-1.42,0)); [quader((.31*cos(a),0,.31*sin(a)),(.46,.02,.10),mat('chrom',(.5,.5,.52),.2),F,0,(0,-a,0)) for a in [2*pi*i/12 for i in range(12)]]; kugel((0,-.03,0),(.14,.18,.14),farbe('orange'),F); ring((0,-.7,0),.80,.03,farbe('orange'),g)
    N_ = 20; L = [(kugel((0,0,0),1,glut('tflamme%d'%(i//4),((1,.90,.65),(1,.66,.25),(1,.40,.08),(1,.20,.03),(.8,.08,.01))[i//4],(9,7,5.5,4,2.6)[i//4]),g),i) for i in range(N_)]
    def fl(t, an=1, l=3.2):   # viele gestreckte Körper ineinander: ergibt einen glatten, spitz zulaufenden Strahl
        for o,i in L: q = i/(N_-1); w = .10*q; r = max(.001,(.40*(1-q)**.75+.035)*min(1,an*1.5)*(1+.07*sin(t*55+i*1.7))); o.location = (w*sin(t*41+i*.5),1.30+l*q*an,w*sin(t*47+i*.6)); o.scale = (r,max(.001,(.42+.16*l*(1-.4*q))*an),r)
    return g,F,fl
def ham_innen(satz_, kulisse):
    """Rüdigers Satz am Steuer: Kamera auf dem Armaturenbrett, drei harte Rucke aufs Gesicht. kulisse() baut die Umgebung und gibt (Corsa, Bewegung(t)) zurück."""
    def f():
        c,be = kulisse(); a = satz_(); K = c.F.K; M = kugel((0,-.462,-.215),1,mat('mund_auf',(.045,.006,.008),.6),K); k = Kam(19,None)
        def u(t):
            be(t); sp = (a < t < a+.95)*abs(sin((t-a)*13.5))**.7*(1-.4*e(t,a+.5,a+.95)); M.scale = (.050+.018*sp,.022,.004+.056*sp) if sp > .12 else (.001,)*3; q = e(t,a-.32,a-.08); K.rotation_euler = (0,.02*sin(t*2),.55*(1-q)-.50*q); K.scale = (1,1,1+.020*sp); st = sum(.33*raus(t,a+d,a+d+.09) for d in (0,.30,.62)); p,z = c.innen(True,mix((-.60,-1.05,-.30),(-.40,-.80,-.42),st),mix((-.10,0,-.56),(-.02,0,-.50),st)); k(p,z,19+3*st,.03+.02*st,.008*math.exp(-((t-a)%.31)*14)*(t > a),t)
        return u
    return f
if __name__ == '__main__':   # python wagen.py <aus.png> [hinten|corsa|bmw]
    neu(); stadt.licht(); quader((0,0,-.05),(80,80,.1),farbe('gehweg'),None,0); c = Corsa(); c(-1.5,0,0,0,.45); b = Bmw(); b(1.55,.3,0,0,-.40); k = Kam(35); w = (sys.argv[2:]+[''])[0]
    if w == 'hinten': c(-1.5,0,0,0,pi-.4); b(1.6,0,0,0,pi+.4); turbine(c.A,(0,.7,3.2),1.1)[2](.1)
    k((0,-9.8,2.3),(0,0,1.15),35)
    if w in ('corsa','bmw'): x = c if w == 'corsa' else b; p,z = x.innen(); k(p,z,19)
    s = bpy.context.scene; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = -.08; s.render.resolution_x = 1000 if w in ('','hinten') else 400; s.render.resolution_y = 620 if w in ('','hinten') else 711; s.render.engine = 'CYCLES'; s.cycles.samples = 10; s.cycles.use_denoising = True; s.render.threads_mode = 'FIXED'; s.render.threads = 1; s.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
