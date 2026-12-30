"""Rendert freigestellte Bausteine für Profilbild und Banner. Aufruf: python kanalbilder.py <Ordner>"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from bausteine import *
aus = pathlib.Path(sys.argv[1]).resolve()
def mach(name, b, h, bau):
    neu(); bau(); s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; r.film_transparent = True; r.resolution_x, r.resolution_y, r.resolution_percentage = b, h, 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.use_persistent_data = False; r.threads_mode = 'FIXED'; r.threads = 2
    s.cycles.samples = 32; s.cycles.use_denoising = True; s.cycles.max_bounces = 4; s.view_settings.look = 'AgX - Punchy'; s.view_settings.exposure = .6; r.filepath = str(aus/(name+'.png')); bpy.ops.render.render(write_still=True); print('FERTIG', name, flush=True)
def kopf(): welt((1,.88,.74),.9); sonne((.85,-.25,-.6),4.5); flaeche((-2.5,-3,2.6),(0,0,1.8),90,2); flaeche((2.2,1.6,2.8),(0,0,1.9),160,1,(1,.55,.25)); ruediger(3,.6,brauen=.12,blick=(0,-.1)); kamera((-.30,-3.0,1.78),(.0,0,1.86),46)
def ganz(): welt((1,.88,.74),.9); sonne((.85,-.25,-.6),4.5); flaeche((-2.5,-3,2.6),(0,0,1.4),120,2); flaeche((2.4,1.8,2.8),(0,0,1.5),220,1,(1,.55,.25)); ruediger(5,.7,arm_r=((.40,0,1.24),(.62,-.02,1.08),(.80,-.02,1.10))); tonne((1.22,.05,.04)); taube((1.12,.02,1.255),-.5); kamera((.3,-6.0,1.3),(.45,0,1.22),40)
def delle(): welt((.3,.35,.5),.6); sonne((1.0,.15,-.5),5); mond((0,0,0),1.5,True); kamera((0,-9,.2),(0,0,0),70)
mach('kopf',1000,1000,kopf); mach('ganz',900,1100,ganz); mach('mond',700,700,delle)
