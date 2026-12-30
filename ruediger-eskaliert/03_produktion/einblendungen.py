"""Zeichnet Stempel, Zollstock, Untertitel und Effekte von Folge 1 als durchsichtige Bilder (1080x1920).
Aufruf: python einblendungen.py <untertitel.json> <Ausgabeordner> [Teil/Teile] [Bildliste]"""
import sys, json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
T = lambda b: 0 if b == 0 else .36+.47263*b
FPS, W, H = 24, 1080, 1920; CR, AU, OR = (255,244,222), (62,22,58), (255,118,30); SCHRIFT = str(Path(__file__).parent/'schrift'/'Baloo2-ExtraBold.ttf'); _f = {}
def F(s): s = max(8,int(s)); _f.setdefault(s, ImageFont.truetype(SCHRIFT, s)); return _f[s]
U = json.load(open(sys.argv[1]))
WICHTIG = {'Tonne','Meter.','Minuten.','klemmt.','Rad.','gleich.','Wut.','200!','Dreißigerzone.','2009.','Wolke.','400','Kilometer.','Tritt.','gebraucht.','Fast.','Weiteres.','Farben.','sechs','Restmüll.','mit.','steht.','Altpapier.','900.','Brötchen','zittert.'}
ST = [(0,T(14),'VORGARTEN','7:58',0),(T(15),T(21),'NACHBARSCHAFT','7:58',0),(T(23),T(30),'INNENSTADT','7:58',0),(T(30),T(39),'MÜLLABFUHR, PAUSE','7:59',0),(T(41),T(45),'ÜBER DEN WOLKEN','7:59',0),(T(45),T(52),'LEITER','7:59',0),(T(54),T(65),'MOND','7:59',0),(T(65),T(73),'NORDSEE','7:59',0),
 (T(75),T(75)+.55,'MARS','7:59',0),(T(75)+.55,T(75)+1.75,'NEPTUN','7:59',0),(T(75)+1.75,T(81),'SONNE','7:59',0),(T(81),T(85),'NEPTUN','7:59',0),(T(87),T(98),'RAND DES UNIVERSUMS','7:59',0),(T(98),T(111),'VORGARTEN','8:00',0),(T(111),T(118),'VERSICHERUNG','8:01',0),(T(118),T(126),'VORGARTEN','8:01',0)]
# Roter Faden: Entfernung der Tonne bis zur Straße. Zeitfenster, Anfang, Ende in Metern
WEG = [(2.3,T(14),3,3),(T(15),T(21),3,420),(T(23),T(30),420,9500),(T(41),T(45),9500,12000),(T(54),T(65),12000,384400e3),(T(75),T(81),384400e3,4.5e12),(T(87),T(93),4.5e12,1e30),(T(98)+.2,T(102)+2.95,0,0)]
def weg(t):
    for a, b, v0, v1 in WEG:
        if a <= t < b:
            u = min(1, max(0, (t-a-.1)/1.1)); v = v1 if u >= 1 or v0 == v1 else math.exp(math.log(v0)+(math.log(v1)-math.log(v0))*(1-(1-u)**2))
            w = 'ZU WEIT' if v > 1e20 else f'{v/1e12:.1f} Mrd. km'.replace('.',',',1) if v >= 1e12 else f'{v/1e9:.0f} Mio. km' if v >= 1e9 else f'{v/1e3:,.0f} km'.replace(',','.') if v >= 1000 else f'{v:.0f} m'
            return 'BIS ZUR STRASSE: '+w, v0 == 0
# Zeitfenster, Startwert, Endwert, Status, Glieder vorher, nachher
ZS = [(T(8),T(14),1,1,'hätte gereicht',2,2),(T(15),T(21),1,12,'Nachbar guckt',2,3),(T(23),T(30),12,340,'Nachbar ruft an',3,4),(T(41),T(52),340,18000,'Nachbar zieht um',4,5),(T(54),T(65),18000,5e6,'Kontinent zieht um',5,6),(T(75)+.62,T(81),5e6,9e10,'Sonne beschwert sich',6,8),(T(87),T(98),9e10,9e15,'nicht versichert',8,10)]
def zahl(v):
    if v >= 1e15: return 'ZU VIEL'
    if v >= 1e12: return f'{v/1e12:.0f} Bio.'
    if v >= 1e9: return f'{v/1e9:.0f} Mrd.'
    if v >= 1e6: return f'{v/1e6:.0f} Mio.'
    return f'{int(v):,}'.replace(',', '.')
