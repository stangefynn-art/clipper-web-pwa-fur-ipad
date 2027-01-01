"""Karosserien als durchgehende Blechform. Alle Maße in echten Metern (y = 0 an der Nase), erst beim Bau auf die Figurengröße gestreckt.
Scheiben, Lampen, Grill und Fugen sind Flicken, die auf die Form projiziert werden; so bleiben ihre Kanten scharf."""
from wagen import *
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
def kurve(*p):
    """Glatte Kurve durch die Punkte ohne Überschwingen (Fritsch-Carlson)."""
    x,y = (np.array(q,float) for q in zip(*p)); h = np.diff(x); d = np.diff(y)/h; m = np.concatenate([[d[0]],np.zeros(len(x)-2),[d[-1]]])
    for i in range(1,len(x)-1):
        if d[i-1]*d[i] > 0: a,b = 2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i] = (a+b)/(a/d[i-1]+b/d[i])
    def f(v):
        v = np.clip(v,x[0],x[-1]); i = np.clip(np.searchsorted(x,v,side='right')-1,0,len(h)-1); t = (v-x[i])/h[i]
        return (2*t**3-3*t**2+1)*y[i]+(t**3-2*t**2+t)*h[i]*m[i]+(-2*t**3+3*t**2)*y[i+1]+(t**3-t**2)*h[i]*m[i+1]
    return f
def glatt(P_, n=10, zu=True):
    """Runde Linie durch die Punkte (Catmull-Rom). Ein drittes Feld True macht eine scharfe Ecke."""
    P_ = [tuple(p) for p in P_]; o = []; N = len(P_)
    for i in range(N if zu else N-1):
        a,b,c,d = (P_[(i+j)%N] if zu else P_[max(0,min(N-1,i+j))] for j in (-1,0,1,2)); m1 = (0,0) if len(b) > 2 else ((c[0]-a[0])/2,(c[1]-a[1])/2); m2 = (0,0) if len(c) > 2 else ((d[0]-b[0])/2,(d[1]-b[1])/2)
        for j in range(n): t = j/n; h = (2*t**3-3*t**2+1,t**3-2*t**2+t,-2*t**3+3*t**2,t**3-t**2); o.append(tuple(h[0]*b[k]+h[1]*m1[k]+h[2]*c[k]+h[3]*m2[k] for k in (0,1)))
    return o+([] if zu else [P_[-1][:2]])
def drin(p, poly):
    x,y = p; r = False; j = len(poly)-1
    for i in range(len(poly)):
        (a,b),(c,d) = poly[i],poly[j]
        if (b > y) != (d > y) and x < (c-a)*(y-b)/(d-b)+a: r = not r
        j = i
    return r
