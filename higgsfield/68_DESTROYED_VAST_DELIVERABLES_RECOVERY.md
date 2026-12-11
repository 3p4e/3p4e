# Destroyed Vast Instances: BOT Deliverables Recovery Report

**Report date:** 2026-12-11  
**Purpose:** Direct the DD/AZ production and research agents to every recovered deliverable from the two destroyed Vast instances.  
**Destruction status:** Both instance deletions returned `success: true`; both IDs were subsequently confirmed absent from the refreshed Vast inventory.

This is a deliverables recovery record, not a full disk-image backup. All known unique generated media, evaluation artifacts, prompts, logs, source references, and reproducibility scripts in the defined retrieval scopes were recovered before destruction. Re-downloadable model weights, dependency caches, and provider caches were intentionally excluded.

## 1. Recovery locator

| Destroyed instance | Role | Primary recovery package | Package SHA-256 | Verification before destruction |
|---|---|---|---|---|
| `64912514` — `ddaz-k6-dev` | Kandinsky/K6 development on RTX 3090; 80 GB disk | `/mnt/agents/output/wan_dd_az_test/K6_development_complete.zip` | `a8288d0c24b8e20e305629151715763a6076f6d09fffb71546a604928d4b3d0c` | ZIP integrity passed; all 30 manifest-listed payloads matched their recorded sizes and SHA-256 hashes. The ZIP contains 31 entries including the retrieval manifest. |
| `64926589` — `ddaz-o1-keyframe-us` | HiDream O1 keyframe and matched K6 experiment on RTX 5000 Ada; 160 GB disk | `/mnt/agents/output/DD_AZ_O1_vs_Qwen_comparison.zip` | `fc3132b3c28bc4962180341723849006558b5397ec14fc300bd2075942d02cf2` | ZIP integrity passed; all 22 checksummed payloads matched. The ZIP contains 23 entries including the checksum manifest. |

**Recovered stopped-disk storage released:** 240 GB.

## 2. Instance 64912514 — ddaz-k6-dev

### Agent entry points

- **Complete recovery ZIP:** `/mnt/agents/output/wan_dd_az_test/K6_development_complete.zip`
- **Extracted working directory:** `/mnt/agents/output/wan_dd_az_test/k6_development/`
- **Retrieval manifest:** `/mnt/agents/output/wan_dd_az_test/k6_development/RETRIEVAL_MANIFEST.json`
- **Development report:** `/mnt/agents/output/wan_dd_az_test/k6_development/Kandinsky_Development_Report.md`
- **Machine-readable batch result:** `/mnt/agents/output/wan_dd_az_test/k6_development/k6_dev_results.json`
- **Logs and reproducibility scripts:** `/mnt/agents/output/wan_dd_az_test/k6_development/logs_and_scripts/`

### Recovered video deliverables

All three recovered K6 development MP4s are H.264, 864×480, 24 fps, 121 frames, approximately 5.042 seconds.

| Video | Purpose | Exact path |
|---|---|---|
| Lock A, seed 1042 | First locked-camera development variant | `/mnt/agents/output/wan_dd_az_test/k6_development/DD_AZ_K6_lock_A_seed1042.mp4` |
| Lock B, seed 2048 | Second locked-camera development variant | `/mnt/agents/output/wan_dd_az_test/k6_development/DD_AZ_K6_lock_B_seed2048.mp4` |
| Micro C, seed 1042 | Micro-motion development variant | `/mnt/agents/output/wan_dd_az_test/k6_development/DD_AZ_K6_micro_C_seed1042.mp4` |

### Complete recovered inventory

The following tree represents the complete 31-entry recovery ZIP. `RETRIEVAL_MANIFEST.json` authenticates the other 30 payloads.

