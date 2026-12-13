import numpy as np
from PIL import Image


def capacity_bits(image: Image.Image) -> int:
    """Return the number of bits that can be stored in the image."""

    if image.mode not in ("RGB", "RGBA"):
        raise ValueError("LSB storage requires an RGB or RGBA image.")
    return image.width * image.height * 3


def embed_bits(image: Image.Image, bits: str) -> Image.Image:
    """Embed bits in place using the RGB channels, preserving alpha."""

    if len(bits) > capacity_bits(image):
        raise ValueError("Image does not have enough capacity.")
    if bits.strip("01"):
        raise ValueError("Expected a string containing only 0 and 1.")

    pixels = image.load()
    for offset in range(0, len(bits), 3):
        index = offset // 3
        y, x = divmod(index, image.width)
        channels = list(pixels[x, y])
        for channel, bit in enumerate(bits[offset:offset + 3]):
            channels[channel] = (channels[channel] & 0xFE) | int(bit)
        pixels[x, y] = tuple(channels)
    return image


def extract_bits(image: Image.Image, num_bits: int) -> str:
    """Extract a specified number of bits from the image LSBs."""

    if not 0 <= num_bits <= capacity_bits(image):
        raise ValueError("Requested bit count is outside the image capacity.")

    pixels = image.load()
    extracted = []
    for index in range((num_bits + 2) // 3):
        y, x = divmod(index, image.width)
        extracted.extend(str(channel & 1) for channel in pixels[x, y][:3])
    return "".join(extracted[:num_bits])


def _byte_stripes(image: Image.Image, byte_count: int):
    """Yield rectangular pixel regions and the byte range covered by each.

    Eight rows contain a whole number of bytes at every width. Only the last
    stripe can end mid-row or mid-pixel.
    """
    if not 0 <= byte_count * 8 <= capacity_bits(image):
        raise ValueError("Requested byte count is outside the image capacity.")
    if byte_count == 0:
        return
    row_bits = 3 * image.width
    rows_per_stripe = 8 * max(1, 65536 // (8 * image.width))
    bytes_per_stripe = rows_per_stripe * row_bits // 8
    for start in range(0, byte_count, bytes_per_stripe):
        end = min(start + bytes_per_stripe, byte_count)
        bits = (end - start) * 8
        top = start * 8 // row_bits
        rows = (bits + row_bits - 1) // row_bits
        width = min(image.width, (bits + 2) // 3)
        yield (0, top, width, top + rows), start, end


def embed_bytes(image: Image.Image, data: bytes) -> None:
    """Write byte-aligned data while preserving alpha and unused channels."""
    source = np.frombuffer(data, dtype=np.uint8)
    for box, start, end in _byte_stripes(image, len(data)):
        pixels = np.array(image.crop(box))
        channels = pixels[:, :, :3].flat
        bits = np.unpackbits(source[start:end])
        channels[:bits.size] = (channels[:bits.size] & 0xFE) | bits
        image.paste(Image.fromarray(pixels), box)


def extract_bytes(image: Image.Image, count: int) -> bytes:
    """Pack sequential RGB channel LSBs directly into bytes."""
    result = bytearray()
    for box, start, end in _byte_stripes(image, count):
        pixels = np.asarray(image.crop(box))
        values = pixels[:, :, :3].flat[:(end - start) * 8]
        result.extend(np.packbits(values & 1).tobytes())
    return bytes(result)