def spiegel(P_): return [(-p[0],*p[1:]) for p in P_]
class Form:
    """u läuft um den Grundriss, t von der Unterkante zur Schulter bzw. von der Schulter zum Dach."""
    def __init__(s, e, d, lack, skala, mitte, n=440):
        s.e,s.sk,s.mi,s.d = e,skala,mitte,d; s.S = d['schulter']; yc = d['yc']; U = np.linspace(0,2*pi,n,endpoint=False); cu,su = np.cos(U),np.sin(U); sp = lambda v,p: np.sign(v)*np.abs(v)**(2/p); R = []
        def ring(vorn, hint, w, p): m = (vorn+hint)/2; h = (hint-vorn)/2; return w*sp(su,p),m-h*sp(cu,p)
        for t in np.linspace(0,1,60): x,y = ring(d['vorn'](t),d['hinten'](t),d['breit'](t),d['p']); u_ = d['unten'](y); b_ = d.get('bauch'); R.append((x*(1+b_(y,t)) if b_ else x,y,u_+(s.S(y)-u_)*t))
        x0,y0,_ = R[-1]
        for r in (.985,.96,.92,.86,.78,.68,.56,.42,.25,.05): x,y = x0*r,yc+(y0-yc)*r; R.append((x,y,s.S(y)+d['haube']*(1-r**2.4)))
        s.nu = len(R); G = []
        for t in np.linspace(0,1,44): x,y = ring(d['g_vorn'](t),d['g_hinten'](t),d['g_breit'](t),d['g_p']); G.append((x,y,s.S(y)-.01+(d['dach'](y)-s.S(y)+.01)*t))
        x1,y1,_ = G[-1]; ym = (y1.min()+y1.max())/2
        for r in (.985,.96,.91,.83,.70,.52,.30,.06): x,y = x1*r,ym+(y1-ym)*r; G.append((x,y,d['dach'](y)+d['woelb']*(1-r**2.2)))
        s.V = []; s.F = []
        for L in (R,G):
            o = len(s.V); s.V += [(float(a),float(b),float(c)) for x,y,z in L for a,b,c in zip(x,y,z)]; k = len(L); s.F += [(o+j*n+i,o+j*n+(i+1)%n,o+(j+1)*n+(i+1)%n,o+(j+1)*n+i) for j in range(k-1) for i in range(n)]+[tuple(o+(k-1)*n+i for i in range(n))]
        s.T = BVHTree.FromPolygons([Vector(v) for v in s.V],s.F); s.lack = lack; s.weg = []
    def welt(s, p): return (p[0]*s.sk[0],(p[1]-s.mi)*s.sk[1],p[2]*s.sk[2])
    def treffer(s, a, b, blick, off=0):
        """blick: l/r Seite (y,z), v/h vorn/hinten (x,z), o oben (x,y), kv/kh Ecke vorn/hinten (Grad, z)."""
        yc = s.d['yc']
        if blick in 'lr': k = 1 if blick == 'l' else -1; o,d = Vector((3*k,a,b)),Vector((-k,0,0))
        elif blick in 'vh': o,d = Vector((a,-3 if blick == 'v' else 9,b)),Vector((0,1 if blick == 'v' else -1,0))
        elif blick == 'o': o,d = Vector((a,b,5)),Vector((0,0,-1))
        else: w = math.radians(a); k = 1 if blick == 'kv' else -1; m = s.d['ecke_v'] if k > 0 else s.d['ecke_h']; r = Vector((sin(w),-k*cos(w),0)); o,d = Vector((0,m,b))+r*4,-r
        h = s.T.ray_cast(o,d)
        if h[0] is None: return None
        n = h[1]; n = n if n.dot(d) < 0 else -n; return h[0]+n*off
    def flicken(s, poly, blick, m, off=.004, raster=.03, rand=None):
        """Füllt den Umriss mit einem feinen Netz und legt ihn auf das Blech. rand: zweiter Umriss für einen Rahmen."""
        gr = 60 if blick in ('kv','kh') else 1; ras = raster*gr; P_ = [Vector((p[0],p[1]*gr)) for p in poly]; Q = [Vector((p[0],p[1]*gr)) for p in (rand or [])]; xs = [p[0] for p in P_]; ys = [p[1] for p in P_]; I = []; pl = [tuple(p) for p in P_]; ql = [tuple(p) for p in Q]
        for i in range(int((max(xs)-min(xs))/ras)+1):
            for j in range(int((max(ys)-min(ys))/ras)+1):
                p = (min(xs)+(i+.5)*ras,min(ys)+(j+.5)*ras)
                if drin(p,pl) and not (Q and drin(p,ql)) and min((p[0]-a)**2+(p[1]-b)**2 for a,b in pl+ql) > (ras*.35)**2: I.append(Vector(p))
        n,k = len(P_),len(Q); ed = [(i,(i+1)%n) for i in range(n)]+[(n+i,n+(i+1)%k) for i in range(k)]; v,_,f,*_ = delaunay_2d_cdt(P_+Q+I,ed,[],0,1e-7); pts = [s.treffer(a[0],a[1]/gr,blick,off) for a in v]; F_ = []
        for t in f:
            c = sum((v[i] for i in t),Vector((0,0)))/len(t)
            if drin(c,pl) and not (Q and drin(c,ql)) and all(pts[i] is not None for i in t): F_.append(tuple(t))
        b = sorted({i for t in F_ for i in t}); nr = {i:j for j,i in enumerate(b)}; o = netz([s.welt(pts[i]) for i in b],[tuple(nr[i] for i in t) for t in F_],m,s.e); [setattr(q,'use_smooth',True) for q in o.data.polygons]; return o
    def linie(s, P_, blick, m, b=.006, off=.003, n=8, zu=False):
        """Fuge oder Zierleiste entlang einer Linie."""
        L = glatt(P_,n,zu); gr = 60 if blick in ('kv','kh') else 1; v,f = [],[]; N = len(L)
        for i,(x,y) in enumerate(L):
            a_ = L[(i-1)%N] if zu else L[max(0,i-1)]; c_ = L[(i+1)%N] if zu else L[min(N-1,i+1)]; dx,dy = (c_[0]-a_[0])/gr,c_[1]-a_[1]; l = math.hypot(dx,dy) or 1
            for k in (-1,1): p = s.treffer(x-k*dy/l*b/2*gr,y+k*dx/l*b/2,blick,off); v.append(s.welt(p) if p is not None else (v[-1] if v else (0,0,0)))
        f = [(2*i,2*i+1,2*((i+1)%N)+1,2*((i+1)%N)) for i in range(N if zu else N-1)]; o = netz(v,f,m,s.e); [setattr(q,'use_smooth',True) for q in o.data.polygons]; return o
    def loch(s, poly, blick): s.weg.append((poly,blick))
    def fertig(s):
        """Blech ohne die Löcher für Scheiben und Radkästen."""
        F_ = []
        for f in s.F:
            c = sum((Vector(s.V[i]) for i in f),Vector())/len(f); raus_ = False
            for poly,b in s.weg:
                if b in 'lr' and (c.x > .30) == (b == 'l') and abs(c.x) > .30 and drin((c.y,c.z),poly): raus_ = True
                if b == 'v' and c.y < s.d['yc']-.02 and c.z > .9 and drin((c.x,c.z),poly): raus_ = True
                if b == 'h' and c.y > s.d['yc']+.6 and c.z > .9 and drin((c.x,c.z),poly): raus_ = True
            if not raus_: F_.append(f)
        o = netz([s.welt(v) for v in s.V],F_,s.lack,s.e); [setattr(q,'use_smooth',True) for q in o.data.polygons]; return o
