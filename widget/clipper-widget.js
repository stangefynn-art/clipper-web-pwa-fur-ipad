// Variables used by Scriptable.
// These must be at the very top of the file. Do not edit.
// icon-color: pink; icon-glyph: film;

// Clipper-Widget: erinnert ans Posten und führt eine Checkliste pro Video.
// Es postet nie selbst, kennt keine Passwörter und nutzt kein Internet.

const DATEI = "clipper-widget-daten.json", VORHER = "clipper-widget-daten-vorher.json", ORT = "clipper-widget-ort.json";
const PLATTFORMEN = ["TikTok", "YouTube"];
// lang: in der App. kurz: im Widget. tun: Satz für die nächste Aktion.
const SCHRITTE = [
  { lang: "Clip geprüft und angenommen", kurz: "Clip geprüft", tun: () => "Noch nicht geprüft" },
  { lang: "Qualitätsprüfung in Ordnung", dazu: "Ton, Untertitel, Bildausschnitt", kurz: "Qualität passt", tun: () => "Qualität prüfen" },
  { lang: "TikTok-Version exportiert", kurz: "TikTok-Export", tun: () => "TikTok-Version exportieren" },
  { lang: "YouTube-Shorts-Version exportiert", kurz: "Shorts-Export", tun: () => "Shorts-Version exportieren" },
  { lang: "Titel, Beschreibung und Hashtags kopiert", kurz: "Texte kopiert", tun: () => "Titel und Texte kopieren" },
  { lang: "Auf das richtige Konto gewechselt", kurz: "Konto passt", tun: k => "Auf " + k + " wechseln" },
  { lang: "Gepostet", kurz: "Gepostet", tun: () => "Jetzt posten" },
  { lang: "In der Liste als gepostet eingetragen", kurz: "Eingetragen", tun: () => "In der Liste eintragen" },
];
const VORBEREITUNG = 4, GEPOSTET = 6;      // Schritte 1 bis 4 gehen jederzeit, ab Schritt 5 erst kurz vor der Post-Zeit
const MIN = 60000, BALD = 30 * MIN, KULANZ = 10 * MIN;

const farbe = (hell, dunkel) => Color.dynamic(new Color(hell), new Color(dunkel));
const F = {
  grund: farbe("#FFFFFF", "#1C1C1E"), text: farbe("#1C1C1E", "#FFFFFF"), grau: farbe("#5F5F66", "#AEAEB4"), flaeche: farbe("#F3F3F6", "#2C2C2F"),
  spur: farbe("#E3E3E8", "#3F3F44"), akzent: farbe("#D81B60", "#FF5C93"), rot: farbe("#C40018", "#FF6961"), gelb: farbe("#9A6200", "#FFC233"), gruen: farbe("#1B7A3D", "#4CD471"),
};

// ---------- Daten ----------
const leer = () => ({ version: 1, konten: [], clips: [], kampagnen: [], vorlauf: 10 });
const lokal = FileManager.local(), pfad = (fm, name) => fm.joinPath(fm.documentsDirectory(), name);
function speicherort() {
  const p = pfad(lokal, ORT);
  try { if (lokal.fileExists(p) && JSON.parse(lokal.readString(p)).icloud) return FileManager.iCloud(); } catch (e) { logError(e); }
  return lokal;
}
let fm = speicherort();
function pruefen(o) {
  if (!o || typeof o !== "object" || !Array.isArray(o.clips) || !Array.isArray(o.konten)) throw new Error("Das ist keine Sicherung dieses Widgets.");
  const id = x => x && typeof x.id === "string", zeit = z => (typeof z === "string" && !isNaN(datum(z)) ? z : null);
  return {
    version: 1, vorlauf: Number.isFinite(o.vorlauf) ? o.vorlauf : 10,
    konten: o.konten.filter(id).map(k => ({ id: k.id, name: String(k.name ?? "") })),
    clips: o.clips.filter(id).map(c => ({ id: c.id, name: String(c.name ?? "Clip"), konto: c.konto ?? null, plattform: PLATTFORMEN.includes(c.plattform) ? c.plattform : "TikTok", zeit: zeit(c.zeit), schritte: SCHRITTE.map((_, i) => !!c.schritte?.[i]), gepostet_am: zeit(c.gepostet_am) })),
    kampagnen: (Array.isArray(o.kampagnen) ? o.kampagnen : []).filter(k => id(k) && zeit(k.frist)).map(k => ({ id: k.id, name: String(k.name ?? "Kampagne"), frist: k.frist })),
  };
}
async function laden(ort = fm) {
  let fehler = null;
  for (const name of [DATEI, VORHER]) {
    const p = pfad(ort, name); if (!ort.fileExists(p)) continue;
    try { if (ort !== lokal && !ort.isFileDownloaded(p)) await ort.downloadFileFromiCloud(p); return pruefen(JSON.parse(ort.readString(p))); } catch (e) { fehler = e; logError(e); }
  }
  if (fehler) throw new Error("Die gespeicherten Daten sind gerade nicht lesbar. Bitte später noch einmal öffnen oder eine Sicherung einlesen.");
  return leer();
}
function speichern(d, ort = fm) {
  const p = pfad(ort, DATEI), alt = pfad(ort, VORHER);
  if (ort.fileExists(p)) { try { const s = ort.readString(p); JSON.parse(s); ort.writeString(alt, s); } catch (e) { logError(e); } }
  ort.writeString(p, JSON.stringify(d, null, 1));
}
let d = leer();
/** Jede Änderung liest zuerst den neuesten Stand, damit nichts Altes darüber geschrieben wird. */
async function aendern(tun) { d = await laden(); tun(d); speichern(d); await erinnerungenPlanen(); }
const neueId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);

