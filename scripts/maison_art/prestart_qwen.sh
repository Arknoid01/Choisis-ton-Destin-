#!/usr/bin/env bash
# Télécharge Qwen-Image-Edit 2511 (fp8) + encodeur + VAE + LoRA Lightning 4 pas sur le volume (≈31 Go), si absents.
M=/workspace/ComfyUI/models; HF=https://huggingface.co
dl() { mkdir -p "$M/$1"; f="$M/$1/$(basename "$2")"; [ -s "$f" ] && { echo "déjà là : $f"; return; }
  echo "$(date +%T) ↓ $2"; curl -sSL --fail -C - -o "$f.part" "$HF/$2" && mv "$f.part" "$f" && echo "$(date +%T) OK $f" || echo "ÉCHEC $2"; }
df -h /workspace
dl diffusion_models Comfy-Org/Qwen-Image-Edit_ComfyUI/resolve/main/split_files/diffusion_models/qwen_image_edit_2511_fp8mixed.safetensors &
dl text_encoders Comfy-Org/Qwen-Image_ComfyUI/resolve/main/split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors &
dl vae Comfy-Org/Qwen-Image_ComfyUI/resolve/main/split_files/vae/qwen_image_vae.safetensors &
dl loras lightx2v/Qwen-Image-Edit-2511-Lightning/resolve/main/Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors &
wait; echo "$(date +%T) FINI"; du -sh /workspace 2>/dev/null | tail -1