def enger(P_, d):
    """Umriss um etwa d nach innen schieben."""
    N = len(P_); fl = sum(P_[i][0]*P_[(i+1)%N][1]-P_[(i+1)%N][0]*P_[i][1] for i in range(N)); k = 1 if fl > 0 else -1; o = []
    for i in range(N): a,c = P_[i-1],P_[(i+1)%N]; dx,dy = c[0]-a[0],c[1]-a[1]; l = math.hypot(dx,dy) or 1; o.append((P_[i][0]-k*dy/l*d,P_[i][1]+k*dx/l*d))
    return o
def metallic(name, f, metall=.45, rau=.28):
    m = mat(name,f,rau); p = principled(m); p.inputs['Metallic'].default_value = metall; p.inputs['Coat Weight'].default_value = 1; p.inputs['Coat Roughness'].default_value = .04; return m
def felge(e, k, r, hell, dunkel_, speichen=5, dick=1, sattel=None):
    """Doppelspeichenfelge, Außenseite bei k = +1/-1."""
    ring((k*.10,0,0),r*.965,.013,hell,e,(0,pi/2,0)); zylinder((k*.055,0,0),r*.92,.03,dunkel_,e,(0,pi/2,0)); zylinder((k*.03,0,0),r*.62,.05,mat('bremse',(.25,.25,.26),.35),e,(0,pi/2,0)); zylinder((k*.118,0,0),r*.17,.03,hell,e,(0,pi/2,0),.01)
    if sattel: quader((k*.075,r*.60,.02),(.07,r*.34,r*.72),sattel,e.parent,.02)
    for i in range(speichen):
        for d in (-.17*5/speichen,.17*5/speichen):
            a = 2*pi*i/speichen; v = []; 
            for q,w,x in ((.10,.055,.112),(.55,.040,.112),(.95,.060,.100)):
                for z in (-1,1): an = a+d*(.25+.75*q)*1.5; y_,z_ = r*q*cos(an)-z*w*dick*r*.9*sin(an),r*q*sin(an)+z*w*dick*r*.9*cos(an); v += [(k*x,y_,z_),(k*(x-.05),y_,z_)]
            netz(v,[(0,2,6,4),(4,6,10,8),(0,1,5,4),(4,5,9,8),(2,3,7,6),(6,7,11,10)],hell,e)

