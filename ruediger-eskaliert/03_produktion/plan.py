"""Verbindet Text und Schnitt der Folgen. Zeile n im Text gehört zur Einstellung n im Schnitt, die letzte Zeile ("Das ham wa gleich.") zum Schluss.
Liest nur Textdateien, braucht kein Blender. Aufruf: python plan.py <Folge>  -> schreibt ton/sprecher/folge_NN.txt (Startzeiten für die Aufnahme)"""
import re, sys, json
from pathlib import Path
HIER = Path(__file__).parent; SATZ = 'Das ham wa gleich.'; T = lambda b: 0 if b == 0 else .36+.47263*b
def folge(n):
    n = int(n); quelle = (HIER/'blender'/f'folge_{n:02d}.py').read_text(encoding='utf-8'); L, b = {}, 0
    for name, takte in re.findall(r"\('(K?\d+)[a-z]?',(\d+),", quelle.split('SCHNITTE = plan(')[1].split('\n')[0]): L[name] = (L[name][0] if name in L else T(b), T(b+int(takte))); b += int(takte)   # 07 und 07b sind zwei Bilder zu Zeile 7
    weg = re.search(r'^WEG = (\{.*\})', quelle, re.M); ort = eval(re.search(r'^ORT = (\{.*\})', quelle, re.M).group(1)); texte = HIER.parent/'02_drehbuecher'/'texte'
    for f in sorted(texte.glob('[0-9]*.txt')):
        for block in re.split(r'^# ', f.read_text(encoding='utf-8'), flags=re.M)[1:]:
            k, *z = block.strip().split('\n'); nr, titel, von, bis = k.split('|')
            if int(nr) == n: return dict(nr=n, titel=titel, von=von, bis=bis, zeilen=[x.split('|')[0] for x in z], schnitt=L, ort=ort, weg=eval(weg.group(1)) if weg else {}, dauer=T(b))
    raise SystemExit(f'Folge {n} nicht gefunden')
def zeiten(f):
    """[(Kennung, Start, Ende, Text, ist Rüdiger)]"""
    o = []; Z = f['zeilen']; letzte = f'{len(Z)-1:02d}'
    for i, t in enumerate(Z, 1):
        a, b = f['schnitt'][letzte if i == len(Z) else f'{i:02d}']; r = t == 'R'
        if i == len(Z): a = b-1.75
        elif i == len(Z)-1: b -= 1.85
        o.append((f'e{i:02d}', round(a+(.02 if r else .15),2), round(b-.05,2), SATZ if r else t, r))
    return o
def untertitel(f):
    """Geschätzte Wortzeiten für Vorschauen ohne Aufnahme."""
    U = []
    for _, a, b, t, r in zeiten(f):
        w = t.split(); g = [len(x)*.055+.12+(.28 if x[-1] in '.,:?' and i < len(w)-1 else 0) for i, x in enumerate(w)]; k = min(1.0, (b-a)/sum(g)); 
        for x, d in zip(w, g): U.append([round(a,3), round(a+d*k,3), x]); a += d*k
        U[-1][1] = round(U[-1][1]+.15,3)
    return U
def uhr(f, name):
    m = lambda s: int(s[:2])*60+int(s[3:]); a, b = m(f['von']), m(f['bis']); b += 1440*(b < a); ziel = next((i for i, t in enumerate(f['zeilen'], 1) if re.search(r'\bUhr\b', t) and i > 5), len(f['zeilen'])-2); q = min(1, (int(name)-1)/max(1, ziel-1)); x = b if int(name) >= ziel else min(b-1, int(a+(b-a)*q)) if b > a else a; return f'{x//60%24}:{x%60:02d}'
if __name__ == '__main__':
    f = folge(sys.argv[1]); p = HIER/'ton'/'sprecher'/f'folge_{f["nr"]:02d}.txt'; p.parent.mkdir(exist_ok=True); p.write_text('\n'.join(f'{k}|{a}|{b}|{t}' for k, a, b, t, r in zeiten(f))+'\n', encoding='utf-8')
    for k, a, b, t, r in zeiten(f):
        d = len(t)*.062+.25*t.count('. ')
        if d > b-a: print(f'{k}: knapp, {d:.1f} s Text auf {b-a:.1f} s: {t}')
    print(p.name, f"{f['dauer']:.1f} s")
