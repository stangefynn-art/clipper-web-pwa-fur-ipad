#!/usr/bin/env bash
# Erzeugt Testvideos mit künstlicher Stimme (espeak-ng) und ffmpeg.
set -euo pipefail
cd "$(dirname "$0")/.."; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; mkdir -p tests/fixtures
say() { espeak-ng -v de -s 145 -w "$T/$1.wav" "$2"; }
say p "Hallo zusammen. Das ist ein kurzer Test für die Spracherkennung auf diesem Gerät. Alles bleibt hier."
ffmpeg -v error -y -f lavfi -i testsrc2=s=1280x720:r=30:d=10 -i "$T/p.wav" -af apad -t 10 -c:v libx264 -profile:v high -pix_fmt yuv420p -b:v 700k -g 60 -c:a aac -ar 48000 -ac 2 -b:a 96k -movflags +faststart public/probe.mp4
S=("Willkommen zurück im Stream. Heute probiere ich etwas Neues aus." "Ich habe gestern meinem Chef aus Versehen ein Bild von meiner Katze geschickt." "Und wisst ihr, was er geantwortet hat? Er hat geschrieben: Bitte befördern." "Seitdem steht die Katze auf der Gehaltsliste und verdient mehr als ich." "Okay, weiter geht es mit dem Spiel. Wir laufen jetzt nach links." "Hier ist nichts los. Wir warten auf die nächste Runde." "Moment, der Gegner winkt mir zu. Ich winke zurück." "Er hat mich trotzdem besiegt. So eine Frechheit.")
: > "$T/l.txt"; for i in "${!S[@]}"; do say "s$i" "${S[$i]}"; ffmpeg -v error -y -i "$T/s$i.wav" -af "apad=pad_dur=1.2" -ar 48000 -ac 2 "$T/q$i.wav"; echo "file $T/q$i.wav" >> "$T/l.txt"; done
ffmpeg -v error -y -f concat -safe 0 -i "$T/l.txt" "$T/all.wav"; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$T/all.wav")
ffmpeg -v error -y -f lavfi -i "testsrc2=s=1280x720:r=30:d=$D" -i "$T/all.wav" -filter_complex "[1:a]asplit[a][b];[b]lowpass=f=200,volume=0.2[g];[a][g]amix=2:duration=first[o]" -map 0:v -map "[o]" -c:v libx264 -pix_fmt yuv420p -b:v 1200k -g 60 -c:a aac -b:a 128k -movflags +faststart tests/fixtures/stream.mp4
ffmpeg -v error -y -i tests/fixtures/stream.mp4 -t 12 -c:v mpeg2video -b:v 2M -c:a mp2 -f mpegts tests/fixtures/alt.mpg
echo "ok $D"
