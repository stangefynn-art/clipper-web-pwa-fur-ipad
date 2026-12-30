"""Setzt Titelbilder zusammen. Aufruf: python titelbilder.py <Ordner mit NN.png> <Ausgabeordner>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
CR, AU, OR = (255,244,222), (62,22,58), (255,118,30); S = str(Path(__file__).parent/'schrift'/'Baloo2-ExtraBold.ttf')
T = {1:('MÜLL','RAUSBRINGEN','8:00'), 2:('BRÖTCHEN','HOLEN','18:00'), 3:('BIRNE','WECHSELN','20:00'), 4:('RASEN','MÄHEN','12:00'), 5:('GLAS','ÖFFNEN','18:00')}
def text(d, y, t, g, farbe, r):
    f = ImageFont.truetype(S, g); f = ImageFont.truetype(S, int(g*min(1, 940/f.getlength(t)))); d.text((540+r*.3,y+r*.7), t, font=f, fill=AU, stroke_width=r, stroke_fill=AU, anchor='mm'); d.text((540,y), t, font=f, fill=farbe, stroke_width=r, stroke_fill=AU, anchor='mm')
for n, (a, b, frist) in T.items():
    q = Path(sys.argv[1])/f'{n:02d}.png'
    if not q.exists(): continue
    im = Image.open(q).convert('RGB').resize((1080,1920), Image.LANCZOS); im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.34)).enhance(1.08); d = ImageDraw.Draw(im); text(d, 1300, a, 240, OR, 20); text(d, 1480, b, 150, CR, 18); f = ImageFont.truetype(S, 74); w = f.getlength('BIS '+frist)+70; d.rounded_rectangle((540-w/2,300,540+w/2,410), 28, fill=CR, outline=AU, width=8); d.text((540,353), 'BIS '+frist, font=f, fill=AU, anchor='mm'); im.save(Path(sys.argv[2])/f'titelbild_folge_{n:02d}_1080x1920.png')
