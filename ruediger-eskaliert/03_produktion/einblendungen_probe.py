"""Einblendungen der Probeszene Innenstadt. Aufruf: python einblendungen_probe.py <Bilder> <Ausgabe> [Bildliste]"""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from einblendungen import *
from PIL import ImageOps, ImageEnhance
U = [(.37,.60,'Er'),(.60,1.0,'schiebt'),(1.0,1.14,'mit'),(1.14,1.75,'Gefühl.'),(2.02,2.18,'Das'),(2.18,2.58,'Gefühl'),(2.58,2.86,'ist'),(2.86,3.65,'Wut.'),(5.98,6.12,'Er'),(6.12,6.34,'wird'),(6.34,7.15,'geblitzt.'),(7.25,7.50,'Zu'),(7.50,8.25,'Fuß.')]
def foto(p):
    b = Image.open(p).convert('L'); w, h = b.size; b = b.crop((int(w*.12),int(h*.32),int(w*.88),int(h*.74))).resize((520,512), Image.LANCZOS); b = ImageOps.colorize(ImageEnhance.Contrast(ImageOps.autocontrast(b, 1)).enhance(1.15), (18,20,26), (246,243,234)); k = Image.new('RGBA', (560,660), (250,247,238,255)); k.paste(b, (20,20)); d = ImageDraw.Draw(k); d.text((280,592), '47 STATT 30', font=F(76), fill=(190,30,25), anchor='mm'); return k
if __name__ == '__main__':
    B, aus = Path(sys.argv[1]), Path(sys.argv[2]); aus.mkdir(parents=True, exist_ok=True); p = B/'00141.png'; FO = foto(p) if p.exists() else None; ST = stempel('INNENSTADT', '07:58', 0)
    for i in ([int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(198)):
        t = i/24; im = Image.new('RGBA', (W,H)); br = min(1, 960/ST.width); k = 1+.9*max(0, 1-t/.13); lege(im, ST, 40+ST.width*br/2, 250, k*br, 2.5, 1)
        if FO and 5.98 <= t < 6.62: q = min(1, (t-5.98)/.12); lege(im, FO, 640, 660, .75+.25*q, 7-4*q)
        for a, b, w in U:
            if a <= t < b: v = w in ('Wut.','geblitzt.','Fuß.','Gefühl.'); q = min(1, (t-a)/.09); s = .72+.40*q-.12*max(0, min(1, (t-a-.09)/.08)); g = F(int((190 if v else 150)*s)); ImageDraw.Draw(im).text((W/2,1330), w, font=g, fill=OR if v else CR, anchor='mm', stroke_width=14, stroke_fill=AU)
        im.save(aus/f'{i:05d}.png', compress_level=1)
