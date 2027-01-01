"""Detail pass: an existing clip is enlarged, half covered with noise and cleaned again by LTX-2.5 (video to video). Same movement, new fine detail.
sharp.py JOB...   job = NAME:CLIP:STRENGTH:SEED[:PICTURE]  (clip 8k+1 frames, sides divisible by 32; picture = sharp still for frame 0)"""
import sys, time, torch, subprocess, os
from ltx_core.components.noisers import GaussianNoiser
from ltx_core.loader import LTXV_LORA_COMFY_RENAMING_MAP, LoraPathStrengthAndSDOps
from ltx_core.model.video_vae import AUTO_TILING
from ltx_core.types import VideoPixelShape
from ltx_pipelines.retake import RetakePipeline
from ltx_pipelines.utils.denoisers import SimpleDenoiser
from ltx_pipelines.utils.helpers import ensure_tiling_config, image_conditionings, video_latent_from_file
from ltx_pipelines.utils.media_io import encode_video, get_videostream_metadata
from ltx_pipelines.utils.model_paths import ModelPaths
from ltx_pipelines.utils.types import ImageConditioningInput, ModalitySpec, VideoAudio
SIG = {"low": [.421875, .2, 0], "mid": [.625, .421875, .2, 0], "high": [.8, .625, .421875, .2, 0]}
M = "/workspace/ltx/"; D = torch.device("cuda"); T = torch.bfloat16
with torch.inference_mode():
    p = RetakePipeline(ModelPaths.from_split(transformer_path=M+"dev.safetensors", text_encoder_path=M+"te.safetensors", video_vae_path=M+"vvae.safetensors", audio_vae_path=M+"avae.safetensors"),
        loras=[LoraPathStrengthAndSDOps(M+"dlora.safetensors", 0.8, LTXV_LORA_COMFY_RENAMING_MAP)], distilled=True)
    jobs = [j.split(":") for j in sys.argv[1:]]; clips = list(dict.fromkeys(j[1] for j in jobs))
    ctx = dict(zip(clips, [c.video_encoding for c in p.prompt_encoder([open(f"/workspace/{c}.txt").read() for c in clips])])); lat = {}; print("PROMPTS", flush=True)
    for name, c, s, seed, *pic in jobs:
        t = time.time(); o = f"/workspace/clips/{name}.mp4"
        try:
            sh = get_videostream_metadata(f"/workspace/k/{c}.mp4")
            if c not in lat: lat[c] = p.image_conditioner(lambda e: video_latent_from_file(video_encoder=e, file_path=f"/workspace/k/{c}.mp4", output_shape=sh, dtype=T, device=D))
            cond = []
            if pic:
                im = p.image_conditioner.load_conditionings([ImageConditioningInput.replace(f"/workspace/k/{pic[0]}", 0, 1.0, 0)])
                cond = p.image_conditioner(lambda e: image_conditionings(images=im, height=sh.height, width=sh.width, video_encoder=e, dtype=T, device=D))
            g = torch.Generator(device=D).manual_seed(int(seed)); sig = torch.tensor(SIG[s], dtype=torch.float32, device=D)
            st, _ = p.stage(denoiser=SimpleDenoiser(), sigmas=sig, noiser=GaussianNoiser(generator=g),
                modalities=VideoAudio(video=ModalitySpec(latent=lat[c], conditioning_fps=sh.fps, context=ctx[c], conditionings=cond, noise_scale=SIG[s][0])))
            tc = ensure_tiling_config(AUTO_TILING, vae_checkpoint_path=p.video_decoder.checkpoint_path, video_shape=VideoPixelShape(batch=1, frames=sh.frames, height=sh.height, width=sh.width, fps=sh.fps),
                diffvae_optimization=p.video_decoder.diffvae_optimization, device=D, vae_dtype=T)
            encode_video(video=p.video_decoder(st.latent, tc, g, dtype=T), fps=sh.fps, audio=None, output_path=o, video_chunks_number=None, crf=12)
            print(f"OK clips/{name}.mp4", round(time.time()-t), "s", flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print(f"FAIL clips/{name}.mp4", type(e).__name__, str(e)[:200], flush=True); torch.cuda.empty_cache()
