import os
from typing import Optional

from models.schema import DeepfakeResult, FileType

_pipeline = None
_model_name = "dima806/deepfake_vs_real_image_detection"


def _get_pipeline():
    global _pipeline
    if _pipeline is None and os.getenv("ENABLE_DEEPFAKE_MODEL", "true").lower() == "true":
        try:
            from transformers import pipeline

            _pipeline = pipeline(
                "image-classification",
                model=_model_name,
                device=-1,
            )
        except Exception:
            _pipeline = False
    return _pipeline if _pipeline is not False else None


async def detect_deepfake(file_path: str, file_type: FileType) -> DeepfakeResult:
    if file_type != FileType.IMAGE:
        return DeepfakeResult(
            label="n/a",
            confidence=0.0,
            model=_model_name,
            applicable=False,
        )

    pipe = _get_pipeline()
    if pipe is None:
        return DeepfakeResult(
            label="unavailable",
            confidence=0.0,
            model=_model_name,
            applicable=False,
        )

    try:
        from PIL import Image

        image = Image.open(file_path).convert("RGB")
        results = pipe(image)
        best = max(results, key=lambda x: x["score"])
        label = best["label"].lower()
        is_fake = "fake" in label or "deepfake" in label
        return DeepfakeResult(
            label="fake" if is_fake else "real",
            confidence=float(best["score"]),
            model=_model_name,
            applicable=True,
        )
    except Exception:
        return DeepfakeResult(
            label="error",
            confidence=0.0,
            model=_model_name,
            applicable=False,
        )
