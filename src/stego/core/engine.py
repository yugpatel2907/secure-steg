from PIL import Image

from .lsb import capacity_bits, embed_bytes, extract_bytes
from .payload import HEADER_SIZE, MAGIC, build_payload


def payload_capacity(image: Image.Image) -> int:
    """Maximum frame body size in bytes. Negative means the header cannot fit."""
    return min(2**32 - 1, capacity_bits(image) // 8 - HEADER_SIZE)


def encode(image: Image.Image, data: bytes) -> Image.Image:
    """Embed a legacy-compatible STG1 frame in place."""
    if len(data) > payload_capacity(image):
        raise ValueError("Image does not have enough capacity.")
    embed_bytes(image, build_payload(data))
    return image


def payload_size(image: Image.Image) -> int:
    """Read the declared payload size and check that it fits the image."""
    header = extract_bytes(image, HEADER_SIZE)
    if not header.startswith(MAGIC):
        raise ValueError("Invalid payload magic.")

    size = int.from_bytes(header[len(MAGIC):], byteorder="big")
    if size > payload_capacity(image):
        raise ValueError("Declared payload length exceeds image capacity.")
    return size


def decode(image: Image.Image) -> bytes:
    """Extract the bounded STG1 frame body."""
    size = payload_size(image)
    return extract_bytes(image, HEADER_SIZE + size)[HEADER_SIZE:]
