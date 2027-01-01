# Vast.ai boxes: launch and SSH checklist (lessons of 3 Dec 2026)

Sources: docs.vast.ai/instances/sshscp, /guides/instances/connect/overview, /guides/reference/troubleshooting, /api-reference/instances/create-instance.

1. Image tag must exist exactly: `vastai/pytorch:2.8.0-cuda-12.8.1-py312-24.04-2026-11-20` (the short tag `...-py312` fails with
   "manifest not found" and the instance never starts). After PUT /asks/<offer>/ poll GET /instances/<id>/ every 10 s until
   `actual_status == "running"`; treat exited/unknown/offline or a status_msg error as a failure: destroy and retry.
2. Address: with runtype `ssh_direct` use the PUBLIC IP and the host port mapped to 22/tcp (`ports["22/tcp"][0]["HostPort"]`),
   not the sshN.vast.ai proxy host/port (that one timed out). Proxy access needs runtype `ssh` / `ssh_proxy`.
3. Keys: account keys apply only to instances created after the key was added. For an existing Docker instance attach the key:
   POST /instances/<id>/ssh/ {"ssh_key": "<public key>"} (the relay key: `ssh-keygen -y -f /opt/abra-v3/abra_v3_key`); it is accepted
   within about a minute. "Permission denied (publickey)" = key not on the instance (or wrong key / wrong port): check with `ssh -vv`.
4. Relay wrappers (/opt/abra-v3/fv<X>.sh): `ssh -i abra_v3_key -p <port> -o StrictHostKeyChecking=no -o UserKnownHostsFile=<per-box file>
   -o ConnectTimeout=20 -o ServerAliveInterval=15 root@<ip>`; new box = new known_hosts file.
5. Long jobs: start with `setsid nohup ... < /dev/null & disown` in its own ssh call; upload with a separate `cat > file` call
   (`cat > f && nohup ...` in one ssh call hangs or arrives empty). Watchdog in onstart self-destroys on /workspace/DRAINED or at the time limit.

## Which SSH route works from where (checked 25 Dec 2026)
| From | To a Vast box | State |
|---|---|---|
| Our relay (KVM4) or the owner's own computer | `ssh -p <port of 22/tcp> root@<public ip>` | works; used for the whole run of 25 Dec |
| A Claude cloud session, directly | any SSH port | connection refused, even with network access "unrestricted": only HTTPS leaves the container. No setting in the repo changes this |
| A Claude cloud session, through the relay | `render/studio_box/box.py key / run / put / get` | works; this is SSH, one hop later |

Weak point: the relay drops connections, so repeat reads only, never commands that change something. Direct IP or `sshN.vast.ai` depends on `runtype` (point 2); `higgsfield/64_DEPLOYMENT_LESSONS_AND_GUARDS.md`
says "never the direct IP", which was true for boxes rented with `runtype: ssh`.

## Lessons of 5-6 Dec 2026 (O1 re-render)
6. **Interruptible (bid) boxes are paused by any on-demand renter**, whatever the bid: box 64308667 (bid $0.70, minimum $0.47-0.51)
   stopped twice in 3 h ("resources_unavailable, state change queued") and came back only when the GPU freed. Use them only for work
   that can wait; for a deadline rent on-demand. `vast_box.py create <offer> <onstart> <disk> <bid>` rents interruptible.
7. **Pull outputs as they finish**, not only at the end (ASSETS_PACKED): a paused box holds its disk hostage. Same rule as "pull all
   assets before destroying".
8. **`PUT /commands/copy_direct/` between two Docker instances on the same machine hung** ("Receiving copy..." for 15+ min, nothing
   arrived). Stream the work data through the relay instead (`fvA.sh "tar cf - ..." | fvB.sh "tar xf -"`, ~300 MB in a minute) and let
   the new box download the models itself (~20 min). Never copy the whole /workspace: it carries the old box's `.vk` (container id and
   key), and the new box's watchdog would then destroy the old instance instead of itself.
9. Never `pkill -f <path>` inside an ssh command line that contains the same path: it kills its own shell, and the rest never runs.
   Put the commands in a launcher script and run it by name.
10. Interruptible scan: server-side filters (inet_down, disk_space, cpu_ram, cuda_max_good, direct_port_count) silently hid every RTX
   PRO 6000 offer; ask the API with only gpu_ram/num_gpus/rentable/type and filter on the client side.
