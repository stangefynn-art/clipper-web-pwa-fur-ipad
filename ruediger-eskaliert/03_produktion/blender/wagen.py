"""Rüdigers Kleinwagen und Sultans tiefergelegte Limousine ohne Dach, ohne Markenlogos. Schnauze bei -y. Test: python wagen.py <aus.png>"""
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
class Wagen:
    """Aufbau A federt über den Rädern. wagen(x, y, t, v, rz, nick, roll, z): v = Tempo für die Räder."""
    def rad(s, x, y, r, felge, speichen=5):
        q = gelenk('Rad',s.g,(x,y,r)); k = 1 if x > 0 else -1; zylinder((0,0,0),r,.24,mat('reifen',(.02,.02,.024),.8),q,(0,pi/2,0),.05); zylinder((k*.115,0,0),r*.66,.03,felge,q,(0,pi/2,0),.01); [quader((k*.135,r*.33*sin(a),r*.33*cos(a)),(.02,.05,r*.62),mat('dunkel',DUNKEL,.15),q,.004,(-a,0,0)) for a in [2*pi*i/speichen for i in range(speichen)]]; kugel((k*.13,0,0),(.03,.05,.05),felge,q); s.R.append(q); s.rr = r
        b = zylinder((x-k*.05,y,r+.03),r+.085,.20,mat('radkasten',(.012,.012,.015),.9),s.A,(0,pi/2,0)); return b
    def __call__(s, x, y, t=0, v=0, rz=0, nick=0, roll=0, z=0, wipp=.012):
        s.g.location = (x,y,z); s.g.rotation_euler = (0,0,rz); s.A.location = (0,0,wipp*sin(t*31)*min(1,v/8)+.006*sin(t*47)); s.A.rotation_euler = (nick,roll,0); [setattr(q,'rotation_euler',(-v*t/s.rr,0,0)) for q in s.R]; return s
