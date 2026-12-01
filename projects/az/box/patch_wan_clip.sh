#!/bin/bash
# Wan2.2-Animate: wan/modules/animate/clip.py calls flash_attention() directly (assert FLASH_ATTN_2_AVAILABLE) instead of the
# attention() wrapper that falls back to torch SDPA. Without flash-attn (no wheel for every torch/CUDA/GPU), generate fails at the CLIP
# image encoder. Patch it to the wrapper (its argument is fa_version, not version). Run once after cloning Wan2.2.
F=${1:-/workspace/Wan2.2}/wan/modules/animate/clip.py
[ -f $F.orig ] || cp $F $F.orig
sed -i 's/from \.\.attention import flash_attention/from ..attention import attention/; s/flash_attention(q, k, v, dropout_p=p, causal=self.causal, version=2)/attention(q, k, v, dropout_p=p, causal=self.causal)/; s/flash_attention(q, k, v, version=2)/attention(q, k, v)/' $F
grep -c "flash_attention" $F | grep -q "^0$" && echo CLIP_PATCHED || echo CLIP_PATCH_CHECK