// ---------- Zeit und Text ----------
const zwei = n => String(n).padStart(2, "0");
const iso = t => `${t.getFullYear()}-${zwei(t.getMonth() + 1)}-${zwei(t.getDate())}T${zwei(t.getHours())}:${zwei(t.getMinutes())}`;
const datum = s => { const m = /^(\d{4})-(\d\d)-(\d\d)(?:T(\d\d):(\d\d))?/.exec(s ?? ""); return m ? new Date(+m[1], m[2] - 1, +m[3], +(m[4] ?? 0), +(m[5] ?? 0)) : new Date(NaN); };
const tag = t => iso(t).slice(0, 10), jetzt = () => new Date(), plusTage = (t, n) => new Date(t.getFullYear(), t.getMonth(), t.getDate() + n);
const uhr = t => `${zwei(t.getHours())}:${zwei(t.getMinutes())}`;
const tagText = t => { const n = jetzt(); return tag(t) === tag(n) ? "heute" : tag(t) === tag(plusTage(n, 1)) ? "morgen" : tag(t) === tag(plusTage(n, -1)) ? "gestern" : `${["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"][t.getDay()]} ${t.getDate()}.${t.getMonth() + 1}.`; };
const wann = t => (tag(t) === tag(jetzt()) ? uhr(t) : `${tagText(t)}, ${uhr(t)}`);
const kontoName = c => d.konten.find(k => k.id === c.konto)?.name ?? "ohne Konto";
const wohin = c => (c.konto ? "auf " + kontoName(c) : "ohne Konto") + ` (${c.plattform})`;

// ---------- Was ist dran? ----------
const erledigt = c => c.schritte.filter(Boolean).length, fertig = c => c.schritte.every(Boolean), istGepostet = c => c.schritte[GEPOSTET], offenerSchritt = c => c.schritte.indexOf(false);
const ampel = c => (istGepostet(c) ? "gepostet" : erledigt(c) ? "arbeit" : "offen");
const AMPEL = { offen: { bild: "circle", farbe: F.rot, wort: "Offen", punkt: "🔴" }, arbeit: { bild: "circle.lefthalf.filled", farbe: F.gelb, wort: "In Arbeit", punkt: "🟡" }, gepostet: { bild: "checkmark.circle.fill", farbe: F.gruen, wort: "Gepostet", punkt: "🟢" } };
const zuSpaet = c => !istGepostet(c) && !!c.zeit && jetzt() - datum(c.zeit) > KULANZ;
const fristVorbei = k => tag(jetzt()) > k.frist.slice(0, 10);
const nachZeit = (a, b) => (a.zeit ?? "9").localeCompare(b.zeit ?? "9");
/** Videos des Tages: heute gepostet, oder noch offen und nicht erst an einem späteren Tag geplant. */
const heute = () => { const t = tag(jetzt()); return d.clips.filter(c => (istGepostet(c) ? (c.gepostet_am ?? "").slice(0, 10) === t : !c.zeit || c.zeit.slice(0, 10) <= t)); };
const tagesstand = () => { const h = heute(); return { alle: h.length, gepostet: h.filter(istGepostet).length }; };
function naechste() {
  const n = jetzt(), offen = d.clips.filter(c => !fertig(c));
  const faellig = offen.filter(c => !istGepostet(c) && c.zeit && datum(c.zeit) - n <= BALD).sort(nachZeit)[0];
  if (faellig) { const spaet = zuSpaet(faellig), z = wann(datum(faellig.zeit)); return { clip: faellig, spaet, oben: spaet ? "Überfällig" : "Jetzt posten", titel: faellig.name, unten: `${z} ${wohin(faellig)}`, satz: `${spaet ? "Überfällig" : "Jetzt posten"}: ${faellig.name} ${wohin(faellig)}, ${z}` }; }
  const machbar = offen.find(c => { const i = offenerSchritt(c); return i < VORBEREITUNG || i > GEPOSTET || !c.zeit || istGepostet(c); });
  if (machbar) { const s = SCHRITTE[offenerSchritt(machbar)].tun(machbar.konto ? kontoName(machbar) : "das richtige Konto"), z = machbar.zeit && !istGepostet(machbar) ? wann(datum(machbar.zeit)) + " " : ""; return { clip: machbar, oben: machbar.name, titel: s, unten: z + wohin(machbar), satz: `${machbar.name}: ${s}` }; }
  const wartet = [...offen].sort(nachZeit)[0];
  if (wartet && wartet.zeit.slice(0, 10) === tag(n)) { const z = uhr(datum(wartet.zeit)); return { clip: wartet, oben: "Nächster Post", titel: wartet.name, unten: `${z} ${wohin(wartet)}`, satz: `${z} posten: ${wartet.name} ${wohin(wartet)}` }; }
  if (!d.clips.length) return { clip: null, leer: true, oben: "Clipper", titel: "Noch keine Videos", unten: "Tippen zum Anlegen", satz: "Noch keine Videos" };
  const unten = wartet ? `Nächster Post: ${wann(datum(wartet.zeit))}` : "Nichts steht an";
  return { clip: wartet ?? null, ruhe: true, oben: "Clipper", titel: "Alles erledigt", unten, satz: "Alles erledigt" };
}
/** Post-Zeiten und Fristen, das Früheste zuerst. Für Fristen bleibt immer ein Platz. */
function termine(max) {
  const posts = d.clips.filter(c => !istGepostet(c) && c.zeit).sort(nachZeit).map(c => ({ clip: c, zeit: wann(datum(c.zeit)), text: `${kontoName(c)} ${c.plattform}`, rot: zuSpaet(c), sort: c.zeit }));
  const fristen = [...d.kampagnen].sort((a, b) => (a.frist < b.frist ? -1 : 1)).map(k => ({ kampagne: k, zeit: tagText(datum(k.frist)).replace(/^\S+ /, ""), text: "Frist: " + k.name, rot: fristVorbei(k), sort: k.frist.slice(0, 10) + "T23:59" }));
  const f = fristen.slice(0, Math.max(1, max - Math.min(3, posts.length))), p = posts.slice(0, max - Math.min(f.length, max - 1));
  return [...p, ...f].slice(0, max).sort((a, b) => (a.sort < b.sort ? -1 : 1));
}