class Corsa(Wagen):
    def __init__(s, kennz='RÜD 56', fahrer=True, knoepfe=2, lack=(.80,.62,.36)):
        s.g = gelenk('Corsa'); s.A = gelenk('CAufbau',s.g); s.R = []; A = s.A; l = mat('lack_corsa%.2f'%lack[0],lack,.24); du = mat('leiste',(.045,.045,.05),.6); gl = mat('glas_auto',(.02,.035,.045),.05)
        karosse([(-2.16,.66,.50,.70),(-2.12,.84,.38,.84),(-1.9,.98,.32,.97),(-1.2,1.02,.28,1.10),(-.3,1.03,.28,1.15),(1.2,1.03,.28,1.16),(1.85,1.0,.30,1.14),(2.10,.90,.36,1.02),(2.16,.74,.48,.84)],l,A); kuppel([(1.05,.48,.95,1.50),(1.20,.52,.93,1.38),(1.50,.60,.85,1.12),(1.74,.66,.78,.94)],gl,A); kuppel([(1.72,.66,.80,.96),(1.79,.66,.80,.96),(1.85,.66,.74,.88)],l,A)
        for k in (-1,1):
            schlauch([(k*.86,-.80,1.10),(k*.79,-.42,1.46),(k*.72,-.20,1.78)],.055,l,A); schlauch([(k*.95,.52,1.10),(k*.88,.56,1.45),(k*.80,.60,1.78)],.055,l,A); schlauch([(k*.84,1.72,1.08),(k*.76,1.50,1.46),(k*.66,1.36,1.76)],.095,l,A); quader((k*1.035,-.05,.66),(.03,3.0,.10),du,A,.02)
            kugel((k*.66,-2.04,.77),(.20,.11,.135),leucht('scheinw_c',(1,.90,.68),3),A); kugel((k*.90,-1.97,.75),(.085,.10,.10),leucht('blinkc%d'%(k > 0),(1,.40,.02),1.2),A); quader((k*.80,2.10,.86),(.20,.07,.30),leucht('rueckl',(1,.05,.02),1.6),A,.05); kugel((k*1.10,-.52,1.20),(.11,.08,.10),l,A); quader((k*1.04,.28,.92),(.02,.17,.035),du,A,.008)
            [s.rad(k*.93,y,.36,mat('radkappe',(.55,.56,.58),.35)) for y in (-1.32,1.36)]
        [karosse([(y-.10,.80,.34,.50),(y,.99,.30,.54),(y+.12,1.0,.30,.54)] if y < 0 else [(y-.12,1.0,.30,.54),(y,.96,.30,.54),(y+.10,.74,.34,.50)],du,A) for y in (-2.12,2.12)]; quader((0,-2.165,.80),(.62,.03,.07),du,A,.02); s.K1 = schild_(kennz,A,-2.25,.44); s.K2 = schild_(kennz,A,2.18,.72,True)
        ring((0,.45,1.86),.50,.055,du,A,(0,0,0)); zylinder((0,.45,1.858),.48,.02,mat('innenraum',(.01,.01,.012),.9),A); schlauch([(.62,1.45,1.80),(.70,1.62,2.35),(.74,1.74,2.85)],.014,du,A); s.FS = gelenk('Schwanz',A,(.74,1.74,2.82)); schlauch([(0,0,0),(.02,.16,-.10),(.03,.34,-.30)],[.03,.10,.03],mat('fuchs',(.75,.25,.05),.95),s.FS); kugel((.03,.36,-.33),(.05,.07,.07),farbe('weiss'),s.FS)
        s.KR = gelenk('Klorolle',A,(-.45,1.62,1.34)); zylinder((0,0,0),.13,.20,mat('haekel',(1,.35,.55),.9),s.KR); kugel((0,0,.12),(.12,.12,.10),mat('haekel',(1,.35,.55),.9),s.KR)
        s.F = None
        if fahrer: s.F = ruediger(knoepfe,.5); s.F.w.parent = A; s.F.w.location = (0,.45,.50); [setattr(b,'scale',(.001,)*3) for b in s.F.beine]; s.haltung()
    def haltung(s, q=0):
        """0 = Hände aufs Dach gelegt, 1 = Arme hoch."""
        [a.setze(armmix(((a.s*.38,-.02,1.26),(a.s*.52,-.20,1.44),(a.s*.40,-.55,1.44)),((a.s*.38,0,1.26),(a.s*.66,.04,1.60),(a.s*.72,.10,2.02)),q)) for a in s.F.arme]
