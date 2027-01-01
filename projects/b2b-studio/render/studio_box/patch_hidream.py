# HiDream-O1-Image needs flash_attn; on this box use torch SDPA with the same [batch, seq, heads, dim] layout (GQA aware)
p = "/workspace/HiDream-O1-Image/models/qwen3_vl_transformers.py"; s = open(p).read()
if "_sdpa_flash" not in s:
    shim = '''
if _flash_attn_func is None:
    import torch as _t, torch.nn.functional as _F
    def _sdpa_flash(q, k, v, softmax_scale=None, causal=False, **kw):
        q, k, v = (x.transpose(1, 2) for x in (q, k, v))
        o = _F.scaled_dot_product_attention(q, k, v, is_causal=causal, scale=softmax_scale, enable_gqa=k.shape[1] != q.shape[1])
        return o.transpose(1, 2)
    _flash_attn_func = _sdpa_flash
'''
    i = s.index("from transformers.activations import ACT2FN"); s = s[:i] + shim + s[i:]; open(p, "w").write(s); print("patched")
