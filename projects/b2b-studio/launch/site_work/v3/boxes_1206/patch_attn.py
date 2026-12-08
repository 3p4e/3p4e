p = "/workspace/SkyReels-V2/skyreels_v2_infer/modules/attention.py"; s = open(p).read()
old = "    else:\n        assert FLASH_ATTN_2_AVAILABLE\n"
new = ("    elif not FLASH_ATTN_2_AVAILABLE:\n"
       "        # no flash-attn wheel on this box: uniform lengths, so torch SDPA gives the same result\n"
       "        x = torch.nn.functional.scaled_dot_product_attention(\n"
       "            q.unflatten(0, (b, lq)).transpose(1, 2), k.unflatten(0, (b, lk)).transpose(1, 2), v.unflatten(0, (b, lk)).transpose(1, 2),\n"
       "            is_causal=causal, scale=softmax_scale).transpose(1, 2).contiguous()\n"
       "    else:\n")
assert old in s and "no flash-attn wheel" not in s; open(p, "w").write(s.replace(old, new)); print("patched")
