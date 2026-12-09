#!/bin/bash
# Renderiza un video con el motor HTML: bash videos/html/render_serie.sh <slug>
set -e
s=$1
DUR=$(python3 -c "import json;w=json.load(open('audio/$s.words.json'))['words'];print(round(w[-1]['end']+0.9,2))")
node videos/html/render_html.js videos/html/engine.html audio/$s.words.json audio/$s.mp3 $DUR videos/${s}_html.mp4 videos/html/specs/$s.json
ffmpeg -y -loglevel error -i videos/${s}_html.mp4 -c:v libx264 -b:v 760k -maxrate 950k -bufsize 1900k -c:a aac -b:a 96k -movflags +faststart videos/ig/${s}_html.mp4
ls -la videos/${s}_html.mp4 videos/ig/${s}_html.mp4
