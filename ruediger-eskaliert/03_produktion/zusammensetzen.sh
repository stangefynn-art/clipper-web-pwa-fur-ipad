#!/bin/bash
# Bilder + Einblendungen + Ton zu einem Video.
# Aufruf: zusammensetzen.sh <Bilderordner> <Bildschrittweite> <Einblendungen> <Ton.wav> <aus.mp4>
# TEASER=<Sekunde>: ab dort anderer Bildfilter für die Vorschau auf die nächste Folge
set -e
L=$(mktemp); n=0
for f in $(ls "$1"/[0-9]*.png | sort); do echo "file '$f'" >> $L; echo "duration $(python3 -c "print($2/24)")" >> $L; done
ffmpeg -v error -y -f concat -safe 0 -i $L -framerate 24 -i "$3/%05d.png" -i "$4" -filter_complex "
[0]fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,eq=contrast=1.10:brightness=0.035:saturation=1.34:gamma=1.10,vignette=PI/12${TEASER:+,eq=saturation=0.38:contrast=1.14:enable='gte(t,$TEASER)',colorbalance=rs=.16:gs=.03:bs=-.17:rm=.10:bm=-.12:enable='gte(t,$TEASER)',noise=alls=9:allf=t:enable='gte(t,$TEASER)'}[a];
[a][1]overlay=format=auto:shortest=0,format=yuv420p[v];
[2]acompressor=threshold=0.12:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100[s]" \
-map "[v]" -map "[s]" -t $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$4") -c:v libx264 -preset ${PRESET:-medium} -crf 18 -c:a aac -b:a 192k -ac 2 -movflags +faststart "$5"
rm $L
