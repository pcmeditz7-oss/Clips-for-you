"""Draw the story's anime key art locally (free, CPU). Model: Animagine XL 4.0 + LCM-LoRA SDXL (both OpenRAIL++).
usage: python generate_images.py MODEL_DIR LORA_FILE OUT_DIR [--steps 10] [--cfg 1.8] [--seed 7] [s01 s02 ...]"""
import argparse, gc, json, os, re, time
import torch
from diffusers import LCMScheduler, StableDiffusionXLPipeline

ap = argparse.ArgumentParser()
ap.add_argument('model'); ap.add_argument('lora'); ap.add_argument('out'); ap.add_argument('only', nargs='*')
ap.add_argument('--steps', type=int, default=8); ap.add_argument('--cfg', type=float, default=1.8)
ap.add_argument('--seed', type=int, default=7); ap.add_argument('--tag', default='')
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prompts.json'), encoding='utf8'))
todo = [k for k in (a.only or cfg['scenes']) if not os.path.exists(f'{a.out}/{k}{a.tag}.png')]

pipe = StableDiffusionXLPipeline.from_pretrained(a.model, torch_dtype=torch.bfloat16)
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
pipe.load_lora_weights(os.path.dirname(a.lora), weight_name=os.path.basename(a.lora)); pipe.fuse_lora(); pipe.unload_lora_weights()
pipe.unet.to(memory_format=torch.channels_last); pipe.set_progress_bar_config(disable=True)
expand = lambda t: re.sub(r'\{(\w+)\}', lambda m: cfg['characters'][m[1]], t)
with torch.no_grad():
    enc = {k: [t.clone() for t in pipe.encode_prompt(expand(cfg['scenes'][k]) + ', ' + cfg['style'], device='cpu', num_images_per_prompt=1,
           do_classifier_free_guidance=True, negative_prompt=cfg['negative'])] for k in todo}
    pipe.text_encoder = pipe.text_encoder_2 = None; gc.collect()
    pipe.vae.to(torch.float32); pipe.vae.enable_tiling()
    for k in todo:
        t0 = time.time(); e, n, pe, pn = enc[k]
        lat = pipe(prompt_embeds=e, negative_prompt_embeds=n, pooled_prompt_embeds=pe, negative_pooled_prompt_embeds=pn, width=768, height=1344,
                   num_inference_steps=a.steps, guidance_scale=a.cfg, generator=torch.Generator().manual_seed(a.seed + int(k[1:3])), output_type='latent').images
        img = pipe.vae.decode(lat.float() / pipe.vae.config.scaling_factor).sample
        pipe.image_processor.postprocess(img)[0].save(f'{a.out}/{k}{a.tag}.png'); print(k, f'{time.time() - t0:.0f}s', flush=True)