// ---------- Erinnerungen (Mitteilungen von iOS) ----------
const VORSATZ = "clipper-widget-";
const link = (p = {}) => `scriptable:///run/${encodeURIComponent(Script.name())}` + (Object.keys(p).length ? "?" + Object.entries(p).map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join("&") : "");
async function erinnerungenPlanen() {
  try {
    const alt = (await Notification.allPending()).map(n => n.identifier).filter(i => i.startsWith(VORSATZ)); if (alt.length) await Notification.removePending(alt);
    const plan = [], n = jetzt();
    for (const c of d.clips) {
      if (istGepostet(c) || !c.zeit) continue; const t = datum(c.zeit), wo = `${c.name} ${wohin(c)}`, ziel = link({ aktion: "clip", clip: c.id });
      if (d.vorlauf > 0) plan.push({ id: c.id + "-vor", t: new Date(+t - d.vorlauf * MIN), titel: `In ${d.vorlauf} Minuten posten`, text: `${wo}, ${uhr(t)}`, ziel });
      plan.push({ id: c.id + "-jetzt", t, titel: "Jetzt posten", text: wo, ziel }, { id: c.id + "-nach", t: new Date(+t + 30 * MIN), titel: "Noch nicht abgehakt", text: `${wo}, geplant war ${uhr(t)}`, ziel });
    }
    for (const k of d.kampagnen) { const t = datum(k.frist); for (const [z, v, w] of [["a", -1, "morgen"], ["b", 0, "heute"]]) { const x = plusTage(t, v); x.setHours(10); plan.push({ id: k.id + z, t: x, titel: `Frist ${w}: ${k.name}`, text: "Die Kampagne endet " + w + ".", ziel: link() }); } }
    // iOS merkt sich höchstens 64 geplante Mitteilungen pro App. Die nächsten 60 reichen, jede Änderung plant neu.
    for (const p of plan.filter(p => p.t > n).sort((a, b) => a.t - b.t).slice(0, 60)) {
      const m = new Notification(); m.identifier = VORSATZ + p.id; m.threadIdentifier = "clipper"; m.title = p.titel; m.body = p.text; m.sound = "default"; m.openURL = p.ziel; m.setTriggerDate(p.t); await m.schedule();
    }
  } catch (e) { logError(e); }
}

