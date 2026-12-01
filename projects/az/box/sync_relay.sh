#!/bin/bash
# Pull AZ box assets to the relay as soon as they exist (owner 1 Dec). Run on the relay: sync_relay.sh <fv-wrapper>
FV=${1:-/opt/abra-v3/fvN.sh}; D=/opt/abra-v3/az_assets; mkdir -p $D /opt/abra-v3/az_lora
pull(){ # remote_path local_path : copy + verify sha256
  [ -f "$2" ] && return 0
  timeout 900 $FV "cat $1" > "$2.part" 2>/dev/null
  a=$(sha256sum "$2.part" | cut -c1-64); b=$(timeout 120 $FV "sha256sum $1" 2>/dev/null | cut -c1-64)
  if [ -n "$a" ] && [ "$a" = "$b" ]; then mv "$2.part" "$2"; echo "$(date +%T) SYNCED $2"; else rm -f "$2.part"; echo "$(date +%T) SYNC_FAIL $1"; fi; }
for s in 02000 02500 03000; do pull /workspace/azlora/az_lora_v6_step$s.safetensors /opt/abra-v3/az_lora/az_lora_v6_step$s.safetensors; done
for a in v h; do pull /workspace/mt2/edit/az_energy_staff_$a.mp4 $D/az_energy_staff_d2_$a.mp4; done
pull /workspace/mt2_assets.tgz $D/az_d2_all_assets.tgz
for s in 02000 02500 03000; do pull /workspace/azlora/az_lora_v8_step$s.safetensors /opt/abra-v3/az_lora/az_lora_v8_step$s.safetensors; done
# draft 3 (box fvA): ./sync_az.sh /opt/abra-v3/fvA.sh
for a in v h; do pull /workspace/mt3/edit/az_energy_staff_$a.mp4 $D/az_energy_staff_d3_$a.mp4; done
pull /workspace/mt3_assets.tgz $D/az_d3_all_assets.tgz
