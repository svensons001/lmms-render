# LMMS headless render container — Debian bookworm + apt lmms (1.2.2 stable).
# Begründung Basis: apt aus Debian stable ist reproduzierbar und chroot-tauglich;
# AppImage bräuchte FUSE/Entpack-Tricks, offizielles Docker-Image existiert nicht.
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
      lmms xvfb ffmpeg fluid-soundfont-gm \
    && rm -rf /var/lib/apt/lists/*
ENV QT_QPA_PLATFORM=offscreen
WORKDIR /projects
CMD ["sleep", "infinity"]
