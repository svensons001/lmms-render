#!/bin/bash
# Example: build the headless LMMS stack and render the neutral demo loop to WAV.
# No audio device, no ports, no exposing — rendering computes offline.
set -e
docker compose up -d --build
mkdir -p projects renders
python3 scripts/gen_demo_loop.py projects/demo_loop.mmp
docker exec lmms-render bash -c \
  'QT_QPA_PLATFORM=offscreen lmms --allowroot render /projects/demo_loop.mmp -o /renders/demo_loop.wav -f wav -s 44100'
echo "Rendered: renders/demo_loop.wav"
# Inspect it (optional): ffprobe renders/demo_loop.wav
