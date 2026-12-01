#!/usr/bin/env python3
"""Wan2.2: many modules call flash_attention() directly (assert FLASH_ATTN_2_AVAILABLE). Without flash-attn (no wheel for every
torch/CUDA/GPU combination), route flash_attention() to the attention() wrapper's torch-SDPA path. Note: that path ignores q_lens/k_lens
(padding masks); fine for single-sample runs. Usage: patch_wan_attn.py [/workspace/Wan2.2]"""
import sys, re, shutil, os
p = os.path.join(sys.argv[1] if len(sys.argv) > 1 else "/workspace/Wan2.2", "wan/modules/attention.py")
s = open(p).read()
if "_flash_attention_impl" in s: print("ATTN_ALREADY_PATCHED")
if "_flash_attention_impl" not in s:
  shutil.copy(p, p + ".orig")
  s = s.replace("def flash_attention(", "def _flash_attention_impl(", 1)
  s += '''

def flash_attention(*args, **kwargs):
    """patched (AZ box, 1 Dec 2026): use flash-attn when installed, else the attention() wrapper's torch SDPA path"""
    if FLASH_ATTN_2_AVAILABLE or FLASH_ATTN_3_AVAILABLE:
        return _flash_attention_impl(*args, **kwargs)
    if "version" in kwargs:
        kwargs["fa_version"] = kwargs.pop("version")
    return attention(*args, **kwargs)
'''
  open(p, "w").write(s); print("ATTN_PATCHED")

# Wan-Animate face blocks have their own attention(mode="flash") with flash_attn_func = None when flash-attn is absent:
# switch that call to the module's own "torch" (SDPA) mode before the layout lookup.
fb = os.path.join(sys.argv[1] if len(sys.argv) > 1 else "/workspace/Wan2.2", "wan/modules/animate/face_blocks.py")
t = open(fb).read()
if "AZ patch" not in t:
    shutil.copy(fb, fb + ".orig")
    t = t.replace("    pre_attn_layout, post_attn_layout = MEMORY_LAYOUT[mode]",
                  "    if mode == \"flash\" and flash_attn_func is None:  # AZ patch 1 Dec 2026: no flash-attn -> torch SDPA\n"
                  "        mode = \"torch\"\n    pre_attn_layout, post_attn_layout = MEMORY_LAYOUT[mode]", 1)
    open(fb, "w").write(t); print("FACE_PATCHED" if "AZ patch" in t else "FACE_PATCH_MISSED")
