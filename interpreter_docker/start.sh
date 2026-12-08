#!/bin/bash
# Start Xvfb, x11vnc, noVNC, and the Workstation Electron app.
set -e

DISPLAY_NUM=${DISPLAY_NUM:-99}
SCREEN=${SCREEN:-1600x900x24}
VNC_PORT=${VNC_PORT:-5900}
NOVNC_PORT=${NOVNC_PORT:-6080}

export DISPLAY=:${DISPLAY_NUM}

echo "[start] launching Xvfb on $DISPLAY (${SCREEN})"
Xvfb "$DISPLAY" -screen 0 "$SCREEN" -nolisten tcp &

# Wait for the display to come up.
for i in $(seq 1 30); do
  if xdpyinfo -display "$DISPLAY" >/dev/null 2>&1; then
    echo "[start] Xvfb is up"
    break
  fi
  sleep 1
done

echo "[start] launching x11vnc on port $VNC_PORT"
x11vnc -display "$DISPLAY" -forever -shared -nopw -rfbport "$VNC_PORT" -quiet &

echo "[start] launching noVNC web UI on port $NOVNC_PORT"
websockify --web /usr/share/novnc "$NOVNC_PORT" "localhost:$VNC_PORT" &

# Launch the extracted Electron app. --no-sandbox is required for unprivileged
# containers; --disable-gpu avoids GL errors under Xvfb without a real GPU.
echo "[start] launching Workstation app"
APP_BIN=$(find /opt/interpreter/app -maxdepth 2 -type f -executable | grep -iE 'interpreter|workstation|AppRun' | head -1)
if [ -z "$APP_BIN" ] && [ -f /opt/interpreter/app/AppRun ]; then
  APP_BIN=/opt/interpreter/app/AppRun
fi
if [ -z "$APP_BIN" ]; then
  echo "[start] ERROR: could not locate app binary in /opt/interpreter/app"
  ls -la /opt/interpreter/app
  exit 1
fi

exec "$APP_BIN" --no-sandbox --disable-gpu --disable-dev-shm-usage
