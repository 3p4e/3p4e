import modal
from pathlib import Path
import json

app = modal.App('az-ohwx-v4-training')

image = (modal.Image.debian_slim(python_version='3.11')
    .pip_install(
        'torch==2.3.0',
        'torchvision==0.18.0',
        'xformers==0.0.27',
        'accelerate==0.30.1',
        'transformers==4.41.2',
        'diffusers==0.29.2',
        'safetensors==0.4.3',
        'peft==0.11.1',
        'bitsandbytes==0.43.1',
        'opencv-python-headless',
        'pillow',
        'numpy',
        'huggingface_hub<1.0',
        'einops',
        'omegaconf',
        'kornia',
    )
    .apt_install('git', 'libgl1', 'libglib2.0-0')
    .run_commands(
        'cd /opt && git clone https://github.com/kohya-ss/sd-scripts.git',
        'cd /opt/sd-scripts && git checkout a1a3a3f',
        'pip install -e /opt/sd-scripts',
    ))

vol = modal.Volume.from_name('vast-ddaz-assets', create_if_missing=True)

@app.function(image=image, volumes={'/assets': vol}, timeout=3600, gpu='L40S')
def train_az_v4_lora():
    import os
    import subprocess
    import json
    import shutil
    from pathlib import Path
    import hashlib
    
    dataset_dir = Path('/tmp/az_v4_dataset')
    dataset_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Copy AZ face cards (20 final)
    face_src = Path('/assets/faces/az_cards_final')
    if face_src.exists():
        for f in face_src.glob('*'):
            if f.suffix.lower() in ['.png', '.jpg', '.jpeg']:
                shutil.copy2(f, dataset_dir / f.name)
        face_count = len(list(dataset_dir.glob('*.png')))
        print('Copied ' + str(face_count) + ' face cards')
    
    # 2. Copy AZ torso/body keyframes
    body_src = Path('/assets/media/ddaz_gen_probe/gen_jugg_fixed/out_jugg_fixed')
    if body_src.exists():
        for f in body_src.glob('*AZ*'):
            if f.suffix.lower() in ['.png', '.jpg', '.jpeg']:
                shutil.copy2(f, dataset_dir / f.name)
        body_count = len(list(dataset_dir.glob('*.png')))
        print('Copied body keyframes, total now: ' + str(body_count))
    
    # 3. Copy AZp real genital cards (v4)
    genital_src = Path('/assets/media/ddaz_gen_probe/az_real_cards_v4')
    if genital_src.exists():
        for f in genital_src.glob('*.png'):
            shutil.copy2(f, dataset_dir / f.name)
        genital_count = len(list(dataset_dir.glob('*.png')))
        print('Copied genital cards, total now: ' + str(genital_count))
    
    # Create caption files
    for img in dataset_dir.glob('*.png'):
        caption = 'az, nude, male, realistic, detailed'
        if 'AZp_real' in img.name:
            caption = 'az, penis, genital, flaccid, realistic, detailed'
        elif 'AZ_' in img.name or 'AZ-' in img.name or img.name.startswith('fixed_jugg_AZ'):
            caption = 'az, nude, full body, male, realistic, detailed'
        else:
            caption = 'az, face, portrait, male, bald, clean shaven, realistic, detailed'
        (dataset_dir / (img.stem + '.txt')).write_text(caption)
    
    total_images = len(list(dataset_dir.glob('*.png')))
    print('Dataset prepared: ' + str(total_images) + ' images with captions')
    
    output_dir = Path('/assets/lora_weights/sdxl_v4_real_az')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    model_path = '/assets/models/checkpoints/juggernautXL_version6Rundiffusion.safetensors'
    if not Path(model_path).exists():
        import urllib.request
        url = 'https://huggingface.co/frankjoshua/juggernautXL_version6Rundiffusion/resolve/main/juggernautXL_version6Rundiffusion.safetensors'
        print('Downloading JuggernautXL v6...')
        urllib.request.urlretrieve(url, model_path)
    
    cmd = [
        'python', '/opt/sd-scripts/sdxl_train_network.py',
        '--pretrained_model_name_or_path', model_path,
        '--train_data_dir', str(dataset_dir),
        '--output_dir', str(output_dir),
        '--output_name', 'az_ohwx_v4',
        '--save_model_as', 'safetensors',
        '--network_module', 'networks.lora',
        '--network_dim', '16',
        '--network_alpha', '16',
        '--learning_rate', '1e-4',
        '--optimizer_type', 'AdamW8bit',
        '--max_train_steps', '800',
        '--save_every_n_steps', '200',
        '--mixed_precision', 'fp16',
        '--gradient_checkpointing',
        '--cache_latents',
        '--cache_latents_to_disk',
        '--seed', '42',
        '--resolution', '1024,1024',
        '--train_batch_size', '1',
        '--max_data_loader_n_workers', '2',
        '--lr_scheduler', 'cosine_with_restarts',
        '--lr_warmup_steps', '50',
        '--noise_offset', '0.0357',
        '--clip_skip', '2',
        '--min_snr_gamma', '5',
    ]
    
    print('Starting training...')
    result = subprocess.run(cmd, capture_output=True, text=True, cwd='/opt/sd-scripts')
    
    print('STDOUT:')
    print(result.stdout[-5000:] if len(result.stdout) > 5000 else result.stdout)
    print('STDERR:')
    print(result.stderr[-5000:] if len(result.stderr) > 5000 else result.stderr)
    print('Return code: ' + str(result.returncode))
    
    output_files = list(output_dir.glob('*'))
    print('Output files: ' + str([str(f) for f in output_files]))
    
    lora_file = output_dir / 'az_ohwx_v4.safetensors'
    sha256 = None
    if lora_file.exists():
        with open(lora_file, 'rb') as f:
            sha256 = hashlib.sha256(f.read()).hexdigest()
        print('LoRA SHA256: ' + sha256)
        print('LoRA size: ' + str(lora_file.stat().st_size / 1024 / 1024) + ' MB')
    
    return {
        'returncode': result.returncode,
        'dataset_size': total_images,
        'output_files': [str(f) for f in output_files],
        'lora_sha256': sha256,
    }

print('Launching AZ v4 LoRA training on Modal L40S...')
with app.run():
    result = train_az_v4_lora.remote()
    print('Training result: ' + json.dumps(result, indent=2))
