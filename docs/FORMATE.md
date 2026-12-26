# Dateiformate (Version 1)

Alle Dateien sind UTF-8. Zeiten sind Sekunden seit Beginn des Original-Videos. Feldnamen stehen in `snake_case`.
Die Formate wurden hier festgelegt, weil in diesem Repository keine Vorlage des Desktop-Tools lag. Weichen dessen Felder ab, muss dort oder hier umbenannt werden (`src/core/formats.ts`).

| Datei | Inhalt |
|---|---|
| `transcript.json` | `version, language, duration, model, source, segments[{id,start,end,text,words[{w,s,e}]}]` |
| `transcript.srt` | Untertitel zum Transkript |
| `signals.json` | `version, interval (1), start`, je Sekunde: `loudness_db, jump_db, speech, words_per_sec, pause, laugh`, wahlweise `scene, chat` |
| `meta.json` | Name, Größe, Länge, Bildgröße, Codecs, gewählter Bereich |
| `candidates.json` | `version, source, candidates[…]`: Start, Ende, Kategorie, Hook, Pointe mit Zeit, `standalone`, Einzelnoten, Gesamtnote, Begründung, Titel, Hashtags, Risiken |
| `rejected.json` | wie `candidates.json`, dazu `rejected_reason` |
| `selection.json` | angenommene Clips mit Schnittteilen, Texten und Effekten |
| `campaigns.json`, `posted.json`, `performance.json`, `accounts.json`, `examples.json`, `folders.json` | jeweils `{version, <name>: […]}` |
| `sicherung.json` | alles zusammen, zum Zurückholen in dieser App |

Den genauen Typ jedes Feldes zeigt `src/core/types.ts`. Der API-Key ist in keiner Datei enthalten.
