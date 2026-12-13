from math import log10

from PIL import Image, ImageChops

from ..core.engine import payload_capacity, payload_size
from ..crypto.encryption import ENVELOPE_OVERHEAD


def inspect_image(image: Image.Image) -> dict:
    capacity = payload_capacity(image)
    try:
        size = payload_size(image)
    except ValueError:
        size = None
    return {
        "width": image.width,
        "height": image.height,
        "mode": image.mode,
        "plaintext_capacity_bytes": capacity if capacity >= 0 else None,
        "encrypted_capacity_bytes": (
            capacity - ENVELOPE_OVERHEAD if capacity >= ENVELOPE_OVERHEAD else None
        ),
        "frame_detected": size is not None,
        "frame_body_bytes": size,
    }


def compare_images(original: Image.Image, candidate: Image.Image) -> dict:
    """Measure RGB sample distortion and count alpha changes separately."""
    if original.size != candidate.size or original.mode != candidate.mode:
        raise ValueError("Images must have matching dimensions and channel modes.")
    if original.mode not in ("RGB", "RGBA"):
        raise ValueError("Comparison requires RGB or RGBA images.")
    difference = ImageChops.difference(original, candidate)
    histogram = difference.histogram()
    counts = [sum(histogram[value:768:256]) for value in range(256)]
    samples = original.width * original.height * 3
    changed = samples - counts[0]
    mse = sum(value**2 * count for value, count in enumerate(counts)) / samples
    return {
        "rgb_samples": samples,
        "changed_rgb_samples": changed,
        "max_rgb_delta": max(i for i, count in enumerate(counts) if count),
        "rgb_mse": mse,
        "rgb_psnr_db": 10 * log10(255**2 / mse) if mse else None,
        "changed_alpha_samples": sum(histogram[769:]),
    }