// ---------- Widgets ----------
/** Maße der Widgets je Gerät (kleine Kante des Bildschirms): Höhe klein/mittel, Breite mittel/groß, Höhe groß. */
function masse() {
  const g = Device.screenSize(), k = Math.min(g.width, g.height), l = Math.max(g.width, g.height);
  const t = Device.isPad() ? [[1190, 188, 412, 412], [1000, 170, 378, 378], [950, 162, 350, 350], [834, l < 1150 ? 150 : 155, l < 1150 ? 327 : 342, l < 1150 ? 327 : 342], [815, 155, 342, 342], [800, 146, 320, 320], [0, 141, 305, 305]]
    : [[428, 170, 364, 382], [414, l < 800 ? 157 : 169, l < 800 ? 348 : 360, l < 800 ? 357 : 379], [390, 158, 338, 354], [375, l < 700 ? 148 : 155, l < 700 ? 321 : 329, l < 700 ? 324 : 345], [360, 155, 329, 345], [0, 141, 292, 311]];
  const [, klein, breit, hoch] = t.find(x => k >= x[0]); return { klein, breit, hoch };
}
function schrift(ort, s, groesse, art = "regular", f = F.text, zeilen = 1) {
  const t = ort.addText(String(s)); t.font = { regular: Font.regularSystemFont, medium: Font.mediumSystemFont, semibold: Font.semiboldSystemFont, bold: Font.boldSystemFont }[art](groesse); if (f) t.textColor = f; t.lineLimit = zeilen; t.minimumScaleFactor = 0.7; return t;
}
/** Text am linken Rand. Scriptable setzt schmalen Inhalt sonst in die Mitte eines Stapels mit fester Breite. */
function links(ort, ...rest) { const z = stapel(ort, true), t = schrift(z, ...rest); z.addSpacer(); return t; }
function symbol(ort, name, groesse, f) { const s = SFSymbol.named(name); s.applyFont(Font.mediumSystemFont(groesse)); const b = ort.addImage(s.image); b.imageSize = new Size(groesse, groesse); if (f) b.tintColor = f; return b; }
function stapel(ort, quer, o = {}) { const s = ort.addStack(); quer ? s.layoutHorizontally() : s.layoutVertically(); if (quer) s.centerAlignContent(); s.spacing = o.abstand ?? 0; if (o.b || o.h) s.size = new Size(o.b ?? 0, o.h ?? 0); return s; }
/** Fortschrittsring. Die Zahl steht als echter Text darin, damit sie in Hell und Dunkel lesbar bleibt. */
function ring(ort, anteil, zahl, b, weiss) {
  const z = new DrawContext(), p = 3; z.size = new Size(b * p, b * p); z.opaque = false; z.respectScreenScale = false; const dick = b * 0.11 * p, r = (b * p - dick) / 2, m = b * p / 2;
  const viele = Math.max(2, Math.ceil(anteil * 160)), punkte = Array.from({ length: viele + 1 }, (_, i) => { const w = Math.min(1, anteil) * i / viele * 2 * Math.PI - Math.PI / 2; return new Rect(m + r * Math.cos(w) - dick / 2, m + r * Math.sin(w) - dick / 2, dick, dick); });
  const spur = new Path(); spur.addEllipse(new Rect(dick / 2, dick / 2, r * 2, r * 2)); z.addPath(spur); z.setLineWidth(dick); z.setStrokeColor(new Color(weiss ? "#FFFFFF" : "#8E8E93", 0.3)); z.strokePath();
  if (anteil > 0) { z.setFillColor(new Color(weiss ? "#FFFFFF" : "#EC3A78")); for (const q of punkte) z.fillEllipse(q); }
  const s = stapel(ort, true, { b, h: b }); s.backgroundImage = z.getImage(); schrift(s, zahl, b * 0.28, "bold", weiss ? Color.white() : F.text); return s;
}
function balken(ort, anteil, breite, h = 8) { const s = stapel(ort, true, { b: breite, h }); s.cornerRadius = h / 2; s.backgroundColor = F.spur; if (anteil > 0) { const v = s.addStack(); v.size = new Size(Math.max(h, breite * anteil), h); v.cornerRadius = h / 2; v.backgroundColor = F.akzent; } s.addSpacer(); }
const obenFarbe = a => (a.spaet ? F.rot : F.akzent);
function haken(ort, c, i, breite, h) {
  const an = c.schritte[i], dran = i === offenerSchritt(c), s = stapel(ort, true, { b: breite, h, abstand: 7 }); s.setPadding(0, 8, 0, 6); s.cornerRadius = 8; s.backgroundColor = F.flaeche; if (dran) { s.borderWidth = 1.5; s.borderColor = F.akzent; }
  s.url = link({ aktion: "haken", clip: c.id, schritt: i, an: an ? 0 : 1 });
  symbol(s, an ? "checkmark.circle.fill" : "circle", 17, an ? F.gruen : dran ? F.akzent : F.grau); schrift(s, SCHRITTE[i].kurz, 14, dran ? "semibold" : "regular", an ? F.grau : F.text); s.addSpacer();
}
function terminZeilen(ort, max, breite, h) {
  links(ort, "Erinnerungen", 12, "semibold", F.grau); const l = termine(max); if (!l.length) links(ort, "Keine Termine", 13, "regular", F.grau);
  for (const t of l) { const s = stapel(ort, true, { b: breite, h, abstand: 5 }); s.url = t.clip ? link({ aktion: "clip", clip: t.clip.id }) : link({ aktion: "kampagnen" }); if (t.rot) symbol(s, "exclamationmark.circle.fill", 12, F.rot); links(stapel(s, true, { b: Math.ceil(t.zeit.length * 7.4) + 2 }), t.zeit, 13, "semibold", t.rot ? F.rot : F.text); schrift(s, t.text, 13, "regular", t.rot ? F.rot : F.text); s.addSpacer(); }
}
function uebersicht(ort, zeilen, breite, h) {
  const st = tagesstand(); links(ort, `${st.gepostet} von ${st.alle} heute gepostet`, 12, "semibold", F.grau);
  let l = heute(); const platz = zeilen * 2, mehr = l.length > platz ? l.length - platz + 1 : 0;
  if (mehr) l = [...l.filter(c => !istGepostet(c)), ...l.filter(istGepostet)].slice(0, platz - 1); if (!l.length) links(ort, "Keine Videos für heute", 13, "regular", F.grau);
  for (let r = 0; r < Math.ceil((l.length + (mehr ? 1 : 0)) / 2); r++) { const z = stapel(ort, true, { abstand: 6 });
    for (let s = 0; s < 2; s++) { const i = r * 2 + s, x = stapel(z, true, { b: (breite - 6) / 2, h, abstand: 4 }), c = l[i]; if (c) { const a = AMPEL[ampel(c)]; x.url = link({ aktion: "clip", clip: c.id }); symbol(x, a.bild, 13, a.farbe); schrift(x, c.name, 13); } else if (mehr && i === l.length) schrift(x, `+ ${mehr} mehr`, 13, "regular", F.grau); x.addSpacer(); } }
}
function kopf(ort, a, gross, zeilen = 1) { links(ort, a.oben, 14, "bold", obenFarbe(a)); links(ort, a.titel, gross, "bold", a.spaet ? F.rot : F.text, zeilen); links(ort, a.unten, 14, "medium", F.grau, zeilen); }
function fortschritt(ort, c, breite) { const n = erledigt(c), z = stapel(ort, true, { b: breite, h: 17 }); schrift(z, c.name, 13, "semibold"); z.addSpacer(); schrift(z, `${n} von 8 Schritten`, 13, "medium", F.grau); ort.addSpacer(4); balken(ort, n / 8, breite); }

