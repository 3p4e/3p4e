# Open Interpreter Workstation — headless GUI container
#
# The Workstation app is an Electron GUI desktop app (see the workstationupdater
# release bucket). On a headless VPS it runs under Xvfb with x11vnc + noVNC so
# the GUI is reachable from a browser.
#
# Build context must contain (or the compose build will fetch):
#   - Interpreter-latest.AppImage  (downloaded by deploy script into .)
#
# Verified artifact (2026-11-19):
#   https://auth.openinterpreter.com/storage/v1/object/public/workstationupdater/releases/Interpreter-latest.AppImage
#   size: 904,571,554 bytes (~863 MB)

FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive

# Xvfb (virtual display), x11vnc (VNC server), noVNC + websockify (browser UI),
# plus the runtime libraries an Electron app needs on Debian.
RUN apt-get update && apt-get install -y --no-install-recommends \
      xvfb x11vnc websockify x11-utils \
      curl ca-certificates \
      libgtk-3-0 libnss3 libasound2 libgbm1 libxss1 \
      libx11-xcb1 libxcomposite1 libxdamage1 libxrandr2 \
      libxkbcommon0 libdrm2 libxfixes3 libcups2 libpango-1.0-0 \
      libcairo2 libatk-bridge2.0-0 libatk1.0-0 \
    && rm -rf /var/lib/apt/lists/*

# noVNC web assets (websockify ships /usr/share/websockify; noVNC is separate)
RUN curl -fsSL -o /tmp/noVNC.tar.gz \
      https://github.com/novnc/noVNC/archive/refs/tags/v1.4.0.tar.gz \
    && mkdir -p /usr/share/novnc \
    && tar -xzf /tmp/noVNC.tar.gz -C /usr/share/novnc --strip-components=1 \
    && rm /tmp/noVNC.tar.gz

WORKDIR /opt/interpreter

# The AppImage must be provided in the build context by the deploy script.
COPY Interpreter-latest.AppImage /opt/interpreter/Interpreter.AppImage
RUN chmod +x /opt/interpreter/Interpreter.AppImage

# Some Electron AppImages need --no-sandbox inside an unprivileged container.
# FUSE is not available in slim containers; extract the AppImage instead.
RUN /opt/interpreter/Interpreter.AppImage --appimage-extract \
    && mv squashfs-extracted-app /opt/interpreter/app \
    && rm /opt/interpreter/Interpreter.AppImage \
    || (echo "AppImage extraction failed — check FUSE/APPImage format" && exit 1)

COPY start.sh /opt/interpreter/start.sh
RUN chmod +x /opt/interpreter/start.sh

EXPOSE 6080

# No healthcheck against the Electron window — check the VNC/web layer instead.
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
  CMD curl -fsS http://127.0.0.1:6080/vnc.html >/dev/null || exit 1

CMD ["/opt/interpreter/start.sh"]
