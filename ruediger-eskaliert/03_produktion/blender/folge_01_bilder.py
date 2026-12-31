"""Folge 1 im neuen Look, Szene für Szene als Standbild. Aufruf: python folge_01_bilder.py <Motiv> <aus.png> [Höhe] [Samples]"""
import umgebung
from umgebung import *
def latten(x0, x1, y, luecke=None):
    """Weißer Lattenzaun entlang x, luecke = (von, bis)."""
    N = Netze(); n = int((x1-x0)/.17)
    for i in range(n+1):
        x = x0+i*.17
        if luecke and luecke[0] < x < luecke[1]: continue
        N.q((x,y,.46),(.10,.035,.80+.05*(i%2)),'creme')
    for a,b in ([(x0,x1)] if not luecke else [(x0,luecke[0]),(luecke[1],x1)]): [N.q(((a+b)/2,y+.04,z),(b-a,.035,.07),'creme') for z in (.26,.68)]
    N.fertig(None,.008)
def siedlung(seed=5):
    """Ruhige Vorstadt: Garten und Haus der Hauptfigur in der Mitte, Nachbarn links und rechts, vorn Gehweg und Straße."""
    stadt.licht(); rnd = random.Random(seed); w = foto('m_wiese','leafy_grass',3.0,(.55,1,.40),.8,1.1,.4); quader((0,40,-.06),(160,82,.1),w,None,0); N = Netze()
    N.q((0,-2.35,.0),(120,2.3,.10),'gehweg'); N.q((0,-3.55,.0),(120,.18,.12),'bord'); quader((0,-7.2,-.07),(120,7.2,.1),foto('m_asphalt','asphalt_02',4.0,(1,.98,.97),1.0,1.15,.45,0,False,.92),None,0); quader((-1.3,3.0,-.004),(1.5,8.6,.03),foto('m_weg','concrete_pavers',2.4,(1,.92,.84),.8,1.3,.35),None,.01)
    for i,(x,f) in enumerate(((-22,'putz5'),(-11,'putz2'),(.6,'putz0'),(12,'putz3'),(23.5,'putz1'))): landhaus(x,10.6+(i%2)*1.2,f,0)
    latten(-6.0,6.6,-1.1,(-2.1,-.5)); [quader((x,-1.1,.55),(.16,.16,1.10),farbe('creme'),None,.02) for x in (-2.15,-.45)]
    G = [grasbueschel(70,.15,i,.011,.30) for i in range(3)]; P = [(rnd.uniform(-9,9),-1.0+8.6*rnd.random()**1.4,0,rnd.uniform(.7,1.2)) for _ in range(2600)]; saeen(G,[p for p in P if not -2.15 < p[0] < -.45])
    HE = [busch(None,3+i,520,.055) for i in range(2)]; BL = [busch(q,8+i,130,.05) for i,q in enumerate(((.85,.07,.05),(.95,.42,.04),(.80,.12,.40),(.90,.86,.80),(.95,.70,.06)))]
    for s in (-1,1):   # Hecken zu den Nachbarn und Beete am Haus
        for i in range(26): c,_ = kopie(HE[i%2]); c.location = (s*5.9+.35*(s>0)+rnd.uniform(-.06,.06),-.6+i*.33,.38+.36*(i%2)); q = rnd.uniform(1.45,1.7); c.scale = (q,q,q); c.rotation_euler[2] = i*1.7
    for i in range(46): x = rnd.uniform(-5.0,5.4); c,_ = kopie(BL[i%5]); c.location = (x if not -2.4 < x < -.2 else 3+rnd.random()*2,7.05+rnd.uniform(-.35,.25),.24); q = rnd.uniform(.8,1.15); c.scale = (q,q,q); c.rotation_euler[2] = i
    for i in range(24): c,_ = kopie(BL[i%5]); s = 1 if i%2 else -1; c.location = (-1.3+s*.98,-.6+i*.30,.13); c.scale = (.52,)*3; c.rotation_euler[2] = i*2.1
    B = [baum(11),baum(12),baum(17)]
    for i,(x,y,q) in enumerate(((-4.4,4.6,.85),(4.9,5.2,.72),(-8.5,8,1.3),(8.6,7,1.2),(-16,6,1.2),(17.5,7.5,1.3),(-6,19,1.9),(6,20,2.0),(-14,21,2.1),(15,20,1.9),(0,24,2.2),(25,19,2.1),(-25,20,2.0))): c,_ = kopie(B[i%3]); c.location = (x,y,0); c.scale = (q,)*3; c.rotation_euler[2] = i*1.3
    # Alltag: Briefkasten, Gießkanne, Schubkarre-Ersatz Blumentöpfe, Gartenzwerg, Wäscheleine
    N.z((.55,-.95,.55),.035,1.1,'metall',10); N.q((.55,-.98,1.18),(.40,.28,.30),'rot'); N.q((.55,-1.13,1.22),(.24,.01,.03),'metall'); N.z((2.9,4.2,.62),.05,1.24,'holz',10); N.q((2.9,4.2,1.28),(.40,.34,.04),'holz'); [N.q((2.9+a,4.2,1.70),(.04,.04,.5),'holz') for a in (-.16,.16)]; N.q((2.76,4.2,1.98),(.36,.44,.03),'ziegel',0,-.6); N.q((3.04,4.2,1.98),(.36,.44,.03),'ziegel',0,.6)
    N.z((-3.2,1.2,.16),.15,.30,'tuerkis',18,.13); N.q((-3.42,1.2,.24),(.26,.03,.03),'tuerkis',0,.6)
    for x in (-.2,-2.4): N.z((x,6.9,.20),.20,.40,'putz1',18,.26); c,_ = kopie(BL[0 if x > -1 else 2]); c.location = (x,6.9,.55); c.scale = (.95,)*3
    zwerg = gelenk('Zwerg',None,(2.35,1.3,0)); zylinder((0,0,.16),.13,.30,farbe('tuerkis'),zwerg,(0,0,0),.04); kugel((0,-.01,.38),.11,bpy.data.materials.get('haut') or mat('haut2',(.8,.5,.36),.5),zwerg); kugel((0,-.07,.31),(.09,.06,.11),farbe('weiss'),zwerg); netz([(0,.02,.74)]+[(.12*cos(a*pi/8),.12*sin(a*pi/8),.43) for a in range(16)],[(0,1+a,1+(a+1)%16) for a in range(16)],farbe('rot'),zwerg)
    N.fertig(); A = autos(); [(setattr(c,'location',(x,-9.2,0)),setattr(c,'rotation_euler',(0,0,pi/2))) for c,x in ((kopie(A[2])[0],-13),(kopie(A[4])[0],14))]; weg(A)
    for q in G+HE+BL+B: q.location = (0,300,-50)
