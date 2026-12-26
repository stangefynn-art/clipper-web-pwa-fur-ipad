# Clipper Web

Macht auf dem iPad oder iPhone aus langen Streams kurze Clips für TikTok und YouTube Shorts. Alles läuft im Browser auf dem Gerät. Videos werden nie hochgeladen, es gibt keinen Server und keine Pflicht zu einem bezahlten Zugang.

**Adresse:** https://stangefynn-art.github.io/clipper-web-pwa-fur-ipad/

## Auf dem iPad einrichten

1. Adresse in **Safari** öffnen und kurz warten (beim ersten Mal lädt die Seite einmal neu).
2. **Teilen → Zum Home-Bildschirm → Hinzufügen.**
3. App über das neue Symbol öffnen. Sie hat einen eigenen Speicher, getrennt von Safari.
4. **Mehr Optionen → Gerät prüfen → Tempo testen.**
5. Unter **Ergebnis kopieren** bekommst du einen Text, den du an Claude schicken kannst, falls etwas nicht geht.

Empfohlen ist iPadOS 26 oder neuer, denn erst dort gibt es WebGPU und das direkte Lesen und Schreiben von Ton. Mindestens nötig ist Safari 16.4.

## Einmalig: Veröffentlichung einschalten

GitHub Pages ist bei kostenlosen Konten nur für öffentliche Repositories verfügbar.

1. **Settings → General → Danger Zone → Change visibility → Public** (oder GitHub Pro nutzen).
2. **Settings → Pages → Build and deployment → Source: GitHub Actions.**
3. **Actions → Testen und veröffentlichen → Run workflow.**

## Ablauf

1. **Video wählen.** Aus Dateien oder Fotos, oder aus einer anderen App hineinziehen. Wähle den Abschnitt, der untersucht werden soll.
2. **Beste Clips finden.** Die App schreibt den Text mit. Beim ersten Mal lädt sie dafür ein Sprachmodell (die Größe steht vorher dabei). Danach kommt die Claude-Brücke:
   - **Kopieren** tippen, in der Claude-App einen neuen Chat öffnen, einfügen, abschicken.
   - Die Antwort in Claude kopieren, zurückkommen, **Antwort einfügen** tippen. iOS fragt dabei nach „Einsetzen“.
   - Für jeden Block wiederholen. Zum Schluss folgt eine Endrunde. Der Stand bleibt gespeichert.
3. **Prüfen.** Nach rechts wischen: nehmen. Nach links: weg. Nach oben: vielleicht. Mit Tastatur: A, R, V, Leertaste, Pfeile.
4. **Fertig und Teilen.** Je eine Version für TikTok und Shorts, mit automatischer Prüfung. „Sichern“ und dann „Video sichern“ legt das Video in Fotos ab.
   - **An TikTok / An YouTube:** kopiert den Text und öffnet das Teilen-Menü gleich mit der passenden Version. Dort wählst du die App. iOS erlaubt nicht, sie vorzuwählen. Ins Protokoll kommt der Clip erst, wenn du „Ja, gepostet“ tippst.
   - **Einordnen:** in Ordner legen und für Kanäle vormerken, auch mehrere Clips auf einmal. Vorgemerkte Clips stehen in der Warteschlange des Kontos.
   - **Finden:** nach Ordner, Stand, Kanal, Favoriten oder Suchwort filtern.

Unter **Konten** verteilst du Clips auf deine Konten. Der Schnellablauf führt durch Text kopieren, Video teilen und Bestätigen. Auf „Posten“ tippst immer du.

**Bitte die App offen lassen**, solange sie arbeitet. iPadOS hält Apps im Hintergrund an. Der Fortschritt ist nach jeder Minute Video gesichert.

## Was nicht geht und was stattdessen

| Geht nicht | Grund | Ersatz |
|---|---|---|
| YouTube- und Twitch-Links laden | Der Browser sperrt es, und YouTube erlaubt es nur mit Erlaubnis | Fertiger Befehl für `yt-dlp` oder TwitchDownloaderCLI zum Kopieren. Nur für Material benutzen, das du nutzen darfst |
| Automatisch posten | iOS erlaubt keiner App, in TikTok oder YouTube zu tippen | Teilen-Menü und Schnellablauf |
| Im Hintergrund weiterrechnen | iPadOS hält Web-Apps an | Weitermachen am letzten Stand |
| Die Videodatei dauerhaft merken | iOS gibt Web-Apps keinen dauerhaften Zugriff | Nach dem Neustart dieselbe Datei noch einmal wählen |
| Über „Teilen“ aus Fotos in die App senden | iOS unterstützt das für Web-Apps nicht | In der App auswählen oder hineinziehen |
| Spielton leiser machen, wenn alles auf einer Tonspur liegt | Stimme und Spiel lassen sich nicht sauber trennen | Aufnahme mit getrennten Spuren (OBS), dann in der App die Mikrofon-Spur wählen |

