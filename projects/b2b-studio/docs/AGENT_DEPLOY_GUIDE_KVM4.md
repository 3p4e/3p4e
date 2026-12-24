# How an agent deploys an application to the KVM4 server

Facts below come from the repo (tools/remote.py, HANDOFF_FOR_OTHER_AGENT.md, the 5 Dec handover). Anything marked CHECK must be confirmed on the box first; do not assume it.

## 0. What KVM4 is
- Hostinger KVM4 VPS in Germany. It runs the **runner/relay** (HTTP shell API), code-server and the ABRACADABRA v3 stack (`abracadabra.srv1231216.hstgr.cloud`). Old stacks are archived under `/opt/archive`.
- The cloud agent container has **no outbound SSH**. Everything goes through the runner: env `RUNNER_URL` + `RUNNER_TOKEN` (or `KVM4_RUNNER_URL`/`KVM4_RUNNER_TOKEN`). Never print the values.
- The public studio site (bigdogma.tech) is **not** on KVM4: it is on the Mumbai VPS, reached from KVM4 with a deploy key (`tools/remote.py india`).
- Standing rule: H3 clips and anything derived from them never rest on or pass through KVM4 (Germany).

## 1. Tools
`python3 projects/b2b-studio/tools/remote.py`
- `relay '<cmd>' [timeout]` shell on KVM4
- `india '<cmd>'` shell on Mumbai (via KVM4)
- `put <local> <path>` / `get` / `rget` checksummed chunked transfer

Never retry a `/shell` call blindly: a dropped connection after the command started can run it twice (this mailed 5 companies twice on 4 Dec). After a timeout, inspect server state first.

## 2. Conventions
- One folder per app: `/opt/stacks/<app>/` with `docker-compose.yml`, `.env` (mode 600, never committed, never printed), data in a named volume or `/opt/stacks/<app>/data`.
- Docker Compose for everything; pin image tags, set `restart: unless-stopped`, a healthcheck, and resource limits.
- Private data and secrets stay on the server (`/opt/bd_work/private`) or in the scratchpad, never in the repo.
- CHECK: which reverse proxy fronts KVM4 (nginx, Traefik or Caddy), free ports (`ss -ltnp`), disk (`df -h`), RAM (`free -h`).

## 3. Deploy procedure
1. **Plan and scope.** State app, subdomain/port, secrets needed, expected disk/RAM. Ask the owner before anything paid, public or outward-facing.
2. **Inspect (read-only).** `docker ps`, `ls /opt/stacks`, `ss -ltnp`, `df -h`, `free -h`, existing proxy config. Pick a free port bound to `127.0.0.1`.
3. **Back up before changing anything existing.** `cp -a /opt/stacks/<app> /opt/backups/<app>.$(date +%F-%H%M)`; for configs, `cp file file.bak.<date>`. New app: nothing to back up, but record the rollback (`docker compose down`, remove folder).
4. **Ship the code.** Small: `git clone`/`pull` on the box from the repo, or `remote.py put`. Large artifacts: `put` (checksummed), then verify `sha256sum`.
5. **Secrets.** Write `.env` from a temporary 600-mode file uploaded via `put`, then delete the temp file. For third-party keys use the secure credential form, never chat. Never `cat .env`.
6. **Build and start.** `cd /opt/stacks/<app> && docker compose config -q && docker compose build && docker compose up -d`.
7. **Verify locally.** `docker compose ps`, `docker compose logs --tail=100`, `curl -fsS http://127.0.0.1:<port>/health`.
8. **Expose.** Add a proxy vhost/route for the (sub)domain (CHECK proxy type), `nginx -t` or equivalent before reload, never restart the proxy blindly because it fronts other apps. DNS A record for the domain (Cloudflare or Hostinger), TLS via the proxy's ACME.
9. **Verify publicly.** `curl -I https://<domain>/`, check headers, a real page load with Playwright if it is a web UI, no console errors.
10. **Report.** What was deployed, URL, ports, files changed, backup location, rollback command, anything unverified. Commit non-secret deploy files (compose, nginx snippet, runbook) to the repo branch and open a PR.

## 4. Rollback
`docker compose down` in the app folder, restore the proxy config from `.bak`, `nginx -t && reload`, restore data from `/opt/backups/<app>...`. Confirm the other apps still answer.

## 5. Guardrails
- No `pkill -f <path>` inside an ssh command that contains the path (it kills the shell itself).
- No destructive commands (`rm -rf`, `docker system prune`, volume delete) without looking at the target and owner approval; this includes volumes and archives.
- No outbound mail from a deploy. Mail sending is separate and needs the owner's approval of the exact message.
- Keep long jobs in the background (`nohup`, `docker compose up -d`) and poll; foreground `sleep` chains are blocked.
- GPU renders are not deployed on KVM4 (no GPU there); heavy jobs go to rented boxes, results are pulled and checksummed.

## 6. Pre-flight checklist for the agent
[ ] runner env set  [ ] disk > 5 GB free  [ ] port free  [ ] backup taken  [ ] secrets via secure route  [ ] health URL defined  [ ] proxy test passes  [ ] rollback written  [ ] owner approved anything public or paid
