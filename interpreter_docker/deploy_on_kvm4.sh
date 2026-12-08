#!/usr/bin/env bash
# Deploy Open Interpreter Workstation on KVM4 as a Docker container.
#
#   ./deploy_on_kvm4.sh            # download AppImage + build + start
#   ./deploy_on_kvm4.sh logs       # follow logs
#   ./deploy_on_kvm4.sh stop       # stop and remove
#   ./deploy_on_kvm4.sh update     # re-download AppImage, rebuild, restart
#
# RUN THIS ON KVM4. Downloads the verified Workstation AppImage
# (workstationupdater release bucket), builds the image, starts the
# container. GUI is served in a browser via noVNC behind Traefik at
# https://interpreter.$KVM4_REVERSE_DNS
set -euo pipefail
cd "$(dirname "$0")"

APPIMAGE_URL="https://auth.openinterpreter.com/storage/v1/object/public/workstationupdater/releases/Interpreter-latest.AppImage"
APPIMAGE_FILE="Interpreter-latest.AppImage"

download() {
  echo "==> Downloading Workstation AppImage (~863 MB)..."
  curl -fSL --retry 3 -o "$APPIMAGE_FILE" "$APPIMAGE_URL"
  echo "==> Downloaded: $(du -h "$APPIMAGE_FILE" | cut -f1)"
}

case "${1:-up}" in
  up)
    if [ ! -f .env ]; then
      echo "error: .env missing — copy .env.example and set KVM4_REVERSE_DNS" >&2
      exit 1
    fi
    grep -q '^KVM4_REVERSE_DNS=..*' .env || { echo "error: KVM4_REVERSE_DNS not set in .env" >&2; exit 1; }
    if ! command -v docker >/dev/null 2>&1; then
      echo "error: docker not found on this host" >&2
      exit 1
    fi
    [ -f "$APPIMAGE_FILE" ] || download
    docker compose up -d --build
    sleep 3
    docker compose ps
    echo ""
    echo "==> Workstation GUI: https://interpreter.$(grep -E '^KVM4_REVERSE_DNS=' .env | cut -d= -f2 | tr -d ' ' )"
    echo "==> First start: Electron under Xvfb can take 30-60s to render."
    ;;
  update)
    rm -f "$APPIMAGE_FILE"
    download
    docker compose up -d --build --force-recreate
    ;;
  logs)  docker compose logs -f --tail=100 ;;
  stop)  docker compose down ;;
  *)     echo "usage: $0 [up|update|logs|stop]" >&2; exit 2 ;;
esac