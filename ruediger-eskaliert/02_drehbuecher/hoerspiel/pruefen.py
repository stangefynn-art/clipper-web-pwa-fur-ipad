"""Prüft die Hörspielfassung und schreibt Lesefassung und reinen Sprechertext. Aufruf: python pruefen.py"""
import re, pathlib
D = pathlib.Path(__file__).parent; H = '# Folgen 1 bis 10 als Hörspiel\n\nNormal = was man sieht, eingerückt = Erzähler im Video, fett = Rüdiger.\n'; V = '# Sprechertext für das Voice-over, Folgen 1 bis 10\n\nJeder Block hat höchstens 500 Zeichen. "Das ham wa gleich." fehlt, der Satz ist schon aufgenommen.\n'
for b in re.split(r'^# ', '\n'.join((D/f).read_text() for f in ('01-05.txt','06-10.txt')), flags=re.M)[1:]:
    L = b.strip().split('\n'); n, t = L[0].split('|'); E = [z[2:] for z in L[1:] if z[0] == 'E']; r = sum(z == 'R' for z in L); w = sum(len(z.split()) for z in E)
    lang = [s for z in E for s in re.split(r'(?<=\.) ', z) if len(s.split()) > 9]
    print(n, t, '| Sätze', len(E), 'Wörter', w, 'Zeichen', len(' '.join(E)), 'R', r, *lang)
    assert r == 3 and L[-1] == 'R' and 'zitter' in E[-1] and any('leider' in z for z in E[-3:])
    H += f'\n## Folge {n}: {t}\n\n' + '\n\n'.join('**Rüdiger: Das ham wa gleich.**' if z == 'R' else ('> ' if z[0] == 'E' else '')+z[2:] for z in L[1:]) + '\n'
    B = ['']
    for z in E: B = B[:-1]+[(B[-1]+' '+z).strip()] if len(B[-1])+len(z) < 499 else B+[z]
    V += f'\n## Folge {n}: {t}\n' + ''.join(f'\nTeil {i+1}\n```\n{x}\n```\n' for i, x in enumerate(B))
(D/'hoerspiel_01-10.md').write_text(H); (D/'sprechertext_01-10.md').write_text(V)
