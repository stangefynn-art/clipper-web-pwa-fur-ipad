"""Rüdigers türkiser Corsa E (Dreitürer). 3D-Modell: „Opel Corsa E 2014-2019“ von Merc_TV (Angabe dort: CC BY 4.0, siehe quellen.md), umlackiert, Markenzeichen abgewandelt.
Test: python corsa_e.py <aus.png> [vorn|seite|hinten|front|innen|lenkrad|hebel]"""
from m4 import *
import re
WEG = re.compile(r'RHD|rhd|vaux|dmg|airbag|rollcage|corsa_engine|transmission|logo|badge|_opel|bumper_F2|bumper_R2|exhaust_tips2|seat_[LR]2|seats_R2|headlight_[LR][23]|corsa_wheel\w|fueltank|radiator|suspension|hub|halfshaft|strut|coil')
WEG_M = re.compile(r'^(fuel|temp|bootscreen|invis|engine|ibishu|mechanical|screw|brake)')
def raus_rund(o, a, mitte, rad):
    """Löscht Flächen im Umkreis rad um mitte, gemessen quer zur Achse a (Markenzeichen)."""
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data); i,j = [q for q in (0,1,2) if q != a]; F = [f for f in b.faces if all(math.hypot(v.co[i]-mitte[0],v.co[j]-mitte[1]) < rad for v in f.verts)]; bmesh.ops.delete(b,geom=F,context='FACES'); b.to_mesh(o.data); b.free()
class CorsaE(Auto):
    def __init__(s, kennz='RÜD 56', fahrer=True, knoepfe=2, lack=(.050,.36,.335)):
        s.g = gelenk('Corsa'); s.A = gelenk('CAufbau',s.g); s.R = []; s.IM = []; A = s.A; vor = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(MODELLE/'corsa.glb')); neu_ = [o for o in bpy.data.objects if o not in vor]; bpy.context.view_layer.update()
        gs = mat('klavierlack',(.008,.008,.010),.10); ch = mat('chrom',(.60,.60,.62),.16); principled(ch).inputs['Metallic'].default_value = 1; sw = mat('kunststoff',(.016,.016,.018),.5); so = mat('soft',(.035,.035,.040),.62); alu = mat('alu',(.55,.56,.58),.22); principled(alu).inputs['Metallic'].default_value = .8; rg = mat('glasrot',(.40,.006,.008),.06); principled(rg).inputs['Alpha'].default_value = .75; gk = scheibe((.55,.68,.72),.07); lg = scheibe((.75,.80,.84),.10); gd = scheibe((.02,.03,.035),.55); bi = leucht('co_r',(.75,.02,.03),.45)
        st = {'paint':metallic('lack_corsa_e',lack),'glass':gk,'glass_red':rg,'glossy_rough':gs,'plastic':sw,'silver_rough':ch,'leather_black':so,'interior_leather':so,'perfo':so,'carpet':mat('teppich',(.025,.025,.028),.95),'main':mat('radkasten',(.010,.010,.012),.95),'mirror':mat('spiegelglas',(.75,.80,.85),.02),'stitches':mat('naht',(.45,.47,.50),.7),'run_F':leucht('tagfahr',(.92,.96,1),5),'GPS':leucht('co_gps',(.05,.22,.26),.5),'gauges_screen':leucht('co_gps',(.05,.22,.26),.5),'gauges_analog':gs,'gauges_digital':bi,'needle':leucht('nadel',(1,.1,.05),3),'runbrake':leucht('brems_e',(1,.03,.02),1.4),'darkred':mat('dunkelrot',(.20,.01,.01),.3),'reflector_red':rg,'red':bi,'hazard':bi,'intsymbs':leucht('symbole',(.8,.8,.85),.6),'steersymbs':leucht('symbole',(.8,.8,.85),.6),'seatbelt':sw,'speaker':sw,'doortags':sw}
        f = (1.20,1.17,1.22); H = .030; T = Matrix.Diagonal((*f,1))@Matrix.Translation((0,.115,H)); rad = []
        for o in [o for o in neu_ if o.type == 'MESH']:
            n = o.material_slots[0].material.name.replace('corsa_','') if o.material_slots else ''; p = o.parent.name if o.parent else ''; M = o.matrix_world.copy()
            if WEG.search(p) or WEG_M.search(n): bpy.data.objects.remove(o); continue
            o.parent = None; o.matrix_world.identity(); m = st.get(n) or (leucht('blink_s',(1,.42,.05),.5) if n.startswith('signal') else ch if 'silver' in n else gs if 'glossy' in n else sw); m = gd if p in ('corsa_sideglass_RL','corsa_sideglass_RR','corsa_backlight') else lg if 'headlightglass' in p else m
            if p in ('corsa_wheel','corsa_tire'): o.data.transform(Matrix.Diagonal((1.22,)*3+(1,))@M); m = mat('reifen',(.018,.018,.022),.75) if 'tire' in p else {'silver_rough':alu,'glossy_rough':gs}.get(n,gs); rad.append(o); n == 'silver_rough' and raus_rund(o,0,(0,0),.050)
            else:
                o.data.transform(T@M); o.parent = A
                if p == 'corsa_steer_LHD' and n == 'silver_rough': raus_rund(o,1,(.325*f[0],(.925+H)*f[2]),.062)
                if 'windshield' in p: s.WS = o; o.visible_shadow = False
                if 'intmirror' in p: s.IM.append(o)
                if 'shifter' in p: s.__dict__.setdefault('SHO',[]).append(o)
            o.data.materials.clear(); o.data.materials.append(m)
        [bpy.data.objects.remove(o) for o in neu_ if o.name in bpy.data.objects and o.type != 'MESH'] if 0 else None
        r = .322*1.22; s.rr = r
        for k in (-1,1):
            for y in (-1.255,1.262):
                q = gelenk('Rad',s.g,(k*.728*f[0],(y+.115)*f[1],r)); s.R.append(q); zylinder((k*.118,0,0),.048,.03,gs,q,(0,pi/2,0),.008); zylinder((k*.02,0,0),.17,.03,mat('bremse',(.25,.25,.26),.35),q,(0,pi/2,0))
                for o in rad: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = q; c.rotation_mode = 'XYZ'; c.rotation_euler = (0,0,0 if k > 0 else pi)
        [bpy.data.objects.remove(o) for o in rad]; s.zr = 1.49*f[2]; s.zb = .98*f[2]; s.fx,s.fy = .325*f[0],.20
        zeichen('doppelzack',(0,-2.362,.730),(0,-1,0),.078,A); zeichen('doppelzack',(0,2.262,1.105),(0,1,.12),.074,A); zeichen('doppelzack',(s.fx,-.289,1.182),(0,.82,.57),.032,A); [zeichen('doppelzack',(.136 if q.location.x > 0 else -.136,0,0),(1 if q.location.x > 0 else -1,0,0),.036,q) for q in s.R]; schrift('OPA',(-.37,2.240,1.0),.095,ch,A,(pi/2,0,pi+.20),.006)
        s.K1 = kennz_(kennz,A,(-2.14+.115)*f[1]-.02,.50); s.K2 = kennz_(kennz,A,(1.90+.115)*f[1]+.02,.66,True)
        L = bpy.data.lights.new('Innen','POINT'); L.energy = 26; L.shadow_soft_size = .3; L.color = (1,.95,.88); o = bpy.data.objects.new('Innen',L); bpy.context.scene.collection.objects.link(o); o.parent = A; o.location = (-s.fx*.6,s.fy-.30,s.zr-.14); s.IL = L
        s.KR = gelenk('Klorolle',A,(-.30,1.72,1.30)); zylinder((0,0,0),.11,.17,mat('haekel',(1,.35,.55),.9),s.KR); kugel((0,0,.10),(.10,.10,.08),mat('haekel',(1,.35,.55),.9),s.KR); s.BS = []; s.F = None
        if fahrer: s.F = ruediger(knoepfe,.5); s.F.w.parent = A; s.F.w.location = (s.fx,s.fy,.33); s.F.w.scale = (.59,)*3; [setattr(b,'scale',(.001,)*3) for b in s.F.beine]; s.haltung()
    def innen(s, an=True, *a, **k): [setattr(o,'hide_render',an) for o in s.IM]; return Auto.innen(s,an,*a,**k)
    def haltung(s, q=0):
        """0 = beide Hände am Lenkrad, 1 = Hände ratlos hoch."""
        [a.setze(armmix(((a.s*.38,-.02,1.26),(a.s*.62,-.46,1.10),(a.s*.27,-.84,1.42)),((a.s*.38,0,1.26),(a.s*.58,-.24,1.28),(a.s*.46,-.48,1.62)),q)) for a in s.F.arme]
if __name__ == '__main__': zeig(CorsaE)
