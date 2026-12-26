# PLAN – Clipper Web

Stand der Prüfung: 26.12.2026. Versionen sind in `package.json` exakt festgeschrieben.

## Ziel
Eine PWA, die auf iPad/iPhone aus langen Videos Kurzclips macht. Alles auf dem Gerät: kein Server, kein Upload, kein Pflicht-Key.

## Architektur
```
Oberfläche (Preact, Hash-Routen) ── src/ui
  │
Ablaufsteuerung (Hauptseite, nur warten + speichern) ── src/media/{analyze,render,audio}.ts, src/brain/*
  │ RPC (postMessage)
Worker ── media (Demux, Ton, Signale, Prüfung) · whisper (Text) · render (Bild) · llm (lokales Modell) · ffmpeg (Notweg)
  │
Reine Logik ohne Browser ── src/core  (voll unit-getestet)
  │
Speicher ── IndexedDB (Daten) · OPFS (fertige Clips, Musik) · Cache Storage (App, KI-Modelle)
```
Grundsätze: Fähigkeiten werden zur Laufzeit geprüft (`src/media/capabilities.ts`), nie aus der Browser-Kennung geraten.
Das Original wird nie komplett gelesen, sondern über `File.slice` stückweise.

## Bibliotheken
| Paket | Version | Wofür | Warum |
|---|---|---|---|
| mediabunny | 1.66.8 (MPL-2.0) | Lesen/Schreiben MP4, MOV, WebM, MKV, TS; Anbindung an WebCodecs | liest Blobs stückweise, schreibt direkt in OPFS, ein Paket für Demux + Mux. mp4box.js (2.6.0) kann nur MP4. |
| @mediabunny/aac-encoder | 1.66.8 (MPL-2.0) | AAC-Ton erzeugen | iPadOS vor 26 hat keinen `AudioEncoder` |
| @huggingface/transformers | 4.3.2 (Apache-2.0) | Whisper mit Wortzeiten, optional kleines Sprachmodell | WebGPU und WASM in einem Paket; WebLLM würde ein zweites Laufzeitsystem bedeuten |
| @ffmpeg/ffmpeg + core | 0.13.0 (MIT / **GPL-2.0+**) | Notweg für exotische Formate | bindet Datei per WORKERFS ein, ohne sie zu laden |
| @mediapipe/tasks-vision | 1.5.0 (Apache-2.0) | Gesichtserkennung | Modell (230 KB) liegt im Projekt |
| Silero VAD v5 (Modelldatei, MIT) | public/models | Silero-Spracherkennung (Pausen überspringen) | verhindert, dass Whisper bei Spielton Text erfindet |
| preact / @preact/signals | 11.3.0 / 2.12.0 | Oberfläche | klein |
| fflate | 0.8.4 | ZIP | klein |
| onnxruntime-web | 1.31.0-dev.20260914 (wie von transformers verlangt) | Laufzeit für Whisper und Silero | muss dieselbe Version sein |
| @anthropic-ai/sdk | 1.25.0 | nur bei eigenem Key | `dangerouslyAllowBrowser` ist der dokumentierte Weg im Browser |
| vite 8.4.6, typescript 7.1.2, vitest 5.1.2, @playwright/test 1.63.0 | | Bau und Tests | |

## Geprüfte Fähigkeiten von Safari
- `VideoEncoder/VideoDecoder` ab 16.4; `AudioEncoder/AudioDecoder` und WebGPU erst ab **Safari 26** (Apple Release Notes). Davor: Ton über `decodeAudioData` in kleinen Stücken und AAC über WASM.
- GitHub Pages kann keine COOP/COEP-Header setzen. Der Service Worker ergänzt sie, damit `SharedArrayBuffer` verfügbar ist. Ohne läuft alles einfädig weiter.
- `share_target` (Teilen **in** die App) und dauerhafte Dateizugriffe (`showOpenFilePicker`) gibt es auf iOS nicht → Datei nach Neustart kurz neu wählen.
- `navigator.share` mit Dateien und Zwischenablage brauchen einen Fingertipp → Dateien werden vorher bereitgelegt.

## Wege je Aufgabe (automatisch gewählt)
| Aufgabe | 1. Wahl | 2. | 3. |
|---|---|---|---|
| Ton lesen | AudioDecoder | Pakete schneiden + `decodeAudioData` | ffmpeg.wasm |
| Text | Whisper WebGPU | Whisper WASM | SRT importieren |
| Rendern | VideoEncoder + MP4 | MediaRecorder in Echtzeit | ffmpeg.wasm (kurz) |
| Clip-Suche | Claude-Brücke | lokales Modell | eigener Key (aus) |

## Annahmen
1. Beim Start hing kein Repository an der Sitzung und das Desktop-Tool lag nicht vor. Die Dateiformate sind daher neu festgelegt und in `docs/FORMATE.md` beschrieben (Sekunden als Zahl, `snake_case`, Feld `version`).
2. „Spielton leiser, solange jemand spricht“ geht nur, wenn die Aufnahme getrennte Tonspuren hat. Bei gemischtem Ton wird nur eigene Musik abgesenkt.
3. Safe-Zonen sind nicht offiziell in Pixeln veröffentlicht. Es gelten vorsichtige Startwerte, einstellbar.
4. Lacher-Erkennung ist eine Faustregel (Rhythmus der Lautstärke), kein KI-Modell.
- Standard-Sprachmodell ist „Mittel“ (whisper-base): Das kleinste Modell machte im deutschen Testvideo deutlich mehr Fehler.
- Whisper hört oft nach einem Satz auf. `src/core/listen.ts` setzt dort neu an und hört übersprungene Stellen nach.
- Posten-Ablauf: erst Text kopieren, dann Video teilen. So liegt der Text schon bereit, wenn TikTok oder YouTube aufgeht.
- Kann der Browser keine Dateien als Blob speichern (privater Modus), legt die App Rohdaten ab.

## Meilensteine
M0 Gerüst/Selbsttest · M1 Import · M2 Analyse · M3 Gehirn · M4 Prüfen · M5 Rendern · M6 Effekte/Meme/Musik · M7 Kampagnen · M8 Konten/Posten · M9 Sicherung · M10 Abnahme