class Bmw(Wagen):
    def __init__(s, kennz='SUL 10N', fahrer=True):
        s.g = gelenk('BMW'); s.A = gelenk('BAufbau',s.g); s.R = []; A = s.A; l = mat('lack_bmw',(.012,.008,.022),.10); principled(l).inputs['Coat Weight'].default_value = 1; li = mat('zier_lila',(.30,.05,.75),.25); sw = mat('leiste',(.045,.045,.05),.6); go = gold(); gl = mat('glas_auto',(.02,.035,.045),.05)
        karosse([(-2.50,.72,.30,.58),(-2.44,.94,.20,.72),(-2.1,1.06,.14,.82),(-1.0,1.09,.12,.93),(-.5,1.09,.12,.97),(.4,1.09,.12,.97),(1.75,1.09,.13,1.0),(2.3,1.04,.18,.98),(2.46,.90,.28,.88)],l,A,5.5); innen = mat('leder',(.55,.07,.02),.55); quader((0,.45,.985),(1.72,1.75,.05),mat('innenraum',(.01,.01,.012),.9),A,.02)
        for k in (-1,1):
            quader((k*.44,1.02,1.18),(.60,.20,.66),innen,A,.09,(-.16,0,0)); quader((k*.44,1.08,1.60),(.34,.14,.22),innen,A,.06,(-.16,0,0)); schlauch([(k*.90,-.62,.96),(k*.80,-.20,1.44)],.035,sw,A); quader((k*.96,.45,1.01),(.16,1.85,.07),l,A,.03)
            quader((k*.20,-2.47,.52),(.30,.07,.30),mat('chrom',(.5,.5,.52),.2),A,.06); quader((k*.20,-2.505,.52),(.22,.03,.22),mat('dunkel',DUNKEL,.15),A,.04); [quader((k*.20+x,-2.52,.52),(.016,.02,.20),mat('chrom',(.5,.5,.52),.2),A,0) for x in (-.06,0,.06)]
            [(ring((k*x,-2.40+.06*(x > .7),.60),.095,.020,leucht('angel',(.80,.72,1),9),A),kugel((k*x,-2.37+.06*(x > .7),.60),(.10,.06,.10),gl,A)) for x in (.57,.80)]; kugel((k*.98,-2.20,.58),(.05,.10,.05),leucht('blinkb%d'%(k > 0),(1,.40,.02),1.2),A); quader((k*.72,2.44,.72),(.46,.06,.15),leucht('rueckl',(1,.05,.02),3),A,.04); kugel((k*1.16,-.42,1.04),(.13,.08,.08),l,A)
            [zylinder((k*x,2.48,.26),.06,.16,mat('chrom',(.5,.5,.52),.2),A,(pi/2,0,0)) for x in (.52,.68)]; quader((k*1.10,0,.20),(.05,3.0,.09),li,A,.02); quader((k*.70,2.18,1.10),(.05,.20,.28),sw,A,.01); quader((k*.30,-1.5,.905),(.14,1.9,.012),li,A,0,(-.08,0,0)); [s.rad(k*.99,y,.36,go,7) for y in (-1.55,1.52)]
        schlauch([(-.80,-.20,1.44),(0,-.24,1.47),(.80,-.20,1.44)],.035,sw,A); netz([(-.88,-.62,.98),(.88,-.62,.98),(.79,-.21,1.43),(-.79,-.21,1.43)],[(0,1,2,3)],mat('glas_scheibe',(.10,.20,.26),.03),A); quader((0,2.24,1.26),(2.0,.36,.05),l,A,.02,(-.10,0,0)); quader((0,-2.34,.13),(1.7,.34,.05),sw,A,.01); s.glut_ = quader((0,0,.045),(1.95,4.1,.01),leucht('unterboden',(.45,.08,1),9),s.g,0); s.K1 = schild_(kennz,A,-2.54,.28); s.K2 = schild_(kennz,A,2.52,.50,True); s.LR = gelenk('Lenkrad',A,(-.44 if False else .0,-.02,1.14)); ring((0,0,0),.17,.022,sw,s.LR,(1.15,0,0))
        s.F = None
        if fahrer: s.F = sultan(1.0); s.F.w.parent = A; s.F.w.location = (0,.62,-.06); [setattr(b,'scale',(.001,)*3) for b in s.F.beine]; s.haltung()
    def haltung(s, q=0, lenkt=1):
        """q: linker Arm lässig auf der Tür (0) bis verschränkt (1)."""
        L,R = s.F.arme[0],s.F.arme[1]; a = ((-.36,0,1.46),(-.70,-.06,1.30),(-1.00,-.30,1.16)); b = ((.36,0,1.46),(.52,-.24,1.24),(.12,-.60,1.26)); z = [((u*.36,0,1.46),(u*.62,-.24,1.14),(x,y,h)) for u,h,y,x in ((-1,1.24,-.50,.24),(1,1.15,-.44,-.24))]; L.setze(armmix(a,z[0],q)); R.setze(armmix(b,z[1],q))
