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
