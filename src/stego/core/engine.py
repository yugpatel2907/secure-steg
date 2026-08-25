from PIL import Image

from src.stego.core.lsb import embed_bits, extract_bits
from src.stego.core.payload import build_payload, parse_payload
from src.stego.utils.binary import bytes_to_bits, bits_to_bytes


def encode(image: Image.Image, data: bytes) -> Image.Image:
    """Embed data into an image."""

    payload = build_payload(data)
    bits = bytes_to_bits(payload)

    return embed_bits(image, bits)


def decode(image: Image.Image) -> bytes:
    """Extract and decode hidden data from an image."""

    header_bits = extract_bits(image, 64)
    header = bits_to_bytes(header_bits)

    payload_length = int.from_bytes(header[4:8], byteorder="big")

    total_bits = (8 + payload_length) * 8

    payload_bits = extract_bits(image, total_bits)
    payload = bits_to_bytes(payload_bits)

    return parse_payload(payload)
