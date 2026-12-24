#!/bin/bash
# Build the headless LMMS stack and render YOUR OWN .mmp project to WAV.
# Bring your own project: place it in ./projects (e.g. projects/your_track.mmp).
# No audio device, no ports, no exposing — rendering computes offline.
set -e
docker compose up -d --build
mkdir -p projects renders
# Replace projects/your_track.mmp with your own project file:
docker exec lmms-render bash -c \
  'QT_QPA_PLATFORM=offscreen lmms --allowroot render /projects/your_track.mmp -o /renders/your_track.wav -f wav -s 44100'
echo "Rendered: renders/your_track.wav"
# Inspect it (optional): ffprobe renders/your_track.wav
