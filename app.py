import io, os, threading
import torch
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps
from diffusers import StableDiffusionUpscalePipeline

MODEL_ID = os.getenv("MODEL_ID", "stabilityai/stable-diffusion-x4-upscaler")
MAX_SIDE = int(os.getenv("MAX_INPUT_SIDE", "384"))  # input limit; output is 4x
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
DTYPE = torch.float16 if DEVICE == "cuda" else torch.float32

pipe = StableDiffusionUpscalePipeline.from_pretrained(MODEL_ID, torch_dtype=DTYPE).to(DEVICE)
pipe.enable_attention_slicing()
lock = threading.Lock()  # one image at a time keeps memory safe

app = FastAPI(title="ClearView")

@app.get("/api/health")
def health():
    return {"ok": True, "device": DEVICE, "max_input_side": MAX_SIDE}

@app.post("/api/enhance")
async def enhance(file: UploadFile = File(...), steps: int = Form(20), detail: float = Form(7.5)):
    if not (file.content_type or "").startswith("image/"):
        raise HTTPException(400, "Please upload an image file (JPG, PNG or WebP).")
    try:
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(await file.read()))).convert("RGB")
    except Exception:
        raise HTTPException(400, "This file could not be read as an image.")
    img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    steps = max(5, min(int(steps), 50))
    with lock:
        out = pipe(prompt="sharp, clean, highly detailed, natural photo", image=img,
                   num_inference_steps=steps, guidance_scale=float(detail)).images[0]
    buf = io.BytesIO()
    out.save(buf, format="PNG")
    if DEVICE == "cuda":
        torch.cuda.empty_cache()
    return Response(buf.getvalue(), media_type="image/png")

app.mount("/", StaticFiles(directory="static", html=True), name="static")
