# Open Interpreter Workstation — KVM4 Docker

Desktop app (GUI) of [Open Interpreter](https://www.openinterpreter.com), served
in a browser on the KVM4 VPS via noVNC + Traefik.

> The CLI (`interpreter` 0.0.61) is a **different** artifact — already installed
> globally on this box. This package deploys the **Workstation desktop app**
> (Electron GUI), which is what `/download/linux` serves.

## Evidence (verified 2026-11-19)

| Artifact | URL | Size |
|---|---|---|
| AppImage | `https://auth.openinterpreter.com/storage/v1/object/public/workstationupdater/releases/Interpreter-latest.AppImage` | 904,571,554 B (~863 MB) |
| .deb | same bucket, `Interpreter-linux-amd64.deb` | 757,759,428 B (~723 MB) |

Both URLs return HTTP 200. The `workstationupdater` bucket name confirms this
is the Workstation desktop app, not the CLI.

## Architecture

KVM4 per `setup/INFRASTRUCTURE.md`: Ubuntu 24.04 + Docker + Traefik,
apps published at `https://<app>.<KVM4_REVERSE_DNS>` via the `traefik`
external network. Same pattern as `tools/vast_dashboard`.

The Electron GUI cannot run directly on the headless host, so the container
runs it under **Xvfb** (virtual display) with **x11vnc** + **noVNC** — the GUI
is usable from any browser over HTTPS.

```
browser ──HTTPS──> Traefik :443 ──> container :6080 (noVNC/websockify)
                                        └─> x11vnc :5900 ──> Xvfb :99 ──> Workstation Electron
```

## Deploy (run ON KVM4)

```bash
cd /docker/interpreter   # or wherever you keep compose projects
# copy this directory there, then:
cp .env.example .env && $EDITOR .env   # set KVM4_REVERSE_DNS
./deploy_on_kvm4.sh
```

Then open `https://interpreter.<KVM4_REVERSE_DNS>`.

First launch takes 30–60 s (Electron under Xvfb); watch progress with
`./deploy_on_kvm4.sh logs`.

## Resource footprint on KVM4

KVM4 has 4 vCPU / 16 GB RAM shared with Ollama, Letta, code-server, etc.

| Item | Size |
|---|---|
| AppImage build context | ~863 MB (deleted after image build) |
| Image | ~1.5 GB |
| Runtime RAM | ~1–2 GB (capped at `MEM_LIMIT`, default 3 g) |

## Not verified — known unknowns

Per the never-presume rule, the following is **not** yet proven and must be
checked on first deploy:

1. **Electron under Xvfb** — most Electron apps run fine with
   `--no-sandbox --disable-gpu`, but the Workstation's startup behavior is
   unverified. If it crashes, `docker compose logs` shows the error.
2. **AppImage extraction** — the Dockerfile extracts with
   `--appimage-extract` (no FUSE in slim containers). If the AppImage format
   changes and extraction fails, the build fails loudly at that step.
3. **noVNC + Traefik websocket** — websockify needs a websocket upgrade;
   Traefik passes it by default, but if the canvas stays black, check the
   browser console for a failed `/websockify` upgrade.

## Fallback options (if Electron won't cooperate)

1. **CLI-only container** — the already-installed CLI 0.0.61 can be wrapped
   in a web terminal (ttyd/wetty) if only terminal access is wanted.
2. **Flatpak/X11 socket pass-through** — run on the host with the X socket
   mounted into the container (requires host X; KVM4 is headless, so only
   with Xvfb on the host).

## Update

```bash
./deploy_on_kvm4.sh update   # re-downloads AppImage, rebuilds, restarts
```
