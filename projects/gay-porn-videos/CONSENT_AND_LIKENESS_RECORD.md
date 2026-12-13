# Consent and likeness record — AZ + DD character cards

> **Director consent given 2026-12-10 02:46 CET**, verbatim: *"Consent to use the
> character cards"* — in direct reply to the open question whether the real-photo-derived
> DD and AZ identity cards may be used for explicit adult content and publication.
> This clears the consent/provenance blocker that `RESEARCH_LTX25_AND_PAID_ROUTES.md` §6
> raised. It does **not** clear the infrastructure-permission question (§3), which is separate.

## What consent covers

| Item | Scope |
|---|---|
| DD identity cards | use in explicit adult keyframes and video, AZ×DD pair work, intended publication |
| AZ identity cards | same |
| Derived artefacts | keyframes, clips, stills, contact sheets generated from those cards |

## What consent does NOT by itself settle

- **Infrastructure permission.** Vast.ai's “obscene” clause and Venice's personal/non-commercial
  ToS remain unclarified in writing. Consent from the director ≠ permission from the GPU host.
- **Age attestation.** Both are adults per the director; no documentary date of birth is on file here.
- **Third-party redistribution** of the source photographs (only the derived cards/clips are in scope).

## Verified card state at time of consent

Checked, not assumed:

| Asset | Path | Count | Centroid |
|---|---|---|---|
| DD cards | `faces/dd_cards_final/` | 16 | `faces/dd/centroid.npz` (128-d) |
| DD originals | `faces/dd_originals/` | 16 | — |
| AZ cards | `faces/az_cards_final/` | 20 | `faces/az/centroid.npz` (128-d) |
| AZ originals | `faces/az_originals/` | 20 | — |

Both centroids load and are 128-dimensional, so the SFace identity gate
(`tools/gate_proof.py`, threshold 0.50) is runnable against both personas.

## Rules that still bind

1. **Real photographs only** for identity references — no AI-generated "self-made" cards
   (doctrine). The AI-generated *partner* exception applies only to a new character with no
   real-person claim.
2. **DD is the feminised persona** — beard excluded in the negative; SFace run against the DD
   centroid, never the raw male face.
3. **One identity, one character** across cards, keyframes and clips.
4. Any frame that ships carries: model/version, checkpoint hash, input provenance, this consent
   reference, and the AI-generation disclosure.

## Status effect

The **keyframe (P1) work is unblocked.** Video rendering is still gated on written
infrastructure permission and on fixing the three standing plate defects (painterly
register, extra person, mangled hands).