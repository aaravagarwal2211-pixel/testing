#!/bin/sh
# Makes the whole film again:  sh make.sh <work folder> <folder with the Kokoro voice files> [python with kokoro-onnx, soundfile, numpy]
# Needs Node 24, ffmpeg and Playwright with Chromium. Everything is free and runs on this computer. See README.md.
set -e
here=$(cd "$(dirname "$0")" && pwd); work=$1; models=$2; python=${3:-python3}
mkdir -p "$work/db" "$here/../out"
rm -f "$work"/base.db* ; node "$here/seed.mjs" "$work/base.db"
node "$here/lines.mjs" > "$work/lines.json"
"$python" "$here/voice.py" "$work/lines.json" "$work/voice" "$models"
node "$here/facts.mjs" "$work" $BIG_DB
node "$here/capture.mjs" "$work"
rm -rf "$work/parts"; node "$here/render.mjs" "$work" film 60 4
"$python" "$here/sound.py" "$work"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$work/parts.txt" -i "$work/sound.wav" -i "$work/subtitles.srt" -i "$work/chapters.txt" \
  -map 0:v -map 1:a -map 2:s -map_metadata 3 -c:v copy -af loudnorm=I=-16:TP=-1.5:LRA=7,aresample=48000 -c:a aac -b:a 160k -c:s mov_text -metadata:s:s:0 language=eng \
  -movflags +faststart "$here/../out/vitals-crm-demo-3.mp4"
cp "$work/subtitles.srt" "$here/../out/vitals-crm-demo-3.srt"
