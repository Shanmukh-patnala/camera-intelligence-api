"""
Object & clothing service.

Two layers:
1. Local classification (always available, offline) using a pretrained
   torchvision model - identifies general object categories.
2. Optional reverse-image / visual search via a pluggable provider
   (e.g. SerpApi's Google Lens API) for more specific results like
   brand/model of an object or a clothing item. Requires an API key -
   see .env.example. If no key is configured, this layer is skipped
   and only the local classification result is returned.
"""

import io
import os

import requests
from PIL import Image
import torch
from torchvision import models, transforms

# ---- Local offline classifier (ResNet50 pretrained on ImageNet) ----
_weights = models.ResNet50_Weights.DEFAULT
_model = models.resnet50(weights=_weights)
_model.eval()
_categories = _weights.meta["categories"]
_preprocess = _weights.transforms()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")  # optional, for reverse image / Lens search


def classify_object_local(image_bytes: bytes, top_k: int = 3) -> list[dict]:
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    batch = _preprocess(image).unsqueeze(0)

    with torch.no_grad():
        logits = _model(batch)
        probs = torch.nn.functional.softmax(logits[0], dim=0)

    top_probs, top_idxs = torch.topk(probs, top_k)
    return [
        {"label": _categories[idx], "confidence": round(float(p), 3)}
        for p, idx in zip(top_probs, top_idxs)
    ]


def reverse_image_search(image_bytes: bytes) -> dict | None:
    """
    Optional: search the web for visually similar products (objects or
    clothing) using SerpApi's Google Lens engine. Returns None if no
    API key is configured, or a dict of matches if it is.

    This is scoped to OBJECTS/CLOTHING only - see face_service.py for
    why the same approach is intentionally NOT used for faces.
    """
    if not SERPAPI_KEY:
        return None

    # SerpApi's Lens endpoint needs a public image URL rather than raw bytes.
    # In production, upload the image to your own storage/CDN first and pass
    # that URL here. This function is stubbed to show the integration point.
    raise NotImplementedError(
        "Wire this up to your image hosting + SerpApi 'google_lens' engine, "
        "then set SERPAPI_KEY in your environment to enable this feature."
    )


def identify_object(image_bytes: bytes) -> dict:
    local_results = classify_object_local(image_bytes)
    web_results = None
    try:
        web_results = reverse_image_search(image_bytes)
    except NotImplementedError:
        pass

    return {
        "local_classification": local_results,
        "web_search": web_results,
        "web_search_enabled": SERPAPI_KEY is not None,
    }
