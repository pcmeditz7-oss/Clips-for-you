# give the small pictures back their fine skin: only the finest detail is taken from the image model, shape and likeness stay
import torch, sys, time, cv2, numpy as np
from PIL import Image
from diffusers import StableDiffusionImg2ImgPipeline, DDIMScheduler, AutoencoderKL, UNet2DConditionModel
from transformers import CLIPTextModel, CLIPTokenizer
import os; S=os.environ.get('AI_MODELS','.')+'/'; dt=torch.bfloat16
p=StableDiffusionImg2ImgPipeline(vae=AutoencoderKL.from_pretrained(S+'vaeft',torch_dtype=torch.float32),text_encoder=CLIPTextModel.from_pretrained(S+'rv/text_encoder',torch_dtype=dt),tokenizer=CLIPTokenizer.from_pretrained(S+'rv/tokenizer'),unet=UNet2DConditionModel.from_pretrained(S+'rv/unet',torch_dtype=dt),scheduler=DDIMScheduler.from_pretrained(S+'rv/scheduler',timestep_spacing='trailing'),safety_checker=None,feature_extractor=None,requires_safety_checker=False)
p.load_lora_weights(S+'lora/hyper8.safetensors'); p.fuse_lora(); p.set_progress_bar_config(disable=True); p.vae.to(dt)
Q=dict(mans='30 year old lean Pakistani man, scared, raised dark brown eyebrows, very thin short black moustache, dark brown eyes',zoya='young Pakistani woman, worried',ammi='50 year old Pakistani woman, pale white blind eyes, fine wrinkles, nose ring',lady='45 year old Pakistani woman, worried, mole',sana='young thin Pakistani woman, worried, dark circles',khala='undead zombie woman, grey dead skin with fine dark cracks and veins, black eye sockets, horror film makeup')
for w in sys.argv[2:]:
    im=cv2.imread(f'fu_{w}.png'); m=(im.max(2)>0).astype(np.float32); m=cv2.GaussianBlur(cv2.erode(m,np.ones((9,9))),(0,0),6)[...,None]; x=im*m+np.array([14,12,12])*(1-m); x=cv2.resize(x,(704,704),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)
    for st in map(float,sys.argv[1].split(',')):
        t=time.time(); o=p(f'RAW photo, close up front view of the face of a {Q[w]}, black background, detailed skin texture, pores, sharp focus, film still, photorealistic',image=Image.fromarray(x[...,::-1]),strength=st,num_inference_steps=16,guidance_scale=0,generator=torch.Generator().manual_seed(4)).images[0]
        o.save(f'en_{w}_{int(st*100)}.png'); print(w,st,round(time.time()-t,1),flush=True)