def kennz_(*a, **k): g = schild_(*a,**k); g.scale = (.80,)*3; return g
def prisma(P_, d, m, e, z=0):
    """Flaches Teil aus einem konvexen Umriss in der xy-Ebene, Dicke d."""
    n = len(P_); me = bpy.data.meshes.new('Prisma'); me.from_pydata([(x,y,z) for x,y in P_]+[(x,y,z+d) for x,y in P_],[],[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]); o = bpy.data.objects.new('Prisma',me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); o.parent = e; return o
def zeichen(art, ort, n, r, e):
    """Abgewandelte Markenzeichen, Blickrichtung n: 'doppelzack' (Ring mit Blitz, der einmal zu oft zackt) oder 'bwm' (Rundung in Lila und Weiß, Buchstaben vertauscht)."""
    from mathutils import Matrix
    n = Vector(n).normalized(); x = Vector((0,0,1)).cross(n).normalized(); y = n.cross(x); g = gelenk('Zeichen',e,ort); g.rotation_euler = Matrix((x,y,n)).transposed().to_euler(); g.scale = (r,)*3
    c = mat('chrom_z',(.72,.72,.74),.14); principled(c).inputs['Metallic'].default_value = 1; sw = mat('zeichen_s',(.006,.006,.008),.2)
    def bogen(a, b, r0, k=10): return [(r0*cos(a+(b-a)*i/k),r0*sin(a+(b-a)*i/k)) for i in range(k+1)]
    if art == 'doppelzack':
        ring((0,0,.10),.88,.10,c,g); M_ = [(-1.06,.13),(-.16,.13),(-.34,-.13),(.34,.13),(.16,-.13),(1.06,-.13)]; B_ = [.03,.10,.10,.10,.10,.03]
        for (a,b),(p,q) in zip(zip(M_,M_[1:]),zip(B_,B_[1:])): prisma([(a[0],a[1]-p),(b[0],b[1]-q),(b[0],b[1]+q),(a[0],a[1]+p)] if b[0] > a[0] else [(b[0],b[1]-q),(a[0],a[1]-p),(a[0],a[1]+p),(b[0],b[1]+q)],.12,c,g,.08)
    else:
        zylinder((0,0,.05),1,.10,sw,g); ring((0,0,.10),.97,.05,c,g); ring((0,0,.11),.60,.03,c,g); li = mat('zeichen_l',(.20,.03,.60),.2); we = mat('zeichen_w',(.88,.88,.90),.2)
        for i in range(4): prisma([(0,0)]+bogen(i*pi/2,(i+1)*pi/2,.59),.03,li if i%2 else we,g,.10)
        for b,w in zip('BWM',(.72,0,-.72)): schrift(b,(-.78*sin(w),.78*cos(w),.11),.36,we,g,(0,0,w),.02)
    return g
def profil(P_, x0, x1, m, e):
    """Querschnitt (y,z) in x-Richtung ausgezogen, mit weichen Kanten."""
    n = len(P_); o = netz([(x0,y,z) for y,z in P_]+[(x1,y,z) for y,z in P_],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n)),tuple(2*n-1-i for i in range(n))],m,e); b = o.modifiers.new('k','BEVEL'); b.width = .02; b.segments = 3; return o
