"""Rohbild fürs Blitzerfoto: Rüdiger allein, frontal von oben, volle Fahrt. Aufruf: python blitzfoto.py <aus.png>"""
import folge_01_film as F, sys
from folge_01_film import *
neu(); P = F._jagd(8); L = Rennen(0); L(1.0,lambda t: 6-0*t,lambda t: 62,1); P(1.0,6); L.R.K.rotation_euler = (-.30,0,.10); k = Kam(50); k((-1.3,-1.4,3.1),(.05,6,1.35),50); flaeche((-1.3,-1.4,3.1),(0,6,1.4),700,.6,(1,1,1))
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.use_denoising = True; s.render.resolution_x = 800; s.render.resolution_y = 660; s.view_settings.exposure = .1; s.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
