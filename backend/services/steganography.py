import math
from pathlib import Path

import numpy as np
from PIL import Image

from models.schema import FileType, SteganographyResult


def _lsb_entropy(image: Image.Image) -> float:
    gray = image.convert("L")
    arr = np.array(gray, dtype=np.uint8)
    lsb = arr & 1
    counts = np.bincount(lsb.flatten(), minlength=2)
    probs = counts / counts.sum()
    entropy = -sum(p * math.log2(p) for p in probs if p > 0)
    return float(entropy)


def _chi_square_test(image: Image.Image) -> tuple[float, bool]:
    """Simplified chi-square on LSB pairs for steganalysis hint."""
    gray = image.convert("L")
    arr = np.array(gray, dtype=np.uint8).flatten()
    pairs = (arr[:-1:2] & 0x0F, arr[1::2] & 0x0F)
    if len(pairs[0]) < 10:
        return 1.0, False
    observed = np.zeros(16)
    for a, b in zip(pairs[0], pairs[1]):
        observed[a] += 1
        observed[b] += 1
    expected = observed.sum() / 16
    if expected == 0:
        return 1.0, False
    chi = float(((observed - expected) ** 2 / expected).sum())
    # rough heuristic: high chi with low p suggests non-random LSB
    p_value = max(0.0, min(1.0, 1.0 - chi / (16 * 100)))
    suspicious = p_value < 0.05 and _lsb_entropy(image) < 0.95
    return p_value, suspicious


async def scan_steganography(file_path: str, file_type: FileType) -> SteganographyResult:
    if file_type != FileType.IMAGE:
        return SteganographyResult(
            details="Steganography scan applies to images only.",
            suspicious=False,
        )

    try:
        with Image.open(file_path) as img:
            entropy = _lsb_entropy(img)
            p_value, suspicious = _chi_square_test(img)
            details = (
                f"LSB entropy={entropy:.4f}, chi-square p≈{p_value:.4f}. "
                + ("Elevated steganography indicators." if suspicious else "No strong LSB anomalies.")
            )
            return SteganographyResult(
                lsb_entropy=entropy,
                chi_square_p_value=p_value,
                suspicious=suspicious,
                details=details,
            )
    except Exception as e:
        return SteganographyResult(
            details=f"Steganography scan failed: {e}",
            suspicious=False,
        )
