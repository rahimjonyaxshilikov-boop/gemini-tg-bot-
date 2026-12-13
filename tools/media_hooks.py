from pathlib import Path
import httpx
from config import FAL_KEY, HF_TOKEN


async def generate_image_hf(prompt: str, out_dir: str, model: str = "black-forest-labs/FLUX.1-schnell") -> Path | None:
    if not HF_TOKEN:
        return None
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    path = Path(out_dir) / "image.png"
    url = f"https://router.huggingface.co/hf-inference/models/{model}"
    async with httpx.AsyncClient(timeout=120) as client:
        r = await client.post(
            url,
            headers={"Authorization": f"Bearer {HF_TOKEN}"},
            json={"inputs": prompt},
        )
        r.raise_for_status()
        path.write_bytes(r.content)
    return path


async def submit_fal_job(endpoint: str, payload: dict) -> dict:
    if not FAL_KEY:
        raise RuntimeError("FAL_KEY sozlanmagan.")
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            f"https://queue.fal.run/{endpoint}",
            headers={"Authorization": f"Key {FAL_KEY}"},
            json=payload,
        )
        r.raise_for_status()
        return r.json()