def txt(d, xy, t, f, fill, sw=0, anker='mm'):
    if sw: d.text((xy[0]+sw*.35, xy[1]+sw*.7), t, font=f, fill=AU, stroke_width=sw, stroke_fill=AU, anchor=anker)
    d.text(xy, t, font=f, fill=fill, stroke_width=sw, stroke_fill=AU, anchor=anker)
def lege(im, x, cx, cy, skala=1, dreh=0, a=1):
    if skala <= .02 or a <= 0: return
    x = x.resize((max(1,int(x.width*skala)), max(1,int(x.height*skala))), Image.LANCZOS).rotate(dreh, expand=True, resample=Image.BICUBIC)
    if a < 1: x.putalpha(x.getchannel('A').point(lambda p: int(p*a)))
    e = Image.new('RGBA', im.size); e.paste(x, (int(cx-x.width/2), int(cy-x.height/2))); im.alpha_composite(e)
_s = {}
def stempel(ort, uhr, frist):
    k = (ort, uhr, frist)
    if k not in _s:
        f = F(58); b = f.getlength(ort); bu = f.getlength(uhr); w = int(b+bu+120); im = Image.new('RGBA', (w+20, 230 if frist else 140)); d = ImageDraw.Draw(im); d.rounded_rectangle((12,14,w+12,132), 24, fill=AU+(120,)); d.rounded_rectangle((6,6,w+6,124), 24, fill=CR, outline=AU, width=7)
        d.rounded_rectangle((14,14,14+bu+44,116), 16, fill=AU); d.text((36+bu/2,66), uhr, font=f, fill=CR, anchor='mm'); d.text((14+bu+44+22+b/2,66), ort, font=f, fill=AU, anchor='mm')
        if frist: d.rounded_rectangle((30,138,300,216), 20, fill=OR, outline=AU, width=6); d.text((165,178), 'FRIST 8:00', font=F(44), fill=CR, anchor='mm')
        _s[k] = im
    return _s[k]
def zollstock(t):
    for a, b, v0, v1, status, n0, n1 in ZS:
        if a <= t < b:
            u = min(1, max(0, (t-a-.05)/.9)); u = 1-(1-u)**3
            if status == 'nicht versichert': u = min(1, max(0, (t-a)/2.4))
            v = v1 if u >= 1 or v0 == v1 else math.exp(math.log(v0)+(math.log(v1)-math.log(v0))*u); n = n0+(n1-n0)*u; im = Image.new('RGBA', (560,1120)); d = ImageDraw.Draw(im); h = 98; y0 = 1100; vz = int(n); rest = n-vz
            for i in range(vz+(rest > .02)):
                hh = h if i < vz else h*rest; y1 = y0-i*h; x = 12+(i%2)*9; d.rounded_rectangle((x,y1-hh-8,x+50,y1), 10, fill=CR if i%2 == 0 else (248,216,164), outline=AU, width=5)
                for j in range(1,5):
                    if j*h/5 < hh: d.line((x+4,y1-j*h/5,x+(28 if j%2 else 18),y1-j*h/5), fill=AU, width=4)
            y = max(70, y0-n*h+26) if v1 > 1 else y0-90; z = 1+.10*math.sin(min(1,u)*math.pi); d.polygon([(74,y),(104,y-22),(104,y+22)], fill=OR, outline=AU); w = zahl(v); txt(d, (112,y-6), w if w == 'ZU VIEL' else w+' Rüd', F(68*z), OR, 9, 'lm'); txt(d, (112,y+54), status, F(42), CR, 7, 'lm'); return im