function widgetBauen(art, m = masse()) {
  const w = new ListWidget(), a = naechste(), c = a.ruhe ? null : a.clip, n = c ? erledigt(c) : 0, st = tagesstand(); w.url = link(a.clip ? { aktion: "clip", clip: a.clip.id } : {});
  const j = +jetzt(), punkte = d.clips.filter(x => x.zeit && !istGepostet(x)).flatMap(x => [datum(x.zeit) - BALD, +datum(x.zeit) + KULANZ + MIN]); w.refreshAfterDate = new Date(Math.min(j + 60 * MIN, +plusTage(jetzt(), 1) + 1000, ...punkte.filter(p => p > j)));
  if (art === "accessoryInline") { schrift(w, /post/i.test(a.oben) || a.spaet ? `${a.spaet ? "Überfällig" : uhr(datum(a.clip.zeit))}: ${a.clip.name} posten` : a.satz, 14, "regular", null); return w; }
  if (art === "accessoryCircular") { w.setPadding(0, 0, 0, 0); ring(w, c ? n / 8 : a.ruhe ? 1 : 0, c ? n + "/8" : a.ruhe ? "✓" : "0", 54, true); return w; }
  if (art === "accessoryRectangular") { schrift(w, a.oben, 13, "semibold", null); schrift(w, a.titel, 15, "bold", null); schrift(w, c ? `${n} von 8 · ${a.unten}` : a.unten, 12, "regular", null); return w; }
  w.backgroundColor = F.grund; w.setPadding(14, 14, 14, 14);
  if (art === "small") {
    const b = m.klein - 28; schrift(w, a.oben, 13, "bold", obenFarbe(a)); w.addSpacer(1); const lang = a.titel.length > 14; schrift(w, a.titel, lang ? 16 : 18, "bold", a.spaet ? F.rot : F.text, 2); w.addSpacer(1); schrift(w, a.unten.replace(" auf ", " ").replace(/ \((\w+)\)$/, lang ? "" : " $1"), 12, "medium", F.grau, lang ? 1 : 2); w.addSpacer();
    const z = stapel(w, true, { b, h: m.klein < 150 ? 42 : 48, abstand: 8 }); ring(z, c ? n / 8 : a.ruhe ? 1 : 0, c ? n + "/8" : a.ruhe ? "✓" : "0", m.klein < 150 ? 42 : 48); const t = stapel(z, false); schrift(t, `${st.gepostet} von ${st.alle}`, 13, "semibold"); schrift(t, "gepostet", 12, "regular", F.grau); z.addSpacer(); return w;
  }
  if (art === "medium") {
    const b = m.breit - 28, h = m.klein - 28, z = stapel(w, true, { b, h, abstand: 12 }), li = stapel(z, false, { b: c ? b * 0.46 : b, h }); kopf(li, a, 18, 2); li.addSpacer(); const eng = h < 120 || a.titel.length > 14;
    if (c) { links(li, eng ? `${n} von 8 · heute ${st.gepostet} von ${st.alle}` : `${n} von 8 Schritten`, eng ? 12 : 13, "semibold"); li.addSpacer(4); balken(li, n / 8, b * 0.46); if (!eng) li.addSpacer(4); } if (!c || !eng) links(li, `${st.gepostet} von ${st.alle} heute gepostet`, 12, "regular", F.grau);
    if (c) { const re = stapel(z, false, { h, b: b * 0.54 - 12, abstand: 5 }), ab = Math.min(Math.max(offenerSchritt(c) - 1, 0), 4); for (let i = ab; i < ab + 4; i++) haken(re, c, i, b * 0.54 - 12, (h - 15) / 4); } return w;
  }
  const xl = art === "extraLarge", hoch = m.hoch - 28;
  if (xl) {
    const spalte = m.breit - 20, z = stapel(w, true, { abstand: 24 }), li = stapel(z, false, { b: spalte, h: hoch }), re = stapel(z, false, { b: spalte, h: hoch }); kopf(li, a, 24); li.addSpacer();
    if (c) { fortschritt(li, c, spalte); li.addSpacer(8); const g = stapel(li, true, { abstand: 8 }); for (const von of [0, 4]) { const s = stapel(g, false, { abstand: 6 }); for (let i = von; i < von + 4; i++) haken(s, c, i, (spalte - 8) / 2, Math.min(44, (hoch - 130) / 4)); } }
    terminZeilen(re, 6, spalte, 22); re.addSpacer(); uebersicht(re, Math.floor((hoch - 190) / 21), spalte, 21); return w;
  }
  const b = m.breit - 28, sp = (b - 8) / 2, eng = hoch < 300; kopf(w, a, eng ? 20 : 24); w.addSpacer(eng ? 5 : 9);
  if (c) { fortschritt(w, c, b); w.addSpacer(eng ? 6 : 8); const g = stapel(w, true, { abstand: 8 }); for (const von of [0, 4]) { const s = stapel(g, false, { abstand: 4 }); for (let i = von; i < von + 4; i++) haken(s, c, i, sp, eng ? 24 : 28); } w.addSpacer(eng ? 6 : 10); }
  const u = stapel(w, true, { abstand: 8 }), rest = hoch - (c ? (eng ? 204 : 230) : 80) - 16, h = 19, k = Math.max(3, Math.min(c ? 5 : 9, Math.floor(rest / h))); u.topAlignContent(); const te = Math.round(b * 0.57), ue = b - 8 - te; terminZeilen(stapel(u, false, { b: te }), k, te, h); uebersicht(stapel(u, false, { b: ue }), k, ue, h); w.addSpacer(); return w;
}