class Auto(Wagen):
    """Gemeinsames für die Karosserien aus blech.py: Räder, Seitenscheiben, Innenraum."""
    def k_(s, y, z=0): return (y-s.mi)*s.sk[1],z*s.sk[2]
    def rad_(s, k, y, x, r, ra, speichen, hell, dunkel_, dick=1, sattel=None):
        """Rad mit Radlauf: Loch im Blech, halbrunder dunkler Kasten, Blechkante."""
        f = s.form; sk = s.sk; Y = s.k_(y)[0]; fest = gelenk('Nabe',s.g,(k*x,Y,r)); q = gelenk('Rad',fest); m = mat('reifen',(.02,.02,.024),.75); ring((0,0,0),r-.055,.055,m,q,(0,pi/2,0)); zylinder((0,0,0),r-.008,.17,m,q,(0,pi/2,0),.04); felge(q,k,r*.78,hell,dunkel_,speichen,dick,sattel); s.R.append(q); s.rr = r; b = 'l' if k > 0 else 'r'; zc = (r+.01)/sk[2]; rk = mat('radkasten',(.010,.010,.012),.95)
        f.loch([(y+ra/sk[1]*cos(a),zc+ra/sk[2]*sin(a)) for a in [2*pi*i/60 for i in range(60)]],b); un = float(f.d['unten'](y)); B = [(y+(ra-.004)/sk[1]*cos(a),zc+(ra-.004)/sk[2]*sin(a)) for a in [-.45+(pi+.9)*i/50 for i in range(51)]]; B = [p for p in B if p[1] > un+.004]; f.linie(B,b,f.lack,.050,.007,1); f.linie([(y+(p[0]-y)*.955,zc+(p[1]-zc)*.955) for p in B],b,rk,.030,-.004,1)
        n = 28; v = [(k*xx,Y+(ra-.006)*cos(a),r+.01+(ra-.006)*sin(a)) for xx in (x+.045,.56) for a in [-.02+(pi+.04)*i/n for i in range(n+1)]]; netz(v,[(i,i+1,n+2+i,n+1+i) for i in range(n)]+[tuple(n+1+i for i in range(n+1))],rk,s.A)
    def seiten(s, ges, rand, b0, b1, gv, gh, rahmen):
        """Schwarzer Fensterrahmen, vordere Scheibe klar (s.GL zum Ausblenden), hintere dunkel. b0..b1 = B-Säule."""
        f = s.form; i_ = enger(ges,rand); s.GL = []; c = lambda P_,y,vor: [(min(a,y) if vor else max(a,y),b) for a,b in P_]
        for b in 'lr': f.loch(enger(ges,.012),b); f.flicken(ges,b,rahmen,.005,.04,i_); f.flicken([(b0,min(q[1] for q in ges)+.02),(b1,min(q[1] for q in ges)+.02),(b1,max(q[1] for q in ges)-.012),(b0,max(q[1] for q in ges)-.012)],b,rahmen,.005,.03); s.GL.append(f.flicken(dedupe(c(enger(ges,rand-.006),(b0+b1)/2,True)),b,gv,.003,.05)); f.flicken(dedupe(c(enger(ges,rand-.006),(b0+b1)/2,False)),b,gh,.003,.05)
    def cockpit(s, zb, zr, y, wb, wr, fx, fy, hz, art, himmel):
        """Armaturen, Lenkrad, Schalthebel (s.SH), Sitze, Spiegel, Licht. y = Frontscheibe unten/oben, Dach hinten, Heck; hz = Höhe der Hände."""
        A = s.A; y0,y1,y2,y3 = y; s.zb,s.zr,s.fx,s.fy = zb,zr,fx,fy; W = wb-.09; m4 = art == 'm4'; so = mat('soft',(.040,.040,.045),.62); gs = mat('klavierlack',(.008,.008,.010),.12); ca = mat('carbon',(.030,.030,.034),.28); al = mat('zieralu',(.62,.63,.66),.25); bi = mat('bild_s',(.010,.014,.022),.12); in_ = mat('innenraum',(.022,.022,.026),.9); yl = fy-.43; yd = yl-.17
        quader((0,(y0+y3)/2,.34),(2*W,y3-y0-.1,.05),in_,A,.01); quader((0,(y1+y2)/2+.03,zr-.030),(2*wr-.10,y2-y1-.05,.02),himmel,A,.01); [quader((k*(W+.005),(yd+y3)/2-.25,zb-.30),(.05,y3-yd-.6,.56),so,A,.03) for k in (-1,1)]; [quader((k*(W-.03),fy-.20,zb-.16),(.10,.75,.06),mat('sitz_b',(.05,.22,.42),.6) if m4 else so,A,.02) for k in (-1,1)]
        zt = zb-.035; profil([(y0+.10,zt-.02),(yd-.10,zt),(yd,zt-.035),(yd+.005,zt-.13),(yd-.05,zt-.30),(yd-.16,zt-.55),(y0+.10,zt-.55)],-W,W,so,A); tr = ca if m4 else al
        quader((0,yd+.006,zt-.165),(2*W-.10,.02,.030),tr,A,.006); [quader((x,yd+.008,zt-.10),(.20 if abs(x) < .3 else .15,.02,.055),gs,A,.01) for x in ((-W+.13,W-.13) if m4 else (-W+.13,W-.13,0))]; [quader((x,yd+.020,zt-.10+d),(.13,.008,.006),al,A,0) for x in (-W+.13,W-.13) for d in (-.014,0,.014)]
        if m4:
            t = .16; quader((fx,yd+.05,zt+.015),(.40,.022,.155),bi,A,.008,(-.10,0,0)); quader((fx-.44,yd+.045,zt+.015),(.48,.022,.155),bi,A,.008,(-.10,0,.07)); [quader((fx-.52+.10*i,yd+.066,zt-.005+.022*i),(.075,.004,.010),leucht('m4s%d'%i,((.1,.35,1),(.5,.2,.9),(1,.08,.08))[i],2.5),A,0) for i in range(3)]; quader((fx-.33,yd+.060,zt+.02),(.16,.004,.11),leucht('m4k',(.55,.60,.62),.7),A,0); [ring((fx+d,yd+.066,zt+.015),.052,.005,leucht('m4r',(1,.15,.10),3),A,(pi/2,0,0)) for d in (-.10,.10)]
        else:
            quader((fx,yd+.02,zt+.030),(.36,.16,.10),so,A,.035); quader((fx,yd+.104,zt+.026),(.28,.012,.072),bi,A,.006); quader((fx,yd+.111,zt+.026),(.12,.004,.055),leucht('co_r',(.75,.02,.03),1.6),A,0); schrift('0',(fx,yd+.116,zt+.030),.045,leucht('co_w',(1,1,1),3),A).rotation_euler[2] += pi; quader((0,yd+.035,zt-.095),(.34,.03,.165),bi,A,.012); [quader((-.10+.065*i,yd+.053,zt-.065-.06*j),(.055,.004,.048),leucht('co_r',(.75,.02,.03),1.6),A,0) for i in range(4) for j in (0,1)]; [zylinder((d,yd+.012,zt-.235),.020,.02,al,A,(pi/2,0,0)) for d in (-.07,0,.07)]
        # Lenkrad: unten abgeflacht
        s.LR = gelenk('Lenkrad',A,(fx,yl,hz)); s.LR.rotation_euler = (-.35,0,0); R = .185; P_ = [(R*sin(a),0,max(R*cos(a),-.155 if m4 else -.165)) for a in [2*pi*i/40 for i in range(41)]]; schlauch(P_,.026 if m4 else .023,mat('wildleder',(.030,.030,.034),.85) if m4 else so,s.LR); quader((0,-.02,-.005),(.14,.05,.11),so,s.LR,.03); [quader((d*.105,-.008,.012),(.10,.022,.045),gs,s.LR,.012) for d in (-1,1)]; [schlauch([(d*.030,-.01,-.05),(d*.052 if not m4 else d*.028,-.004,-.155)],.011,al,s.LR) for d in (-1,1)]
        if m4: schlauch([(R*sin(a),0,R*cos(a)) for a in (-.07,0,.07)],.0285,farbe('orange'),s.LR); [quader((d*.095,.010,.050),(.045,.018,.018),leucht('m_taste',(1,.05,.03),.9),s.LR,.006) for d in (-1,1)]
        # Mittelkonsole und Schalthebel
        zk = zb-.36; quader((0,(yd+fy)/2+.16,zk-.10),(.24,fy-yd+.45,.22),so,A,.03); quader((0,yd+.27,zk+.015),(.20,.34,.02),ca if m4 else gs,A,.01); s.SH = gelenk('Schalthebel',A,(0,yd+.24,zk+.02)); schlauch([(0,0,0),(0,.01,.10)],.014,al,s.SH); kugel((0,.01,.135),(.032,.038,.046),gs if m4 else so,s.SH); quader((0,.015,.165),(.035,.05,.012),leucht('hebel_r',(1,.06,.04),1.2) if m4 else al,s.SH,.005); [quader((0,yd+.24+d,zk+.028),(.10,.006,.004),al,A,0) for d in (-.05,0,.05)]; quader((0,fy+.20,zk+.06),(.20,.30,.08),mat('sitz_b',(.05,.22,.42),.6) if m4 else so,A,.03)
        # Sitze
        s.BS = []; sc = mat('sitz_s',(.035,.035,.040),.75); sb = mat('sitz_b',(.05,.22,.42),.6) if m4 else sc; sg = mat('sitz_g',(.75,.72,.08),.6) if m4 else mat('sitz_l',(.45,.47,.50),.7); h = zr-zk-.16
        for k in (-1,1):
            x = k*abs(fx); S_ = gelenk('Sitz',A,(x,fy+.24,zk)); S_.rotation_euler = (-.16,0,0); T_ = [quader((0,0,h*.42),(.30,.11,h*.86),sc,S_,.04),quader((0,.02,h*.90),(.24,.09,h*.24),sb,S_,.04)]+[quader((d*.19,-.045,h*.38),(.10,.17,h*.72),sb,S_,.045) for d in (-1,1)]+[quader((d*.235,-.02,h*.40),(.02,.15,h*.72),sg,S_,.01) for d in ((-1,1) if m4 else ())]+[quader((d*.045,-.058,h*.42),(.014,.006,h*.78),sg,S_,0) for d in (() if m4 else (-1,1))]; T_.append(quader((x,fy-.02,zk-.06),(.44,.50,.14),sb,A,.05))
            if k < 0: s.BS = T_
        quader((0,y3-.72,zk+.16),(2*W-.50,.14,.46),sb,A,.06,(-.25,0,0)); SP = gelenk('Rueckspiegel',A,(0,y1-.02,zr-.15)); quader((0,0,0),(.26,.035,.075),gs,SP,.02); s.SPG = quader((0,.020,0),(.235,.004,.058),mat('spiegelglas',(.75,.80,.85),.02),SP,.002)
        L = bpy.data.lights.new('Innen','POINT'); L.energy = 26; L.shadow_soft_size = .3; L.color = (1,.95,.88); o = bpy.data.objects.new('Innen',L); bpy.context.scene.collection.objects.link(o); o.parent = A; o.location = (-fx*.6,fy-.25,zr-.12); s.IL = L
    def blick(s, was='lenkrad'):
        """Kameraplätze im Innenraum: lenkrad (über die Schulter nach vorn), hebel (auf den Schalthebel)."""
        bpy.context.view_layer.update(); M = s.A.matrix_world; o,z = {'lenkrad':((s.fx-.44,s.fy-.02,s.zr-.27),(s.fx-.10,s.fy-1.0,s.zb-.16)),'hebel':((-s.fx*.95,s.fy+.02,s.zb+.10),(.02,s.fy-.40,s.zb-.27))}[was]; return tuple(M@Vector(o)),tuple(M@Vector(z))