def start():
    """Zeile 1: Rüdiger steht mit der Tonne am Gartentor."""
    siedlung(); R = ruediger(0,.1); R.ort(-1.72,-.35,.03,.10); tonne((-.72,-.30,.03)); R.arme[1].setze(GRIFF); R.arme[0].setze(STEH_L); R.K.rotation_euler = (0,0,.12); taube((-.76,-.31,1.235),-.5); k = Kam(30); k((-2.35,-5.9,1.20),(-1.12,1,1.58),30,.02)
def rad():
    """Zeile 2: Das Rad klemmt, Nahaufnahme am Boden, er rüttelt."""
    siedlung(); R = ruediger(0,.1); A = gelenk('Kipp',None,(-1.05,-.45,.03)); A.rotation_euler = (-.10,.13,.35); B = tonne(); B.parent = A; R.ort(-1.25,.75,.03,.05); [a.setze(((a.s*.40,0,1.24),(a.s*.52,-.40,1.10),(a.s*.26,-.80,1.12))) for a in R.arme]; R.K.rotation_euler = (.42,0,.05); k = Kam(24); k((-2.05,-2.55,.34),(-1.02,.1,.92),24,.05)
umgebung.M = {f.__name__: f for f in (start,rad)}
if __name__ == '__main__': umgebung.los()