// ---------- Eingabe in der App ----------
async function fragen(titel, text, knoepfe, o = {}) { const a = new Alert(); a.title = titel; if (text) a.message = text; knoepfe.forEach((k, i) => (o.gefahr === i ? a.addDestructiveAction(k) : a.addAction(k))); a.addCancelAction(o.zurueck ?? "Abbrechen"); return a.presentAlert(); }
async function hinweis(titel, text) { const a = new Alert(); a.title = titel; a.message = text; a.addAction("OK"); await a.presentAlert(); }
async function tippen(titel, platzhalter, wert = "") { const a = new Alert(); a.title = titel; a.addTextField(platzhalter, wert); a.addAction("Fertig"); a.addCancelAction("Abbrechen"); return (await a.presentAlert()) === 0 ? a.textFieldValue(0).trim() || null : null; }
async function zeitWaehlen(start, nurTag) { const p = new DatePicker(); p.initialDate = start; try { return nurTag ? await p.pickDate() : await p.pickDateAndTime(); } catch (e) { return null; } }
const sicher = tun => async () => { try { await tun(); } catch (e) { logError(e); await hinweis("Das hat nicht geklappt", e.message ?? String(e)); } };
/** Eine Seite aus Zeilen. Nach jedem Tipp wird sie neu gezeichnet. zu: true schließt die Seite. */
async function seite(zeilen) {
  const t = new UITable(); t.showSeparators = true;
  const malen = () => { t.removeAllRows(); for (const z of zeilen()) {
    const r = new UITableRow(); r.height = z.hoehe ?? (z.kopf ? 44 : 60); r.dismissOnSelect = !!z.zu; if (z.kopf) r.backgroundColor = F.flaeche;
    const x = r.addText(z.text, z.klein); x.titleFont = z.gross ? Font.boldSystemFont(24) : z.kopf ? Font.semiboldSystemFont(15) : z.stark ? Font.semiboldSystemFont(18) : Font.regularSystemFont(18); x.titleColor = z.farbe ?? (z.kopf ? F.grau : F.text); x.subtitleFont = Font.regularSystemFont(14); x.subtitleColor = z.kleinFarbe ?? F.grau;
    if (z.tun) r.onSelect = async () => { await sicher(z.tun)(); if (!z.zu) malen(); }; t.addRow(r); } t.reload(); };
  malen(); await t.present(true);
}
async function kontoAnlegen() { const s = await tippen("Neues Konto", "@kontoname"); if (!s) return null; const id = neueId(); await aendern(x => x.konten.push({ id, name: mitAt(s) })); return id; }
const mitAt = s => (/^@|\s/.test(s) ? s : "@" + s);
async function formular(id) {
  const alt = d.clips.find(c => c.id === id), nr = Math.max(0, ...d.clips.map(c => +(/^Clip (\d+)$/.exec(c.name)?.[1] ?? 0))) + 1, letzter = d.clips[d.clips.length - 1];
  const e = alt ? { ...alt } : { name: "Clip " + nr, konto: d.konten.some(k => k.id === letzter?.konto) ? letzter.konto : d.konten[0]?.id ?? null, plattform: letzter?.plattform ?? "TikTok", zeit: null };
  let gesichert = false;
  await seite(() => [
    { text: alt ? "Video ändern" : "Neues Video", klein: "Zeile antippen und ausfüllen", gross: true, hoehe: 76 },
    { text: "Name: " + e.name, tun: async () => { e.name = (await tippen("Name des Videos", "Clip 1", e.name)) ?? e.name; } },
    { text: "Konto: " + kontoName(e), tun: async () => { const i = await fragen("Welches Konto?", "", [...d.konten.map(k => k.name), "Neues Konto …"]); if (i >= 0) e.konto = i < d.konten.length ? d.konten[i].id : (await kontoAnlegen()) ?? e.konto; } },
    { text: "Plattform: " + e.plattform, klein: "Antippen zum Wechseln", tun: () => { e.plattform = PLATTFORMEN[1 - PLATTFORMEN.indexOf(e.plattform)]; } },
    { text: "Post-Zeit: " + (e.zeit ? wann(datum(e.zeit)) : "keine"), tun: async () => { const t = await zeitWaehlen(e.zeit ? datum(e.zeit) : new Date(Math.ceil((+jetzt() + 30 * MIN) / (30 * MIN)) * 30 * MIN)); if (t) e.zeit = iso(t); } },
    ...(e.zeit ? [{ text: "Post-Zeit entfernen", farbe: F.rot, tun: () => { e.zeit = null; } }] : []),
    { text: "Speichern", stark: true, farbe: F.akzent, zu: true, tun: async () => { gesichert = true; const { name, konto, plattform, zeit } = e; await aendern(x => { const c = x.clips.find(k => k.id === id); if (c) Object.assign(c, { name, konto, plattform, zeit }); else x.clips.push({ id: neueId(), name, konto, plattform, zeit, schritte: SCHRITTE.map(() => false), gepostet_am: null }); }); } },
  ]);
  return gesichert;
}
const hakenSetzen = (id, i, an) => aendern(x => { const c = x.clips.find(k => k.id === id); if (!c || !(i in c.schritte)) return; c.schritte[i] = an; if (i === GEPOSTET) c.gepostet_am = an ? iso(jetzt()) : null; });
const schieben = (id, um) => aendern(x => { const sicht = x.clips.filter(c => !fertig(c)), i = sicht.findIndex(c => c.id === id), ziel = sicht[i + um]; if (i < 0 || !ziel) return; const a = x.clips.indexOf(sicht[i]), b = x.clips.indexOf(ziel); [x.clips[a], x.clips[b]] = [x.clips[b], x.clips[a]]; });
async function clipSeite(id) {
  await seite(() => { const c = d.clips.find(x => x.id === id); if (!c) return [{ text: "Dieses Video gibt es nicht mehr.", hoehe: 76 }, { text: "Schließen", zu: true }];
    const platz = d.clips.filter(x => !fertig(x)).indexOf(c) + 1;
    return [
      { text: c.name, klein: `${c.zeit ? wann(datum(c.zeit)) + " " : ""}${wohin(c)} · ${erledigt(c)} von 8 Schritten`, kleinFarbe: zuSpaet(c) ? F.rot : F.grau, gross: true, hoehe: 80 },
      ...SCHRITTE.map((s, i) => ({ text: (c.schritte[i] ? "✅  " : "⬜️  ") + s.lang, farbe: c.schritte[i] ? F.grau : F.text, klein: s.dazu, stark: i === offenerSchritt(c), tun: () => hakenSetzen(id, i, !c.schritte[i]) })),
      { text: "Video", kopf: true }, { text: "Name, Konto oder Zeit ändern", tun: () => formular(id) },
      ...(platz ? [{ text: "Weiter nach vorne", klein: `Platz ${platz}`, tun: () => schieben(id, -1) }, { text: "Weiter nach hinten", tun: () => schieben(id, 1) }] : []),
      { text: "Video löschen", farbe: F.rot, tun: async () => { if ((await fragen("Video löschen?", `„${c.name}“ und seine Haken werden entfernt.`, ["Löschen"], { gefahr: 0 })) === 0) await aendern(x => { x.clips = x.clips.filter(k => k.id !== id); }); } },
    ]; });
}
const kontenSeite = () => seite(() => [{ text: "Konten", klein: "Nur der Name. Bitte nie ein Passwort eintragen.", gross: true, hoehe: 76 },
  ...d.konten.map(k => ({ text: k.name, klein: `${d.clips.filter(c => c.konto === k.id && !fertig(c)).length} offene Videos`, tun: async () => { const i = await fragen(k.name, "", ["Umbenennen", "Löschen"], { gefahr: 1 });
    if (i === 0) { const s = await tippen("Konto umbenennen", "@kontoname", k.name); if (s) await aendern(x => { const y = x.konten.find(z => z.id === k.id); if (y) y.name = mitAt(s); }); }
    if (i === 1 && (await fragen("Konto löschen?", "Die Videos bleiben und stehen dann ohne Konto da.", ["Löschen"], { gefahr: 0 })) === 0) await aendern(x => { x.konten = x.konten.filter(z => z.id !== k.id); for (const c of x.clips) if (c.konto === k.id) c.konto = null; }); } })),
  { text: "＋  Neues Konto", stark: true, farbe: F.akzent, tun: kontoAnlegen }]);