```text
K6_development_complete/
├── DD_AZ_K6_baseline_contact_strip.jpg
├── DD_AZ_K6_baseline_first_frame.png
├── DD_AZ_K6_baseline_last_frame.png
├── DD_AZ_K6_baseline_metrics.json
├── DD_AZ_K6_lock_A_seed1042.mp4
├── DD_AZ_K6_lock_A_seed1042_contact_strip.jpg
├── DD_AZ_K6_lock_A_seed1042_first_frame.png
├── DD_AZ_K6_lock_A_seed1042_last_frame.png
├── DD_AZ_K6_lock_A_seed1042_metrics.json
├── DD_AZ_K6_lock_B_seed2048.mp4
├── DD_AZ_K6_lock_B_seed2048_contact_strip.jpg
├── DD_AZ_K6_lock_B_seed2048_first_frame.png
├── DD_AZ_K6_lock_B_seed2048_last_frame.png
├── DD_AZ_K6_lock_B_seed2048_metrics.json
├── DD_AZ_K6_micro_C_seed1042.mp4
├── DD_AZ_K6_micro_C_seed1042_contact_strip.jpg
├── DD_AZ_K6_micro_C_seed1042_first_frame.png
├── DD_AZ_K6_micro_C_seed1042_last_frame.png
├── DD_AZ_K6_micro_C_seed1042_metrics.json
├── Kandinsky_Development_Report.md
├── RETRIEVAL_MANIFEST.json
├── k6_dev_logs_and_scripts.tar.gz
├── k6_dev_results.json
├── k6_micro_C_result.json
└── logs_and_scripts/
    ├── k6_dev.log
    ├── k6_micro_C.log
    ├── provision_k6_dev.log
    ├── provision_k6_dev.sh
    ├── render_k6_dev.py
    ├── render_k6_dev_c.py
    └── start_k6_dev.sh
```

### Recovery scope

The retrieval scope covers all Kandinsky development videos, contact sheets, first/last review frames, motion metrics, prompts and job records, generation and provisioning logs, and reproducibility scripts. Model weights were excluded. No unique K6 development deliverable identified during close-out remains dependent on the destroyed instance.

## 3. Instance 64926589 — ddaz-o1-keyframe-us

### Agent entry points

- **Complete recovery ZIP:** `/mnt/agents/output/DD_AZ_O1_vs_Qwen_comparison.zip`
- **Byte-identical redundant backup ZIP:** `/mnt/agents/backup/1a25ae2e-2312-8e34-8000-04ba6481db49/v1/output/DD_AZ_O1_vs_Qwen_comparison.zip`
- **Extracted O1 working directory:** `/mnt/agents/output/wan_dd_az_test/keyframe_o1/`
- **Comparison and close-out report:** `/mnt/agents/output/wan_dd_az_test/keyframe_o1/O1_vs_Qwen_DD_AZ_comparison.md`
- **Archive checksum manifest:** `/mnt/agents/output/wan_dd_az_test/keyframe_o1/ARCHIVE_MANIFEST_SHA256.txt`
- **O1 generation prompt:** `/mnt/agents/output/wan_dd_az_test/keyframe_o1/o1_prompt.txt`

Both ZIP copies have the same SHA-256: `fc3132b3c28bc4962180341723849006558b5397ec14fc300bd2075942d02cf2`.

### Primary recovered media

| Deliverable | Details | Exact path |
|---|---|---|
| O1 DD/AZ keyframe | PNG, 2560×1440, RGB | `/mnt/agents/output/wan_dd_az_test/keyframe_o1/O1_DD_AZ_seed1042.png` |
| O1-conditioned K6 Micro C video | H.264, 864×480, 24 fps, 121 frames, approximately 5.042 seconds | `/mnt/agents/output/wan_dd_az_test/keyframe_o1/O1_DD_AZ_K6_micro_C_seed1042.mp4` |
| Qwen-versus-O1 visual comparison | JPEG, 2000×660 | `/mnt/agents/output/wan_dd_az_test/keyframe_o1/Qwen_vs_O1_keyframe_comparison.jpg` |
| Qwen reference keyframe inside recovery ZIP | PNG, 1392×752, RGB | `reference/Qwen_DD_AZ_natural_keyframe.png` inside `DD_AZ_O1_vs_Qwen_comparison.zip` |

