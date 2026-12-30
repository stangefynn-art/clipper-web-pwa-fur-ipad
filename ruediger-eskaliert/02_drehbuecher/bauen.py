"""Erzeugt aus daten/folge_XX.txt die Drehbuchtabellen (.md) und eine .json für die Produktion.
Zeilenformat: Ende | Bild | Kamera | Text | Sound | Einblendung   (Beginn = Ende der vorigen Zeile)
Text: 'NAME: Satz'. Ohne Name spricht Rüdiger. '-' = leer."""
import json, re, pathlib
H = pathlib.Path(__file__).parent
z = lambda x: f"{x:g}".replace(".", ",")
for p in sorted((H/"daten").glob("folge_*.txt")):
    zeilen = [l for l in p.read_text(encoding="utf8").splitlines() if l.strip()]
    kopf = dict(l[1:].split(":", 1) for l in zeilen if l.startswith("#"))
    t, szenen = 0.0, []
    for l in zeilen:
        if l.startswith("#"): continue
        f = [x.strip() for x in l.split("|")]
        assert len(f) == 6, (p.name, l)
        ende = float(f[0]); assert ende > t, (p.name, l)
        m = re.match(r"([A-ZÜÖÄ ]+): (.*)", f[3])
        szenen.append(dict(start=t, ende=ende, bild=f[1], kamera=f[2],
            sprecher=None if f[3] == "-" else (m[1] if m else "RÜDIGER"),
            text="" if f[3] == "-" else (m[2] if m else f[3]), sound=f[4], einblendung=f[5]))
        t = ende
    woerter = sum(len(s["text"].split()) for s in szenen)
    o = [f"# {kopf['titel'].strip()}", "", kopf["logline"].strip(), "",
         f"- **Länge:** {z(t)} Sekunden, {len(szenen)} Einstellungen, {woerter} gesprochene Wörter",
         f"- **Bleibender Schaden:** {kopf['schaden'].strip()}", f"- **Taube:** {kopf['taube'].strip()}", "",
         "| Sekunde | Bild | Kamera | Sprechertext | Sound | Einblendung |", "|---|---|---|---|---|---|"]
    for s in szenen:
        txt = "-" if not s["text"] else ("" if s["sprecher"] == "RÜDIGER" else f"**{s['sprecher'].title()}:** ") + f"„{s['text']}“"
        o.append(f"| {z(s['start'])}-{z(s['ende'])} | {s['bild']} | {s['kamera']} | {txt} | {s['sound']} | {s['einblendung']} |")
    o += ["", "**Produktionshinweis:** " + kopf["hinweis"].strip(), ""]
    (H/f"{p.stem}.md").write_text("\n".join(o), encoding="utf8")
    (H/"daten"/f"{p.stem}.json").write_text(json.dumps(dict(titel=kopf["titel"].strip(), szenen=szenen), ensure_ascii=False, indent=1), encoding="utf8")
    print(p.stem, z(t), "s", len(szenen), "Einstellungen", woerter, "Wörter")
