"""Fotografierte Materialien (Poly Haven, CC0), Himmel, Glas und echtes Laub."""
from bausteine import *
import pathlib
TEX = pathlib.Path(__file__).parent.parent/'texturen'
def bild(n, farbig=True):
    b = bpy.data.images.load(str(TEX/n), check_existing=True); b.colorspace_settings.name = 'sRGB' if farbig else 'Non-Color'; return b
def _mix(nt, art, a, b, f=1.0):
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = art; m.inputs[0].default_value = f if not hasattr(f,'links') else 0
    if hasattr(f,'links'): nt.links.new(f, m.inputs[0])
    for s, x in ((m.inputs[6],a),(m.inputs[7],b)):
        if hasattr(x,'links'): nt.links.new(x, s)
        else: s.default_value = (*x,1)
    return m.outputs[2]
def foto(name, tex, meter=2.0, ton=None, bump=.4, hell=1.0, schmutz=.35, dreh=0, sockel=False, glanz=1.0):
    """Material aus Fotos, von allen Seiten projiziert. meter = Kantenlänge einer Kachel. ton färbt ein. sockel: unten etwas dunkler."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = mat(name, (1,1,1), .8); nt = m.node_tree; p = principled(m); N, V = nt.nodes, nt.links.new; co = N.new('ShaderNodeTexCoord'); ma = N.new('ShaderNodeMapping'); ma.inputs['Scale'].default_value = (1/meter,)*3; ma.inputs['Rotation'].default_value = (0,0,dreh); V(co.outputs['Object'], ma.inputs[0])
    def t(e, f):
        q = N.new('ShaderNodeTexImage'); q.image = bild(f'{tex}_{e}', f); q.projection = 'BOX'; q.projection_blend = .15; V(ma.outputs[0], q.inputs[0]); return q.outputs[0]
    c = t('diff_1k.jpg', True)
    if ton: c = _mix(nt, 'MULTIPLY', c, tuple(x*hell for x in ton))
    elif hell != 1: c = _mix(nt, 'MULTIPLY', c, (hell,)*3)
    if schmutz:
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .55; n.inputs['Detail'].default_value = 7; V(co.outputs['Object'], n.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[0].color = (1-schmutz,1-schmutz,1-schmutz*1.08,1); r.color_ramp.elements[1].position = .62; V(n.outputs[0], r.inputs[0]); c = _mix(nt, 'MULTIPLY', c, r.outputs[0])
    if sockel:
        s = N.new('ShaderNodeSeparateXYZ'); V(co.outputs['Object'], s.inputs[0]); r = N.new('ShaderNodeValToRGB'); d = N.new('ShaderNodeMath'); d.operation = 'DIVIDE'; d.inputs[1].default_value = 6; V(s.outputs[2], d.inputs[0]); r.color_ramp.elements[0].color = (.62,.58,.54,1); r.color_ramp.elements[1].position = .45; V(d.outputs[0], r.inputs[0]); c = _mix(nt, 'MULTIPLY', c, r.outputs[0])
    V(c, p.inputs['Base Color']); ro = N.new('ShaderNodeMath'); ro.operation = 'MULTIPLY'; ro.inputs[1].default_value = glanz; V(t('rough_1k.jpg', False), ro.inputs[0]); V(ro.outputs[0], p.inputs['Roughness'])
    if bump: b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .03; V(t('disp_1k.png', False), b.inputs['Height']); V(b.outputs[0], p.inputs['Normal'])
    return m
def fensterglas():
    """Dünne Scheibe: spiegelt schräg stark, lässt gerade durchsehen."""
    if 'fensterglas' in bpy.data.materials: return bpy.data.materials['fensterglas']
    m = bpy.data.materials.new('fensterglas'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, V = nt.nodes, nt.links.new; o = N.new('ShaderNodeOutputMaterial'); mi = N.new('ShaderNodeMixShader'); f = N.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.9; tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.80,.88,.90,1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .03
    V(f.outputs[0], mi.inputs[0]); V(tr.outputs[0], mi.inputs[1]); V(g.outputs[0], mi.inputs[2]); V(mi.outputs[0], o.inputs[0]); return m
def blattmat(name, farbe):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = mat(name, farbe, .55); nt = m.node_tree; N, V = nt.nodes, nt.links.new; p = principled(m); o = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); t = N.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = (min(1,farbe[0]*1.9),min(1,farbe[1]*1.7),farbe[2]*.7,1); mi = N.new('ShaderNodeMixShader'); mi.inputs[0].default_value = .38; V(p.outputs[0], mi.inputs[1]); V(t.outputs[0], mi.inputs[2]); V(mi.outputs[0], o.inputs[0])
    i = N.new('ShaderNodeObjectInfo'); h = N.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value = (*farbe,1); r = N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .75; r.inputs['To Max'].default_value = 1.25; V(i.outputs['Random'], r.inputs[0]); V(r.outputs[0], h.inputs['Value']); V(h.outputs[0], p.inputs['Base Color']); return m
def laub(kugeln, n, gr, farben, e, seed=1, innen=.55):
    """Einzelne geknickte Blätter auf Kugeln verteilt. kugeln: [(x,y,z,r)]. Je Farbe ein Netz."""
    rnd = random.Random(seed); D = [([],[]) for _ in farben]; ges = sum(k[3]**2 for k in kugeln)
    for x,y,z,r in kugeln:
        for _ in range(int(n*r*r/ges)):
            d = Vector((rnd.gauss(0,1),rnd.gauss(0,1),rnd.gauss(0,1))).normalized(); q = r*(innen+(1-innen)*rnd.random()**.5)*rnd.uniform(.92,1.12); c = Vector((x,y,z))+d*q; nn = (d+Vector((rnd.gauss(0,.5),rnd.gauss(0,.5),rnd.gauss(.3,.5)))).normalized(); a = nn.cross(Vector((rnd.gauss(0,1),rnd.gauss(0,1),rnd.gauss(0,1)))).normalized(); b = nn.cross(a); s = gr*rnd.uniform(.7,1.3); v, f = D[rnd.randrange(len(D))]; k = len(v)
            v += [c-a*s, c-b*s*.48-a*s*.1+nn*s*.14, c+a*s-nn*s*.18, c+b*s*.48-a*s*.1+nn*s*.14]; f += [(k,k+1,k+2),(k,k+2,k+3)]
    for (v,f),fa in zip(D,farben):
        if v: netz([tuple(p) for p in v], f, fa, e)
GRUENE = lambda: [blattmat('blatt0',(.09,.22,.035)), blattmat('blatt1',(.15,.30,.045)), blattmat('blatt2',(.055,.15,.035))]
def himmel(datei='himmel_tag.jpg', dreh=0, staerke=1.0, heben=0):
    w = bpy.data.worlds.new('Himmel'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N, V = nt.nodes, nt.links.new; bg = next(n for n in N if n.type == 'BACKGROUND'); co = N.new('ShaderNodeTexCoord'); ma = N.new('ShaderNodeMapping'); ma.inputs['Rotation'].default_value = (0,heben,dreh); t = N.new('ShaderNodeTexEnvironment'); t.image = bild(datei); V(co.outputs['Generated'], ma.inputs[0]); V(ma.outputs[0], t.inputs[0]); V(t.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = staerke
