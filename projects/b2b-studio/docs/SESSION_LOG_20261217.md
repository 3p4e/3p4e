# Session log, 17 Dec 2026 (no private data, no addresses, no secrets)

## Car video render (task #33, 189 clips)
- Scope: 2 manufacturers (Dongfeng 11 films / 110 clips, Foton 15 films / 79 clips), 26 films, 189 clips.
- Design: LTX-2.5 dev bf16, lean (8 steps, CFG 1.0, 1280x704, 121 frames, ~100 s/clip on RTX 6000 Ada).
  Scripts: showcase/run_car.sh, showcase/onstart_car.sh (merged in PR #99).
- Incident: the Vast box rented 7 Dec (22/189 clips done at last look) was gone by 9 Dec and Vast credit was $0.
  Clips were never pulled to the relay, so they are lost. Lesson: pull each clip to the relay as it finishes
  and destroy the box explicitly; never rely on a check-in message surviving a session restart.
- Kept: 189 reviewed keyframes (Mumbai /opt/bd_masters/carkf_o1_20261206/kf), flat tarball on the relay, jobs file.
- Options: Modal (render/modal_ltx.py, needs owner spend approval + token via the secure credential form),
  Vast top-up (~$9), AMD cloud credits (not evaluated). Modal estimate ~6.5 GPU-h, ~$13 list price (unverified).

## Pitch page analytics (26 Nov to 15 Dec, bots and AWS ranges excluded)
- 701 of 907 pages visited, ~2,363 distinct visitors, 3,899 main-page opens.
- 518 pages with film plays (~1,744 plays); 354 pages with an offer PDF download (~465).
- Source: nginx access log read from the docker json-file directly (docker logs was cut at 7 Dec).
- Upper bound only: corporate scanners can look like browsers. No click or email-open tracking exists.

## Inbox (91 messages)
- Real human replies: 3. Forum Thermal (polite decline, busy with opening, not an opt-out),
  Donna Fugata (no thank you, domain blocked), Cedars Hotel (no thank you, domain blocked).
- ~30 automatic acknowledgements / ticket replies / out-of-office; ~25 bounces; rest vendor, newsletter, spam.
- Bounce pattern: many Microsoft-hosted recipients reject with 5.4.1 "Access denied"; one bounce flagged the
  MailChannels sending IP reputation. St James Hospital send failed (SMTP disconnect) and was never retried.
- Routine trig_01AzjJcJzYXmXM3ZQCNt9AWj runs every 2 h; last handled uid 91. Never reply without owner approval.

## Open items
1. Replacement addresses for bounced companies (company's own site only), Microsoft/IP-reputation investigation.
2. Draft thank-you to Forum Thermal (needs owner approval before any send).
3. Car render provider decision and spend approval.
4. Vast support ticket (instance 63005520) must be sent from inside the Vast account.
5. Tasks #16 (branded films) and #25 (video QA) still in progress.
6. Open Brain MCP: no such tool is connected in this session; capture is this file plus the repo history.
