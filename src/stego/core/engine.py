from PIL import Image

from src.stego.core.lsb import capacity_bits, embed_bits, extract_bits
from src.stego.core.payload import HEADER_SIZE, MAGIC, build_payload, parse_payload
from src.stego.utils.binary import bits_to_bytes, bytes_to_bits


def encode(image: Image.Image, data: bytes) -> Image.Image:
    """Embed data into an image."""

    if (HEADER_SIZE + len(data)) * 8 > capacity_bits(image):
        raise ValueError("Image does not have enough capacity.")
    return embed_bits(image, bytes_to_bits(build_payload(data)))


def payload_size(image: Image.Image) -> int:
    """Read the declared payload size and check that it fits the image."""

    header = bits_to_bytes(extract_bits(image, HEADER_SIZE * 8))
    if not header.startswith(MAGIC):
        raise ValueError("Invalid payload magic.")

    size = int.from_bytes(header[len(MAGIC):], byteorder="big")
    if (HEADER_SIZE + size) * 8 > capacity_bits(image):
        raise ValueError("Declared payload length exceeds image capacity.")
    return size


def decode(image: Image.Image) -> bytes:
    """Extract and decode hidden data from an image."""

    total_bits = (HEADER_SIZE + payload_size(image)) * 8
    return parse_payload(bits_to_bytes(extract_bits(image, total_bits)))
