# Clean box with fixed versions (25 Dec 2026)

Installs LTX-2.5 on an empty GPU box with exact versions and checksums, and stops on the first mismatch.

**Status: run on a real GPU on 25 Dec 2026** (RTX 6000 Ada, driver 595.91, image from `tools/vast_box.py`): install without a mismatch, one job rendered twice, all 121 frames identical. Not tested: a second box, other GPU models. Rehearsed locally: correct stops on a changed file, wrong checksum, old driver and busy port.

| Part | Fixed to | Where |
|---|---|---|
| Image | `vastai/pytorch`, dated tag with SSH, CUDA 12.6.3 | `versions.env` |
| Python, PyTorch | 3.12.13, 2.8.0+cu126, in our own folder and not the image's | `versions.env`, `requirements.lock` |
| ComfyUI | 0.46.0 (commit) | `versions.env` |
| LTX add-on | 1.1.1 (commit) | `versions.env` |
| 107 Python packages | exact version + checksum | `requirements.lock` |
| 3 model files (38 GB) | repository revision, size + sha256 | `models.lock` |

**Not fixed:** the GPU driver (belongs to the host; minimum 560 is checked) and `git`, `curl`, `ffmpeg`, `aria2` (from Ubuntu if missing; ffmpeg's version is recorded).

**Why these versions:** our 20 Nov run recorded ComfyUI 0.46.0 with PyTorch 2.8.0+cu126 (`higgsfield/67`, section 6). The add-on commit was not recorded; 12 Nov was its newest
commit that day, so it is almost certainly the one used. The Python packages are a reconstruction: the newest allowed on 21 Nov.

## Owner's test
1. Go through the pre-rent checklist (`VIDEO_STANDARD_PRACTICE.md`, section 7). Rent with the `IMAGE` from `versions.env`: 48 GB GPU, at least 100 GB disk, driver 560 or newer. Set the self-destroy cap.
2. Copy the whole `render` folder to the box, then:

```bash
bash /workspace/render/clean_box/setup_clean_box.sh
```

3. Put one approved job in `/workspace/v3bundle` (`jobs.json` and `kf/`), then:

```bash
bash /workspace/render/clean_box/repeat_test.sh JOB_ID
```

4. Pull `/workspace/repeat_JOB_ID` (both clips and `BUILD_RECORD.json`), look at the clips, then destroy the box.

**Pass** = `SETUP_DONE`, `REPEAT_OK`, and the clip passes our normal review. Keep `BUILD_RECORD.json` with every delivered film.
`REPEAT_DIFFERENT` does not mean a bad film; it means we cannot promise an identical re-render, so keep the original clips.

## Changing a version
Change one thing at a time in `versions.env`, repeat the test, then commit. For new Python packages, collect the `requirements.txt` files of both commits plus the three `+cu126` torch lines and run
`uv pip compile` with `--python-version 3.12 --python-platform x86_64-manylinux_2_28 --index https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match --exclude-newer <date> --generate-hashes`.

## Known open points
- **Text encoder:** our file comes from a third-party copy made 13 Aug. The official file is 2,412 bytes smaller, so it is not the same file. We keep the one our films used. Moving to the official
  file needs a Hugging Face login, a new checksum and a new test.
- `setup_full.sh` is unchanged and still installs the newest versions. Replace it only after this test passes.
