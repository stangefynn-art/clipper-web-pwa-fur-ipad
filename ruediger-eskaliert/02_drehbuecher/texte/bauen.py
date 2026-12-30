"""Macht aus den Textdateien eine lesbare Datei mit allen Erzähltexten und Szenenplänen und prüft die Stilregeln.
Aufruf: python 02_drehbuecher/texte/bauen.py"""
import re
from pathlib import Path
O = Path(__file__).parent; o = ['# Erzähltexte und Szenenpläne, Folgen 1 bis 30', '', 'Fassung 1, zum Feilen. **R** = Rüdiger selbst: "Das ham wa gleich." Alles andere spricht der Erzähler. Folge 1 steht in [folge_01_text.md](../folge_01_text.md).', '']; warn = []; F = []
for f in ('02-10', '11-20', '21-30'):
    for b in re.split(r'^# ', (O/f'{f}.txt').read_text(), flags=re.M)[1:]:
        k, *z = b.strip().split('\n'); n, titel, von, bis = k.split('|'); z = [x.split('|') for x in z]; F.append((int(n), titel, z)); w = sum(len(t.split()) for t, _ in z if t != 'R')
        o += [f'## {n}. Rüdiger {titel}', '', f'Start {von}, Frist {bis}, {w} Wörter', '', '| Nr. | Text | Bild |', '|---|---|---|'] + [f"| {i} | {'**R: Das ham wa gleich.**' if t == 'R' else t} | {bild} |" for i, (t, bild) in enumerate(z, 1)] + ['']
        T = [t for t, _ in z]; ganz = ' '.join(T)
        if T.count('R') < 3 or T[-1] != 'R': warn.append(f'{n}: Signature-Satz {T.count("R")}x')
        if 'leider' not in ganz: warn.append(f'{n}: Pointe ohne leider')
        if 'zitter' not in T[-2]: warn.append(f'{n}: Schluss ohne zittert')
        if '!' in ganz: warn.append(f'{n}: Ausrufezeichen')
        warn += [f'{n}: {len(s.split())} Wörter: {s.strip()}' for s in re.split(r'[.?]', ganz) if len(s.split()) > 9]
assert [x[0] for x in F] == list(range(2, 31)); (O/'alle_folgen.md').write_text('\n'.join(o)); print(len(F), 'Folgen'); print('\n'.join(warn) or 'alle Regeln eingehalten')