def dedupe(P_):
    o = []
    for p in P_:
        if not o or math.hypot(p[0]-o[-1][0],p[1]-o[-1][1]) > .004: o.append(p)
    while len(o) > 2 and math.hypot(o[0][0]-o[-1][0],o[0][1]-o[-1][1]) < .004: o.pop()
    # Punkte auf der senkrechten Schnittkante: nur die äußeren behalten
    for w in (min(p[0] for p in o),max(p[0] for p in o)):
        g = [p for p in o if abs(p[0]-w) < 1e-9]
        if len(g) > 2: hi,lo = max(q[1] for q in g),min(q[1] for q in g); o = [p for p in o if abs(p[0]-w) > 1e-9 or p[1] in (hi,lo)]
    return o
def zeig(klasse):
    """Testansichten: <aus.png> vorn|seite|hinten|front|innen|lenkrad|hebel"""
    neu(); stadt.licht(); quader((0,0,-.05),(300,300,.1),foto('t_as','worn_asphalt',3.0,(.95,.95,1.0),.5,1.1,.3),None,0); w = (sys.argv[2:]+['vorn'])[0]; in_ = w in ('innen','lenkrad','hebel'); c = klasse(); k = Kam(50)
    if in_: [quader((x,-4-i*3,1.2),(.6,1.5,2.4),farbe('gehweg'),None,.1) for i in range(12) for x in (-5,5)]
    c(0,0,0,0,{'vorn':.62,'seite':pi/2,'hinten':pi-.62,'front':0}.get(w,0)); k((0,-8.6,1.7 if w != 'seite' else 1.25),(0,0,.85),50)
    if in_: p,z = c.innen() if w == 'innen' else c.blick(w); k(p,z,19)
    s = bpy.context.scene; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.resolution_x,s.render.resolution_y = (400,711) if in_ else (900,600); s.render.engine = 'CYCLES'; s.cycles.samples = 14; s.cycles.use_denoising = True; s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