ZX, ZY = 290, 660
def bild(t):
    im = Image.new('RGBA', (W,H)); saug = max(0, t-T(93)-.10)
    for a, b, ort, uhr, frist in ST:
        if a <= t < b:
            if a == T(87) and saug: q = min(1, saug/1.25)**2; lege(im, stempel(ort,uhr,0), 480+(560-480)*q+240*math.sin(q*7)*(1-q), 250+(800-250)*q, 1-q, 4+500*q); break
            q = t-a; k = 1+.9*max(0, 1-q/.13); s = stempel(ort, uhr, frist and t > 2.3); br = min(1, 960/s.width); lege(im, s, 40+s.width*br/2+4*math.sin(q*60)*math.exp(-q*14), 250+(45 if s.height > 200 else 0), k*br, 2.5, min(1, q/.05+.2)); break
    q = weg(t)
    if q:
        f = F(46); w = int(f.getlength(q[0])); d = ImageDraw.Draw(im); d.rounded_rectangle((52,328,52+w+44,408), 20, fill=(20,125,95) if q[1] else OR, outline=AU, width=6); d.text((74+w/2,367), q[0], font=f, fill=CR, anchor='mm', stroke_width=3, stroke_fill=AU)
    if t < T(93) or saug < 1.5:
        z = zollstock(t)
        if z is not None:
            if t >= T(93):   # bricht in Stücke und wird eingesaugt
                for i in range(9):
                    st = z.crop((0,i*124,560,(i+1)*124)); q = min(1, max(0, saug-.05*(8-i))/1.0)**2; x0, y0 = ZX, ZY-560+i*124+62; w = .8*q*6; lege(im, st, x0+(560-x0)*q+200*math.sin(w+i)*q*(1-q)*2, y0+(800-y0)*q, 1-q, (i%3-1)*220*q)
            else: im.alpha_composite(z, (ZX-280, ZY-560+(120)))
    if T(45) <= t < T(52):
        q = t-T(45); h = 3+int(q/.12)*4 if q < .72 else 27*math.exp((q-.72)*3.62); w = f'{h:,.0f} m'.replace(',','.') if h < 1000 else f'{h/1000:,.0f} km'.replace(',','.'); lege(im, tafel(w), 800, 480, 1+.05*math.sin(q*40), -3)
    for a, b, w in U:
        if a <= t < b:
            q = min(1, (t-a)/.09); s = .72+.40*q-.12*max(0, min(1, (t-a-.09)/.08)); g = 205 if w == 'gleich.' else 168 if w in WICHTIG else 142; g = min(g, 142*960/max(1, F(142).getlength(w))); y = 1400 if t < T(111) or t > T(118) else 1390; x = 540+(8*math.sin(t*90) if w == 'gleich.' and t-a < .5 else 0); d = ImageDraw.Draw(im); txt(d, (x,y), w, F(g*s), OR if w in WICHTIG else CR, 17); break
    if 52.15 <= t < T(111): q = min(1, (t-52.15)/.12); lege(im, band('1 Rüd hätte gereicht.'), 540, 1400, .7+.3*q, -2)
    if t >= T(118)+1.75: q = min(1, (t-T(118)-1.75)/.15); lege(im, band('Was soll Rüdiger als', 'Nächstes erledigen?'), 540, 1470, .7+.3*q, -2)
    for t0, dauer, st in ((T(15),.12,.75),(T(54)+1.2,.14,.8),(T(41)+.76,.08,.45),(T(93)+2.08,.06,.6),(T(118),.10,.6),(c0+.0,0,0)):
        if dauer and t0 <= t < t0+dauer: im = Image.alpha_composite(im, Image.new('RGBA', (W,H), (255,246,228,int(255*st*(1-(t-t0)/dauer)))))
    return im
c0 = 0; _b = {}
def tafel(w): im = Image.new('RGBA', (560,190)); txt(ImageDraw.Draw(im), (280,95), w, F(112), OR, 13); return im
def band(*z):
    if z not in _b:
        f = F(70); w = int(max(f.getlength(x) for x in z)+90); h = 60+78*len(z); im = Image.new('RGBA', (w+20,h+20)); d = ImageDraw.Draw(im); d.rounded_rectangle((14,16,w+14,h+14), 30, fill=AU+(130,)); d.rounded_rectangle((5,5,w+5,h+5), 30, fill=OR, outline=AU, width=8)
        for i, x in enumerate(z): d.text((w/2+5, 44+78*i+ (h-60-78*len(z))/2+22), x, font=f, fill=CR, anchor='mm', stroke_width=5, stroke_fill=AU)
        _b[z] = im
    return _b[z]
if __name__ == '__main__':
    aus = Path(sys.argv[2]); aus.mkdir(parents=True, exist_ok=True); k, n = map(int, (sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/')); L = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else range(int(T(126)*FPS))
    for i in L:
        if len(sys.argv) > 4 or i % n == k: bild(i/FPS).save(aus/f'{i:05d}.png', compress_level=1)
