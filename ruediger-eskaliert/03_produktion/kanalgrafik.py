"""Setzt Profilbild, YouTube-Banner und Titelbild zusammen. Aufruf: python kanalgrafik.py <Ordner Bausteine> <Ausgabeordner> [Titelbild-Hintergrund.png]"""
import sys, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
Q, A = Path(sys.argv[1]), Path(sys.argv[2]); CR, AU, OR, PE = (255,244,222), (62,22,58), (255,118,30), (8,92,98); F = lambda s: ImageFont.truetype(str(Path(__file__).parent/'schrift'/'Baloo2-ExtraBold.ttf'), s)
def strahlen(w, h, c1, c2, cx, cy, n=22):
    im = Image.new('RGBA', (w*2, h*2), c1); d = ImageDraw.Draw(im); r = 2*(w+h)
    for i in range(n): a, b = 2*math.pi*i/n, 2*math.pi*(i+.5)/n; d.polygon([(cx*2,cy*2),(cx*2+r*math.cos(a),cy*2+r*math.sin(a)),(cx*2+r*math.cos(b),cy*2+r*math.sin(b))], fill=c2)
    return im.resize((w, h), Image.LANCZOS)
def text(d, xy, t, g, farbe, rand, anker='mm'): d.text((xy[0]+rand*.3, xy[1]+rand*.7), t, font=F(g), fill=AU, stroke_width=rand, stroke_fill=AU, anchor=anker); d.text(xy, t, font=F(g), fill=farbe, stroke_width=rand, stroke_fill=AU, anchor=anker)
lade = lambda n: Image.open(Q/(n+'.png')).convert('RGBA')
im = strahlen(1000, 1000, OR+(255,), (255,146,52,255), 500, 520); k = lade('kopf').crop((205,170,775,740)).resize((1000,1000), Image.LANCZOS); im.alpha_composite(k); im.convert('RGB').save(A/'profilbild_1000x1000.png')
W, H = 2560, 1440; im = Image.new('RGBA', (W, H), (16,10,34,255)); d = ImageDraw.Draw(im); random.seed(4)
for _ in range(700): x, y, r = random.random()*W, random.random()*H, random.choice((1,1,2,2,3)); d.ellipse((x-r,y-r,x+r,y+r), fill=(255,240,214,random.randint(90,255)))
m = lade('mond').resize((400,400), Image.LANCZOS); im.alpha_composite(m, (1690,505)); g = lade('ganz'); g = g.resize((int(g.width*.47), int(g.height*.47)), Image.LANCZOS); im.alpha_composite(g, (500,470))
# Sicherer Bereich von YouTube: 1546x423 in der Mitte (x 507-2053, y 508-931)
d = ImageDraw.Draw(im); text(d, (1320,768), 'eskaliert', 146, OR, 14); text(d, (1320,628), 'Rüdiger', 146, CR, 14); d.text((1320,768), 'eskaliert', font=F(146), fill=OR, anchor='mm'); f = F(44); t = 'Kleine Aufgabe. Knappe Frist.'; b = f.getlength(t); d.rounded_rectangle((1320-b/2-26,856,1320+b/2+26,922), 18, fill=PE, outline=CR, width=4); d.text((1320,888), t, font=f, fill=CR, anchor='mm'); im.convert('RGB').save(A/'youtube_banner_2560x1440.png')
im.crop((507,508,2053,931)).convert('RGB').save(Q/'banner_sicher.png')
if len(sys.argv) > 3:
    im = Image.open(sys.argv[3]).convert('RGBA').resize((1080,1920), Image.LANCZOS); d = ImageDraw.Draw(im); text(d, (540,1290), 'MÜLL', 250, OR, 22); text(d, (540,1480), 'RAUSBRINGEN', 138, CR, 18); d.rounded_rectangle((330,300,750,410), 28, fill=CR, outline=AU, width=8); d.text((540,354), 'FOLGE 1', font=F(74), fill=AU, anchor='mm'); im.convert('RGB').save(A/'titelbild_folge_01_1080x1920.png')
