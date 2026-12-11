---
title:Clear-Your-Image
emoji: 🔍
colorFrom: blue
colorTo: gray
sdk: docker
app_port: 7860
---
# ClearView – diffusion image enhancer

Upload a blurry or small photo and get a sharper 4x version, made by the Stable Diffusion x4 Upscaler.

## Run locally (NVIDIA GPU recommended)
```
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --port 7860
```
Open http://localhost:7860. First start downloads the model (~3 GB).

## Deploy free-ish: Hugging Face Spaces
1. Create a new Space at huggingface.co/new-space, choose **Docker** (blank).
2. Push these files to it (`git push`) – the README header above configures the port.
3. Settings → Hardware → pick a GPU (T4 small is enough). Free CPU works but takes minutes per image.

## Other hosts
Any GPU host works (RunPod, Modal, AWS g4dn, Render GPU): build the Dockerfile and expose port 7860.

## Settings (environment variables)
- `MAX_INPUT_SIDE` (default 384): longest input side in px. Output is 4x. Raise only if you have 16 GB+ VRAM.
- `MODEL_ID`: swap in another x4 upscaler checkpoint.

## Notesels invent plausible detail, so results are not a forensic restoration. Say so on your site.
Diffusion mod
