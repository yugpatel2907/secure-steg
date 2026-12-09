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
