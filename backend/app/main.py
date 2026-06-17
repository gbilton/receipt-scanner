"""FastAPI entrypoint for the receipt scanner.

POST an image to /api/scan and get back structured receipt JSON.
"""

import os

import anthropic
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.ocr import SUPPORTED_MEDIA_TYPES, extract_receipt
from app.schema import Receipt

app = FastAPI(title="Receipt Scanner API")

# Allow the local Vite dev server (and anything set in CORS_ORIGINS) to call us.
_origins = os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in _origins if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_BYTES = 10 * 1024 * 1024  # 10 MB upload cap


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/scan", response_model=Receipt)
async def scan(file: UploadFile = File(...)) -> Receipt:
    if file.content_type not in SUPPORTED_MEDIA_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported type {file.content_type!r}. "
            f"Send one of {sorted(SUPPORTED_MEDIA_TYPES)}.",
        )

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty file.")
    if len(image_bytes) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="Image exceeds 10 MB limit.")

    try:
        return extract_receipt(image_bytes, file.content_type)
    except anthropic.APIError as exc:
        raise HTTPException(status_code=502, detail=f"Model API error: {exc}") from exc
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