const kampagnenSeite = () => seite(() => [{ text: "Kampagnen-Fristen", gross: true, hoehe: 70 },
  ...[...d.kampagnen].sort((a, b) => (a.frist < b.frist ? -1 : 1)).map(k => ({ text: k.name, klein: (fristVorbei(k) ? "Überfällig seit " : "Frist: ") + tagText(datum(k.frist)), kleinFarbe: fristVorbei(k) ? F.rot : F.grau, tun: async () => { const i = await fragen(k.name, "", ["Name ändern", "Datum ändern", "Erledigt, entfernen"], { gefahr: 2 }), setzen = f => aendern(x => { const y = x.kampagnen.find(z => z.id === k.id); if (y) f(y); });
    if (i === 0) { const s = await tippen("Name der Kampagne", "Kampagne", k.name); if (s) await setzen(y => { y.name = s; }); }
    if (i === 1) { const t = await zeitWaehlen(datum(k.frist), true); if (t) await setzen(y => { y.frist = tag(t); }); }
    if (i === 2) await aendern(x => { x.kampagnen = x.kampagnen.filter(z => z.id !== k.id); }); } })),
  { text: "＋  Neue Frist", stark: true, farbe: F.akzent, tun: async () => { const s = await tippen("Name der Kampagne", "Kampagne"); if (!s) return; const t = await zeitWaehlen(plusTage(jetzt(), 7), true); if (t) await aendern(x => x.kampagnen.push({ id: neueId(), name: s, frist: tag(t) })); } }]);
const plan = () => seite(() => [{ text: "Nächste Post-Zeiten", gross: true, hoehe: 70 }, ...[...d.konten, { id: null, name: "ohne Konto" }].flatMap(k => { const l = d.clips.filter(c => !istGepostet(c) && c.zeit && c.konto === k.id).sort(nachZeit).slice(0, 3); return l.length ? [{ text: k.name, kopf: true }, ...l.map(c => ({ text: `${wann(datum(c.zeit))}  ${c.plattform}`, klein: c.name + (zuSpaet(c) ? " · überfällig" : ""), farbe: zuSpaet(c) ? F.rot : F.text, tun: () => clipSeite(c.id) }))] : []; })]);
const erledigteSeite = () => seite(() => { const l = d.clips.filter(fertig); return [{ text: "Erledigte Videos", gross: true, hoehe: 70 }, ...l.map(c => ({ text: c.name, klein: `${c.gepostet_am ? wann(datum(c.gepostet_am)) + " " : ""}${wohin(c)}`, tun: () => clipSeite(c.id) })),
  ...(l.length ? [{ text: "Alle erledigten löschen", farbe: F.rot, tun: async () => { if ((await fragen("Alle erledigten löschen?", `${l.length} Videos werden entfernt.`, ["Löschen"], { gefahr: 0 })) === 0) await aendern(x => { x.clips = x.clips.filter(c => !fertig(c)); }); } }] : [])]; });