The original O1 image and matched K6 video also matched their remote SHA-256 hashes before the instance was stopped:

- `O1_DD_AZ_seed1042.png`: `02bd7f0c2afa850701acad2b9efa640bb9eb020cd0a9d4957ba25506510b6dc2`
- `O1_DD_AZ_K6_micro_C_seed1042.mp4`: `c496596c03308e3e2fd1f45e98699e1d5f773ac514c24fd32a7912cdde9fa476`

### Complete recovered inventory

The following tree represents the complete 23-entry recovery ZIP. `ARCHIVE_MANIFEST_SHA256.txt` authenticates the other 22 payloads.

```text
DD_AZ_O1_vs_Qwen_comparison/
├── keyframe_o1/
│   ├── AZ_frontal.png
│   ├── DD_frontal.png
│   ├── O1_DD_AZ_K6_micro_C_seed1042.mp4
│   ├── O1_DD_AZ_seed1042.png
│   ├── O1_vs_Qwen_DD_AZ_comparison.md
│   ├── Qwen_vs_O1_keyframe_comparison.jpg
│   ├── ARCHIVE_MANIFEST_SHA256.txt
│   ├── k6_o1.log
│   ├── k6_o1_result.json
│   ├── o1_keyframe.log
│   ├── o1_prompt.txt
│   ├── provision_o1_keyframe.log
│   └── evaluation/
│       ├── o1_k6_micro_C_seed1042_contact_strip.jpg
│       ├── o1_k6_micro_C_seed1042_face_frame_records.json
│       ├── o1_k6_micro_C_seed1042_face_identity.json
│       ├── o1_k6_micro_C_seed1042_first_frame.png
│       ├── o1_k6_micro_C_seed1042_last_frame.png
│       ├── o1_k6_micro_C_seed1042_metrics.json
│       ├── o1_seed1042_keyframe_identity.json
│       └── qwen_reference_keyframe_identity.json
├── reference/
│   └── Qwen_DD_AZ_natural_keyframe.png
└── source_assets/
    ├── AZ_card.jpg
    └── DD_card.jpg
```

### Research conclusion preserved for the next agent

The recovered comparison records separate keyframe fidelity, downstream composition stability, and motion sufficiency. Qwen was stronger on source-card fidelity; O1 was stronger on composition and downstream stability in the matched test; the O1/K6 clip remained too static. No nearby-seed batch or higher-quality pilot was started during close-out. Any continuation should use the recovered O1 keyframe, prompt, seed records, evaluation code references, and report rather than assuming that the destroyed disk is available.

## 4. Recovery instructions

For either package:

1. Copy the ZIP to the agent's working area.
2. Verify the package SHA-256 against Section 1.
3. Extract the ZIP.
4. For `64912514`, read `RETRIEVAL_MANIFEST.json` and `Kandinsky_Development_Report.md` first.
5. For `64926589`, read `O1_vs_Qwen_DD_AZ_comparison.md` and validate files with `ARCHIVE_MANIFEST_SHA256.txt` first.
6. Treat all recovered videos as research/development artifacts, not owner-approved production deployments.

Example verification commands:

```bash
sha256sum /mnt/agents/output/wan_dd_az_test/K6_development_complete.zip
sha256sum /mnt/agents/output/DD_AZ_O1_vs_Qwen_comparison.zip
```

## 5. Operational boundaries

- Only instances `64912514` and `64926589` were destroyed in this cleanup.
- `64693199`, `64783887`, and `64923497` were not destroyed.
- Running instance `65238589` (`ddaz-stage1`) was not modified.
- Other files under `/mnt/agents/output/wan_dd_az_test/`, including `self_hosted/` and `A6000_complete_retrieved_deliverables.zip`, belong to earlier/separate retrieval scopes and must not be misattributed to the two instances documented here.
- No credentials, instance API keys, private SSH details, or provider secrets are included in this report.
