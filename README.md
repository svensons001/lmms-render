# lmms-render

Headless **LMMS** rendering stack (Docker) — our production-pipeline bits for music production
and offline rendering. LMMS is the music-creation program (GPLv2, [LMMS/lmms](https://github.com/LMMS/lmms));
there is no official Docker image, so this repo builds one and documents the headless-render workflow
and the `.mmp` quirks we learned the hard way.

**Bring your own `.mmp`** — this repository ships only our wrappers, scripts and docs, no audio and
no project files. See [LICENSE](LICENSE) for the split between our proprietary bits and third-party software.

## What it is

A Debian-bookworm container with `lmms` (1.2.2 stable from apt), `ffmpeg` and the free
`fluid-soundfont-gm` SoundFont. It renders `.mmp` projects to WAV fully offline — no X server,
no audio device, no ports, no exposing.

Why apt-on-Debian-stable as the base: reproducible and chroot-friendly; an AppImage would need
FUSE/unpack tricks, and no official Docker image exists.

## Quickstart

Build the stack, drop your own project into `./projects`, and render it:

```bash
docker compose up -d --build
mkdir -p projects renders
# place your own project at projects/your_track.mmp, then:
bash scripts/run_render.sh        # renders projects/your_track.mmp -> renders/your_track.wav
```

Manual render of any project placed in `./projects`:

```bash
docker exec lmms-render bash -c \
  'QT_QPA_PLATFORM=offscreen lmms --allowroot render /projects/your_track.mmp -o /renders/your_track.wav -f wav -s 44100'
```

CLI syntax (from LMMS `src/core/main.cpp`): `lmms render <project> [-o out] [-f wav] [-s 44100] [-l]`.

## Architecture

```
n8n (orchestration)
   │  webhook → validated parameters (seed/schema) → retry logic
   ▼
.mmp generator (Python, stdlib)  ── writes a valid LMMS project
   ▼
lmms-render container            ── QT_QPA_PLATFORM=offscreen lmms --allowroot render … -f wav
   ▼
master pass (numpy / ffmpeg)     ── loudness target, true-peak ceiling, fade, encode
   ▼
readback / measurement           ── ffprobe + ebur128 + spectral check
```

The container is the render engine; the generator and master pass live outside it.
You supply the project (or your own generator) — the stack renders whatever valid `.mmp` you bring.

## Golden gotchas (verified)

- **`mastervol` in the `.mmp` `<head>` is the REAL master fader.** The mixer `Master` channel
  `volume` is ignored by the headless render. We watched peak stay at 0 dBFS while changing the
  mixer master from 0.6 → 0.15, then drop 0 → −10 dBFS when we set `mastervol` 100 → 25.
  Set `mastervol` for headroom; don't trust the mixer master.
- **Empty effect child elements mute channels.** A mixer channel with `<eq/>`, `<waveshaper/>`,
  `<dynamicsprocessor/>` (no config) can silence the whole channel. Either write a full effect
  config or omit the effect entirely.
- **`QT_QPA_PLATFORM=offscreen`, not xvfb.** `xvfb-run` fails on the slim image (missing `xauth`);
  the offscreen Qt platform needs no X at all.
- **`--allowroot` is required.** LMMS refuses to run as root without it; the container runs as root.
- **192 ticks per 4/4 bar.** Pattern `len` and note `pos`/`len` are in *ticks*, not steps
  (`steps="16"` is steps/bar). A 2-bar pattern is `len="384"`; a 3/4-bar note is 72 ticks.
- **Plugin names have no underscore:** `tripleoscillator`, `sf2player`. A wrong instrument child
  tag yields a silent WAV.
- **`eldata` needs `elvol`** (`amt="1"`, `sustain="1"`) or the envelope can be silent.
- **SoundFont** via `fluid-soundfont-gm` (`FluidR3_GM.sf2`) at `/usr/share/sounds/sf2/`; GM drum kit
  is bank 128. Note: the GM kit's hats/cymbals are dark/quiet — for bright hats we layer
  synthesized bright hat/ride samples instead of relying on the GM kit alone.
- **Filter enable is `fwet="1"`** in `eldata` (0 = filter off). `fcut` is the cutoff in Hz.

## Layout

| Path | Purpose |
|---|---|
| `Dockerfile` | Debian bookworm + apt lmms/ffmpeg/fluid-soundfont-gm |
| `compose.yaml` | service, relative `./projects` + `./renders` volumes, no ports |
| `scripts/run_render.sh` | build + render your own project (placeholder path) |
| `LICENSE` | proprietary for our bits + third-party clarifications |

## License

Our scripts/configs/docs: **© 2026 Sven Hotzkow — all rights reserved** (proprietary, no open-source grant).
LMMS itself is © the LMMS team (GPLv2); Debian packages and FluidR3 belong to their respective owners.
We ship only our wrappers/scripts/docs. Contact: GitHub [@svensons001](https://github.com/svensons001).
