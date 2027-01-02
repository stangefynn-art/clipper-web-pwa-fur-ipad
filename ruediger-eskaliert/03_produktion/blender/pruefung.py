"""Sucht vor dem Rendern nach Bildfehlern: Autos in Wänden, Bäumen oder Häusern, Arme in Gegenständen.
Aufruf: python pruefung.py <duell_01_film|duell_02_film> [Einstellung,...]   Gewollte Zusammenstöße stehen in GEWOLLT."""
import sys, importlib, math
name = sys.argv[1]; nur = sys.argv[2].split(',') if len(sys.argv) > 2 else None; sys.argv = sys.argv[:1]
import bpy
from mathutils import Vector
import bausteine
_alt = bausteine.Arm.setze; ARME = []
def setze(s, p): _alt(s,p); s.pkt = [Vector(q) for q in p]; ARME.append(s) if s not in ARME else None
bausteine.Arm.setze = setze
M = importlib.import_module(name)
GEWOLLT = {'duell_01_film':{'kurve':'Crash ins Haus','pointe':'Wagen steht im Wohnzimmer'},'duell_02_film':{'haustuer':'fährt durch die Wand','tunnel':'gräbt sich durch den Berg','lawine':'Lawine','alpen':'mäht sich in den Berg'}}.get(name,{})
WEICH = ('dunst','wst','staub','schwaden','glut','wgl','funke','tflamme','jetfl','hitze','abgas','strasse_','scheibe','stosswelle','m_','strich','umland','blinkstern','unterboden','wolke','laub','grashalm','gischt','schnee','wasser','meer','glas','ueber')
def wurzel(o):
    while o.parent: o = o.parent
    return o
def material(o): return o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else '?'
def strahl(sc, dg, a, b, eigen):
    """Erstes festes, sichtbares Objekt zwischen a und b, das nicht zu eigen gehört."""
    d = b-a; L = d.length
    if L < 1e-4: return None
    d.normalize(); p = a.copy(); rest = L
    for _ in range(12):
        ok,ort,_n,_i,o,_m = sc.ray_cast(dg,p,d,distance=rest)
        if not ok: return None
        o = o.original; m = material(o)
        if wurzel(o) not in eigen and not o.hide_render and not any(w in m for w in WEICH) and max(o.dimensions) > .12: return o,m
        q = (ort-p).length+.004; p = p+d*q; rest -= q
        if rest <= 0: return None
    return None
def pruefe(n, a, b, bau):
    M.neu(); ARME.clear(); u = bau(); sc = bpy.context.scene; F = {}; N = max(2,int((b-a)*12)); wagen = [o for o in sc.objects if o.parent is None and o.name.split('.')[0] in ('Corsa','BMW')]; alt = {}
    for i in range(N):
        t = (i+.5)/N*(b-a); u(t); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        for w in wagen:
            W = w.matrix_world; l,br = (2.15,.98) if w.name.startswith('Corsa') else (2.45,1.02); P = [W@Vector((x,y,z)) for x in (-br,0,br) for y,z in ((-l,.62),(l*.9,.72))]
            if W.translation.z < -3 or abs(W.translation.y) > 250 or abs(W.translation.x) > 250: alt.pop(w.name,None); continue
            S_ = [(P[0],P[1]),(P[4],P[5]),(P[0],P[4]),(P[1],P[5]),(P[2],P[3])]
            if w.name in alt and (alt[w.name][2]-P[2]).length < 14: S_ += [(alt[w.name][2],P[2])]
            alt[w.name] = P
            for p,q in S_:
                h = strahl(sc,dg,p,q,{w})
                if h and wurzel(h[0]).name.split('.')[0] not in ('Statist','Ruediger','Sultan'): F.setdefault((w.name.split('.')[0],wurzel(h[0]).name.split('.')[0],h[1]),[]).append(round(t,2))
        for A in ARME:
            r = A.rohr; w = wurzel(r)
            if w.name.split('.')[0] in ('Corsa','BMW') or r.hide_render or max(abs(v) for v in r.matrix_world.translation) > 250 or r.matrix_world.to_scale().x < .05 or r.matrix_world.translation.z < -2: continue
            X = [r.matrix_world@p for p in A.pkt]; h = strahl(sc,dg,X[0],X[1],{w}) or strahl(sc,dg,X[1],X[1]+(X[2]-X[1])*.85,{w})
            if h: F.setdefault((w.name.split('.')[0]+' Arm',h[0].name.split('.')[0],h[1]),[]).append(round(t,2))
    for (w,g,m),z in F.items(): print('HINWEIS' if n in GEWOLLT else 'FEHLER',n,w,'in',g,m,f'{len(z)}x ab {z[0]}s',flush=True)
    if not F: print('OK',n,flush=True)
if __name__ == '__main__':
    for n,a,b,bau in M.SCHNITTE:
        if nur is None or n in nur: pruefe(n,a,b,bau)
