"""Zeichnet die Erdkarten für den Komet. Natural Earth (gemeinfrei) für Küsten, NASA Blue Marble (gemeinfrei) für Farben.
Aufruf: python karte.py <Ordner mit land.geojson, lakes.geojson, blue_marble.jpg> <texturen>"""
import sys, json, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
Image.MAX_IMAGE_PIXELS = None; Q, A = Path(sys.argv[1]), Path(sys.argv[2]); BM = Image.open(Q/'blue_marble.jpg').convert('RGB'); L = json.load(open(Q/'land.geojson')); S = json.load(open(Q/'lakes.geojson'))
def karte(l0, l1, b0, b1, w, name, korn):
    h = round(w*(b1-b0)/(l1-l0)); m = Image.new('L',(w,h),0); d = ImageDraw.Draw(m); X = lambda p: ((p[0]-l0)/(l1-l0)*w,(b1-p[1])/(b1-b0)*h)
    for J,f in ((L,255),(S,0)):
        for q in J['features']:
            g = q['geometry']
            for po in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
                r = po[0]; xs = [p[0] for p in r]; ys = [p[1] for p in r]
                if max(xs) < l0 or min(xs) > l1 or max(ys) < b0 or min(ys) > b1: continue
                d.polygon([X(p) for p in r], fill=f); [d.polygon([X(p) for p in o], fill=0) for o in po[1:] if f]
    k = BM.crop((int((l0+180)/360*BM.width),int((90-b1)/180*BM.height),int((l1+180)/360*BM.width),int((90-b0)/180*BM.height))).resize((w,h),Image.BICUBIC); rnd = np.random.default_rng(3)
    n = sum(np.asarray(Image.fromarray((rnd.random((max(2,h//s),max(2,w//s)))*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)*g for s,g in ((4,.2),(16,.3),(60,.5)))/255-.5
    # Blue Marble hat an der Küste blaue Ränder: Landfarbe von innen nach außen ziehen
    a = np.asarray(k,float); meer = (a[...,2] > a[...,0]+6); la = np.where(meer[...,None],np.nan,a); fuell = np.nan_to_num(la); g = (~meer).astype(float); bl = lambda x,r: np.asarray(Image.fromarray(np.clip(x,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)),float)
    r_ = w/90; F = np.stack([bl(fuell[...,i],r_) for i in range(3)],-1)/np.maximum(.03,bl(g*255,r_)[...,None]/255); land = np.where(meer[...,None],F,a); land = np.clip(land*np.array([1.25,1.35,.95])+14,0,255)*(1+korn*n[...,None])
    kn = bl(np.asarray(m,float),w/260)/255; see = np.array([10,52,104])*(1-kn[...,None])+np.array([34,118,142])*kn[...,None]; see = see*(1+.25*n[...,None]); mm = np.asarray(m.filter(ImageFilter.GaussianBlur(.7)),float)[...,None]/255; kue = np.clip(1-abs(mm-.5)*2,0,1)
    o = land*mm+see*(1-mm)+kue*30; Image.fromarray(np.clip(o,0,255).astype('uint8')).save(A/name,quality=90); print(name,w,h)
karte(-180,180,-90,90,4096,'erde_welt.jpg',.3); karte(-20,28,40,66,6144,'erde_europa.jpg',.55)
