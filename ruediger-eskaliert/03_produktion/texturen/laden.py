"""Lädt die fotografierten Materialien (Poly Haven, CC0) in diesen Ordner. Aufruf: python laden.py"""
import urllib.request as u, pathlib, concurrent.futures as c
B = 'https://huggingface.co/datasets/hanshuo123i/polyhaven-textures-1k/resolve/main/'; O = pathlib.Path(__file__).parent
N = 'asphalt_02 worn_asphalt rectangular_paving concrete_pavers red_brick_pavers white_rough_plaster white_stucco plastered_wall_04 red_brick_03 brown_brick_02 clay_roof_tiles_02 grey_roof_tiles oak_wood_planks granite_tile bark_brown_02 leafy_grass knitted_fleece'.split()
def f(p):
    z = O/p.split('/')[-1]
    if not z.exists():
        try: z.write_bytes(u.urlopen(B+p, timeout=60).read())
        except Exception as e: return p+' '+str(e)
if __name__ == '__main__':
    with c.ThreadPoolExecutor(8) as x: print([r for r in x.map(f, [f'{n}/{n}_{a}' for n in N for a in ('diff_1k.jpg','rough_1k.jpg','disp_1k.png')]) if r] or 'alles da')
    from PIL import Image; Image.MAX_IMAGE_PIXELS = None; H = 'https://huggingface.co/datasets/Azily/polyhaven_outdoor/resolve/main/'
    for a, b in (('kloofendal_48d_partly_cloudy_puresky','himmel_tag'),('kloppenheim_05_puresky','himmel_abend')):
        if not (O/(b+'.jpg')).exists(): import io; Image.open(io.BytesIO(u.urlopen(H+a+'_8k.png', timeout=120).read())).convert('RGB').resize((6144,3072), Image.LANCZOS).save(O/(b+'.jpg'), quality=92)
