from PIL import Image

from src.stego.core.engine import payload_size


def detect(image: Image.Image) -> bool:
    """Check for a Secure-SteG header with a length that fits the image."""

    try:
        payload_size(image)
    except ValueError:
        return False
    return True