class Spur:
    """Staub, Funken und Glutstreifen hinter einem Wagen. spur(t, y(t), x, v, staerke)"""
    def __init__(s, farbe_=(.80,.72,.62), glutf=(1,.30,.04), n=34, funken=22, hinten=2.3):
        r = random.Random(4); nm = '%.2f%.2f'%(farbe_[0],glutf[0]); s.h = hinten; s.D = [(kugel((0,0,0),1,dunst('wst'+nm,farbe_,.55)),r.random(),r.uniform(-1,1),r.uniform(.18,.5)) for _ in range(n)]; s.F = [(kugel((0,0,0),1,leucht('funke',(1,.55,.12),14)),r.random(),r.uniform(-1,1)) for _ in range(funken)]; s.G = [[kugel((0,0,0),1,glut('wgl'+nm,glutf,7)) for _ in range(9)] for _ in (0,1)]
    def __call__(s, t, y, x=0, v=40, an=1, breit=1):
        for o,p,b,c in s.D: k = math.floor(t/.8-p); t0 = (k+p)*.8; r = (t-t0)/.8; g = c*(.5+2.4*r)*(1-r)**.5*1.7*an; o.location = (x+b*(.9+.6*r)*breit,y(t0)+s.h,.14+.9*r*c*3); o.scale = (max(.001,g),)*3
        for o,p,b in s.F: r = (t/.28+p)%1; o.location = (x+(.8 if b > 0 else -.8)+.5*b*r,y(t)+s.h-.4+v*.07*r,.06+2.4*r*(1-r)*abs(b)); o.scale = (max(.001,.045*(1-r)*an),)*3
        for i,L in enumerate(s.G):
            for j,o in enumerate(L): u = y(max(0,t-.012-.017*j)); k = max(.001,(1-j/9)*an); o.location = (x+(i-.5)*1.8,u+s.h-.3,.08+.03*sin(t*60+j)); o.scale = (.15*k,.5*k+.01,.10*k)
def turbine(e=None, ort=(0,0,0), s=1):
    """Flugzeugtriebwerk, Einlass bei -y. Gibt (Gelenk, Schaufelrad, Flamme) zurück."""
    g = gelenk('Turbine',e,ort); g.scale = (s,)*3; t = mat('fl_t',(.02,.20,.24),.3); karosse([(-1.35,.60,-.60,.60),(-1.30,.72,-.72,.72),(-.6,.80,-.80,.80),(.5,.74,-.74,.74),(1.1,.52,-.52,.52),(1.35,.44,-.44,.44)],t,g,2); ring((0,-1.34,0),.64,.07,mat('chrom',(.5,.5,.52),.2),g); zylinder((0,-1.37,0),.58,.02,mat('fl_schlund',(.02,.02,.025),.5),g,(pi/2,0,0)); F = gelenk('Schaufeln',g,(0,-1.42,0)); [quader((.31*cos(a),0,.31*sin(a)),(.46,.02,.10),mat('chrom',(.5,.5,.52),.2),F,0,(0,-a,0)) for a in [2*pi*i/12 for i in range(12)]]; kugel((0,-.03,0),(.14,.18,.14),farbe('orange'),F); ring((0,-.7,0),.80,.03,farbe('orange'),g)
    L = [(kugel((0,0,0),1,glut('tflamme%d'%(i//4),((1,.85,.5),(1,.35,.05),(.9,.10,.01))[i//4],(20,9,5)[i//4]),g),i) for i in range(12)]
    def fl(t, an=1, l=3.2): [(setattr(o,'location',(.05*sin(t*60+i),1.4+l*(i/11)*an,.05*sin(t*70+i*2))),setattr(o,'scale',(max(.001,(.44-.30*i/11)*an*(1+.15*sin(t*55+i))),)*2+(max(.001,(.44-.30*i/11)*an),))) for o,i in L]
    return g,F,fl
if __name__ == '__main__':
    neu(); stadt.licht(); quader((0,0,-.05),(80,80,.1),farbe('gehweg'),None,0); c = Corsa(); c(-1.5,0,0,0,.45); b = Bmw(); b(1.55,.3,0,0,-.40); k = Kam(35); hinten = len(sys.argv) > 2
    if hinten: c(-1.5,0,0,0,pi-.4); b(1.6,0,0,0,pi+.4); turbine(c.A,(0,1.5,2.5))[2](.1)
    k((0,-9.8,2.3),(0,0,1.15),35); s = bpy.context.scene; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = -.08; s.render.resolution_x = 1000; s.render.resolution_y = 620; s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.cycles.use_denoising = True; s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