Ersatzwege, die die App selbst wählt: Rendern in Echtzeit, wenn der schnelle Weg fehlt. ffmpeg im Browser für alte Formate, langsam und nur für Clips bis 90 Sekunden. Der ffmpeg-Weg kann keine Zooms, kein Standbild und keine Gesichtsverfolgung. Lacher und Lautstärkesprünge sind grobe Hinweise. Die Maße der sicheren Bereiche sind vorsichtige Startwerte und unter **Aussehen der Clips** änderbar.

## Was auf dem iPad noch geprüft werden muss

Entwickelt wurde ohne iPad. Getestet ist die App in Chromium und in WebKit für Linux mit iPad- und iPhone-Profil. Tempo, Hitze, Speichergrenzen und der Video-Chip des iPads sind **nicht** gemessen. Bitte in dieser Reihenfolge prüfen:

- [ ] Selbsttest: „Videos erstellen“ ist grün, das Tempo wird angezeigt
- [ ] Kurzes Video (2 bis 5 Minuten) aus **Dateien** wählen, untersuchen, der Text passt
- [ ] Dasselbe mit einem Video aus **Fotos** (iOS erstellt dabei evtl. erst eine Kopie)
- [ ] Claude-Brücke: Kopieren und Einfügen klappt mit der Claude-App
- [ ] Einen Clip erstellen: Ton und Lippen passen zusammen, Untertitel sitzen richtig
- [ ] „An TikTok“ und „An YouTube“: Das Menü geht auf, die App erscheint darin, der Text lässt sich dort einfügen, „Video sichern“ legt es in Fotos ab
- [ ] App mitten in der Analyse schließen, öffnen, Datei wählen, **Weitermachen**
- [ ] Flugmodus: Die App startet und erstellt einen Clip
- [ ] Sicherung in Dateien ablegen und zurückholen
- [ ] Erst dann ein langer Stream (1 bis 2 Stunden), am Ladekabel. Wird die Seite neu geladen, unter **Sprache und Tempo** das kleinere Modell wählen
- [ ] Hochformat, Querformat, Split View, VoiceOver

## Daten und Datenschutz

Alles liegt im Speicher der App auf dem Gerät. Ins Internet geht nur: der Abruf der App von GitHub, der Abruf der Sprachmodelle von Hugging Face und der **Text**, den du selbst an Claude gibst. Mit eigenem API-Key (standardmäßig aus) sendet die App diesen Text direkt an Anthropic, das kostet Geld. Setze dort ein Ausgabenlimit. Der Key bleibt auf dem Gerät und ist in keiner Sicherung enthalten.

Safari kann Speicher löschen, wenn der Platz knapp wird. Sichere darum regelmäßig unter **Mehr Optionen → Sicherung**. Formate: [docs/FORMATE.md](docs/FORMATE.md).

## Rechtliches

- Nur Videos, Bilder und Musik benutzen, für die du eine Erlaubnis hast. Dass eine Datei auf deinem Gerät liegt, reicht nicht.
- Bei YouTube und Twitch gelten deren Bedingungen, bei Kampagnen deren Regeln. Die Checkliste hilft, ersetzt aber nicht das Lesen.
- Plattformen können mehrere Konten einer Person verknüpfen. Prüfe vor Mehrfach-Konten die Bedingungen.
- Stimm-Effekte nie so einsetzen, dass die Aussage einer echten Person verfälscht wird.

Fremde Bausteine: Preact (MIT), Mediabunny (MPL 2.0), Transformers.js (Apache 2.0), ONNX Runtime (MIT), Whisper-Modelle (MIT/Apache 2.0), Silero VAD (MIT), MediaPipe (Apache 2.0), fflate (MIT), Anthropic SDK (MIT), ffmpeg.wasm (MIT) mit FFmpeg-Kern (**GPL 2.0 oder neuer**, Quelltext: https://github.com/ffmpegwasm/ffmpeg.wasm). Der Kern wird als eigene Datei mitgeliefert.

## Entwicklung

```bash
npm ci
npm run dev                 # lokaler Server
npm test                    # Unit-Tests
scripts/testvideo.sh        # Testvideo erzeugen (braucht ffmpeg und espeak-ng)
npm run build && npm run e2e
```

Browser für die Tests: `npx playwright install --with-deps chromium webkit`. Mit `HF_DIR=<Ordner>` nutzen die Tests lokal abgelegte Modelle. Jeder Push auf `main` testet, baut und veröffentlicht die App. Aufbau und Entscheidungen: [PLAN.md](PLAN.md).
