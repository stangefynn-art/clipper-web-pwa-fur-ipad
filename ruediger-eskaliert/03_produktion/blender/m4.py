"""Sultans schwarzer M4. 3D-Modell: „BMW M4 Competition“ von samsidparty (CC BY 4.0, siehe quellen.md), umlackiert, Markenzeichen abgewandelt.
Test: python m4.py <aus.png> [vorn|seite|hinten|front|innen|lenkrad|hebel]"""
from blech import *
import pathlib
from mathutils import Matrix
MODELLE = pathlib.Path(__file__).resolve().parent.parent/'modelle'
def lade(datei, laenge, sk):
    """Importiert ein GLB, backt die Lage ein und bringt es auf Länge. Gibt {Materialname: [Objekte]} zurück; Schnauze bei -y, Boden bei 0."""
    vor = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(MODELLE/datei)); neu_ = [o for o in bpy.data.objects if o not in vor]; bpy.context.view_layer.update(); O = [o for o in neu_ if o.type == 'MESH']
    for o in O: M = o.matrix_world.copy(); o.parent = None; o.data.transform(M); o.matrix_world.identity()
    [bpy.data.objects.remove(o) for o in neu_ if o not in O]; V = [v for o in O for v in (Vector(c) for c in o.bound_box)]; V = [v.co for o in O for v in o.data.vertices]; lo = [min(v[i] for v in V) for i in range(3)]; hi = [max(v[i] for v in V) for i in range(3)]; f = laenge/(hi[1]-lo[1]); T = Matrix.Diagonal((f*sk[0],f*sk[1],f*sk[2],1))@Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2])); D = {}
    for o in O: o.data.transform(T); D.setdefault(o.material_slots[0].material.name if o.material_slots else '',[]).append(o)
    return D
def mitte_(o): V = [v.co for v in o.data.vertices]; return Vector([(min(v[i] for v in V)+max(v[i] for v in V))/2 for i in range(3)]),[max(v[i] for v in V)-min(v[i] for v in V) for i in range(3)]
def abtrennen(o, lo, hi):
    """Trennt alle Flächen ab, die ganz im Kasten lo..hi liegen, und gibt sie als eigenes Objekt zurück."""
    import bmesh
    teile = []
    for drin in (True,False):
        me = o.data.copy(); b = bmesh.new(); b.from_mesh(me); F = [f for f in b.faces if all(lo[i] <= v.co[i] <= hi[i] for v in f.verts for i in range(3)) != drin]; bmesh.ops.delete(b,geom=F,context='FACES'); b.to_mesh(me); b.free(); teile.append(me)
    n = o.copy(); n.data = teile[0]; bpy.context.scene.collection.objects.link(n); o.data = teile[1]; return n
class M4(Auto):
    def __init__(s, kennz='SUL 10N', fahrer=True):
        s.g = gelenk('BMW'); s.A = gelenk('BAufbau',s.g); s.R = []; A = s.A; D = lade('m4.glb',4.80,(1.18,1.16,1.20)); s.D = D
        st = {'Paint':metallic('lack_m4',(.006,.006,.008),.55,.14),'Glass':scheibe((.30,.34,.38),.10),'WhiteLights':leucht('m4_tag',(.88,.94,1),8),'Metal':mat('alu_d',(.16,.165,.18),.24),'Rubber':mat('reifen',(.018,.018,.022),.75),'MetalScratched':mat('bremse',(.25,.25,.26),.35),'Leather':mat('leder_m4',(.030,.030,.036),.55),'Carbon':mat('carbon',(.018,.018,.021),.24),'Plastic':mat('kunststoff',(.012,.012,.014),.45),'material':leucht('rueck_m4',(1,.02,.02),1.6)}; principled(st['Metal']).inputs['Metallic'].default_value = .9
        for n,L in D.items():
            for o in L:
                if n == 'Badges': o.hide_render = True; continue
                o.data.materials.clear(); o.data.materials.append(st.get(n,st['Plastic'])); o.parent = A
        # Räder: je Reifen ein Gelenk, alles im Umkreis hängt daran
        for r_ in D['Rubber']:
            c,d = mitte_(r_); q = gelenk('Rad',s.g,tuple(c)); s.R.append(q); s.rr = d[2]/2
            for o in D['Rubber']+D['Metal']+D['MetalScratched']:
                if (mitte_(o)[0]-c).length < .25: o.data.transform(Matrix.Translation(-c)); o.parent = q
            k = 1 if c.x > 0 else -1; X = [k*v.co.x for o in D['Metal'] if o.parent == q for v in o.data.vertices if math.hypot(v.co.y,v.co.z) < .05]; zeichen('bwm',(k*((max(X) if X else .10)+.002),0,0),(k,0,0),.042,q)
        zeichen('bwm',(0,-2.700,.868),(0,-.6,.8),.050,A); zeichen('bwm',(0,2.690,1.168),(0,.98,-.19),.056,A); zeichen('bwm',(.443,-.376,1.10),(0,.93,.37),.030,A); schrift('M4EVER',(-.50,2.648,1.162),.060,st['Metal'],A,(pi/2-.15,0,pi),.004)
        s.WS = D['Glass'][0]; s.WS.visible_shadow = False; V = [v.co for v in D['Paint'][0].data.vertices]; s.zr = max(v[2] for v in V); s.zb = s.zr*.70; s.fx,s.fy = .42,.18
        s.IM = [abtrennen(o,(-.24,-1.0,s.zr-.42),(.24,-.15,s.zr-.07)) for n in ('Plastic','Leather','Carbon','Metal') for o in D.get(n,[])]
        y0 = min(v[1] for v in V); y1 = max(v[1] for v in V); s.K1 = kennz_(kennz,A,y0-.03,.60); s.K2 = kennz_(kennz,A,y1-.02,1.02,True); s.glut_ = quader((0,0,.15),(1.5,3.9,.01),leucht('unterboden_m',(.40,.04,1),9),s.g,0); s.glut_.visible_camera = s.glut_.visible_glossy = False
        L = bpy.data.lights.new('Innen','POINT'); L.energy = 26; L.shadow_soft_size = .3; L.color = (1,.95,.88); o = bpy.data.objects.new('Innen',L); bpy.context.scene.collection.objects.link(o); o.parent = A; o.location = (-s.fx*.6,s.fy-.35,s.zr-.16); s.IL = L; s.F = None
        if fahrer: s.F = sultan(1.0); s.F.w.parent = A; s.F.w.location = (s.fx,s.fy,.12); s.F.w.scale = (.60,)*3; [setattr(b,'scale',(.001,)*3) for b in s.F.beine]; s.haltung()
    def innen(s, an=True, *a, **k): [setattr(o,'hide_render',an) for o in s.IM]; return Auto.innen(s,an,*a,**k)
    haltung = Bmw.haltung
if __name__ == '__main__': zeig(M4)
