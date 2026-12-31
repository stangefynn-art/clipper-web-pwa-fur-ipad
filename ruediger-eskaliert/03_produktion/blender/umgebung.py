"""Standbilder der Umgebung. Aufruf: python umgebung.py <Motiv> <aus.png> [Höhe] [Samples]"""
from probe_stadt import *
def einkaufsstrasse(mit=True):
    strasse(); A = autos(); parker(A,[(j,3.35,30-j*7.0,0) for j in range(12) if j != 3]+[(j+2,-3.35,33-j*6.4,pi) for j in range(12) if j != 3]); g,_ = kopie(A[4]); g.location = (-1.55,20,0); g.rotation_euler[2] = pi; weg(A); passanten(leute(),GEHER)(.2,6)
    if mit: L = Lauf(.95); L(.40,lambda t: 11.2-V*t)
    k = Kam(24); k((-.75,.6,1.55),(.35,9,2.65),24)
M = {'strasse': einkaufsstrasse, 'strasse_leer': lambda: einkaufsstrasse(False)}
if __name__ == '__main__':
    neu(); gpu = grafikkarte(); M[sys.argv[1]](); s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; c = s.cycles; c.device = 'GPU' if gpu else 'CPU'; h = int(sys.argv[3]) if len(sys.argv) > 3 else 1920; c.samples = int(sys.argv[4]) if len(sys.argv) > 4 else 64
    c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 10; c.sample_clamp_indirect = 6; r.resolution_x, r.resolution_y = h*9//16, h; r.image_settings.file_format = 'PNG'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = float(os.environ.get('RUEDI_EV','.35')); t = time.time(); r.filepath = str(pathlib.Path(sys.argv[2]).resolve()); bpy.ops.render.render(write_still=True); print('BILD', round(time.time()-t,1))