async function sichern() { await DocumentPicker.exportString(JSON.stringify(await laden(), null, 1), `clipper-widget-sicherung-${tag(jetzt())}.json`); }
async function zurueckholen() {
  const p = await DocumentPicker.openFile(); let neu; try { neu = pruefen(JSON.parse(lokal.readString(p))); } catch (e) { throw new Error("Diese Datei ist keine Sicherung dieses Widgets."); }
  if ((await fragen("Sicherung einlesen?", `Sie enthält ${neu.clips.length} Videos und ${neu.konten.length} Konten. Der jetzige Stand wird ersetzt.`, ["Einlesen"], { gefahr: 0 })) !== 0) return; speichern(neu); d = neu; await erinnerungenPlanen();
}
async function abgleich() {
  if (fm !== lokal) { if ((await fragen("Abgleich ausschalten?", "Die Daten liegen dann wieder nur auf diesem Gerät. Die Kopie in deiner iCloud bleibt.", ["Ausschalten"])) !== 0) return; speichern(await laden(), lokal); fm = lokal; lokal.writeString(pfad(lokal, ORT), JSON.stringify({ icloud: false })); return; }
  if ((await fragen("iPad und iPhone abgleichen?", "Dafür liegen die Daten zusätzlich in deiner eigenen iCloud. Schalte es auf beiden Geräten ein.", ["Einschalten"])) !== 0) return;
  let c; try { c = FileManager.iCloud(); c.documentsDirectory(); } catch (e) { throw new Error("iCloud Drive ist auf diesem Gerät aus."); }
  const da = c.fileExists(pfad(c, DATEI)); let i = 1; if (da) { i = await fragen("In iCloud liegen schon Daten", "Welche sollen gelten?", ["Die aus iCloud", "Die von diesem Gerät"]); if (i < 0) return; }
  const neu = i === 0 ? await laden(c) : await laden(); if (i !== 0) speichern(neu, c); fm = c; d = neu; lokal.writeString(pfad(lokal, ORT), JSON.stringify({ icloud: true })); await erinnerungenPlanen();
}
async function probe() { const m = new Notification(); m.identifier = "clipper-probe"; m.title = "Probe: Jetzt posten"; m.body = "So sieht deine Erinnerung aus."; m.sound = "default"; m.openURL = link(); m.setTriggerDate(new Date(+jetzt() + 10000)); await m.schedule(); await hinweis("Probe kommt in 10 Sekunden", "Geh auf den Home-Bildschirm und warte kurz. Kommt nichts, erlaube Mitteilungen: Einstellungen → Apps → Scriptable → Mitteilungen."); }
const VORLAEUFE = [0, 5, 10, 15, 30, 60], vorlaufText = v => (v ? `${v} Minuten vorher und zur Post-Zeit` : "nur zur Post-Zeit");
const einstellungen = () => seite(() => [{ text: "Einstellungen und Sicherung", gross: true, hoehe: 70 },
  { text: "Erinnern", klein: vorlaufText(d.vorlauf), tun: async () => { const i = await fragen("Wann erinnern?", "", VORLAEUFE.map(vorlaufText)); if (i >= 0) await aendern(x => { x.vorlauf = VORLAEUFE[i]; }); } },
  { text: "Probe-Erinnerung schicken", tun: probe }, { text: "Daten sichern", klein: "Legt eine Datei an einem Ort deiner Wahl ab", tun: async () => { try { await sichern(); } catch (e) { log(e); } } },
  { text: "Sicherung einlesen", tun: zurueckholen },
  { text: "iPad und iPhone abgleichen: " + (fm === lokal ? "aus" : "an"), klein: fm === lokal ? "Daten liegen nur auf diesem Gerät" : "Daten liegen in deiner eigenen iCloud", tun: abgleich }]);
async function vorschau() { const l = [["Klein", "small", "presentSmall"], ["Mittel", "medium", "presentMedium"], ["Groß", "large", "presentLarge"], ...(Device.isPad() ? [["Sehr groß", "extraLarge", "presentExtraLarge"]] : [])], i = await fragen("Welche Größe?", "", l.map(x => x[0])); if (i >= 0) await widgetBauen(l[i][1])[l[i][2]](); }
const hauptseite = () => seite(() => { const a = naechste(), st = tagesstand(), fertige = d.clips.filter(fertig).length; return [
  { text: a.satz, klein: `${st.gepostet} von ${st.alle} Clips heute gepostet`, gross: true, hoehe: 100, farbe: a.spaet ? F.rot : F.text, ...(a.clip ? { tun: () => clipSeite(a.clip.id) } : {}) },
  { text: "＋  Neues Video", stark: true, farbe: F.akzent, tun: () => formular() }, { text: "Videos (🔴 offen, 🟡 in Arbeit, 🟢 gepostet)", kopf: true },
  ...d.clips.filter(c => !fertig(c)).map(c => ({ text: `${AMPEL[ampel(c)].punkt}  ${c.name}`, klein: `${c.zeit ? wann(datum(c.zeit)) + " " : ""}${wohin(c)} · ${erledigt(c)} von 8${zuSpaet(c) ? " · überfällig" : ""}`, kleinFarbe: zuSpaet(c) ? F.rot : F.grau, tun: () => clipSeite(c.id) })),
  ...(fertige ? [{ text: `Erledigte Videos (${fertige})`, tun: erledigteSeite }] : []), ...(d.clips.length > 1 ? [{ text: "Nach Uhrzeit sortieren", tun: () => aendern(x => { x.clips = [...x.clips].sort(nachZeit); }) }] : []),
  { text: "Verwalten", kopf: true }, { text: "Konten", tun: kontenSeite }, { text: "Nächste Post-Zeiten pro Konto", tun: plan }, { text: "Kampagnen-Fristen", tun: kampagnenSeite }, { text: "Einstellungen und Sicherung", tun: einstellungen }, { text: "Widget ansehen", tun: vorschau },
]; });

// ---------- Start ----------
async function start() {
  if (config.runsInWidget || config.runsInAccessoryWidget) {
    let w; try { d = await laden(); w = widgetBauen(config.widgetFamily ?? "medium"); } catch (e) { logError(e); w = new ListWidget(); w.url = link(); schrift(w, "Daten nicht lesbar", 15, "bold", null, 2); schrift(w, "Antippen und öffnen", 12, "regular", null, 2); }
    Script.setWidget(w); return Script.complete();
  }
  try { d = await laden(); } catch (e) { logError(e); if ((await fragen("Daten nicht lesbar", e.message, ["Sicherung einlesen"])) === 0) await sicher(zurueckholen)(); else return Script.complete(); }
  await erinnerungenPlanen(); const q = args.queryParameters ?? {}, c = d.clips.find(x => x.id === q.clip);
  if (q.aktion === "haken" && c) await sicher(() => hakenSetzen(c.id, +q.schritt, q.an === "1"))();
  if (c) await clipSeite(c.id); else if (q.aktion === "kampagnen") await kampagnenSeite(); else await hauptseite();
  Script.complete();
}
await start();
