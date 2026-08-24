from PIL import Image


def embed_bits(image: Image.Image, bits: str) -> Image.Image:
    """Embed a binary string into the image using RGB channel LSBs."""

    pixels = image.load()
    bit_index = 0

    for y in range(image.height):
        for x in range(image.width):
            r, g, b = pixels[x, y]

            channels = [r, g, b]

            for i in range(3):
                if bit_index >= len(bits):
                    return image

                channels[i] = (channels[i] & 0xFE) | int(bits[bit_index])
                bit_index += 1

            pixels[x, y] = tuple(channels)

    if bit_index < len(bits):
        raise ValueError("Image does not have enough capacity.")

    return image


def extract_bits(image: Image.Image, num_bits: int) -> str:
    """Extract a specified number of bits from the image LSBs."""

    pixels = image.load()
    extracted = []

    for y in range(image.height):
        for x in range(image.width):
            r, g, b = pixels[x, y]

            for channel in (r, g, b):
                if len(extracted) >= num_bits:
                    return ''.join(extracted)

                extracted.append(str(channel & 1))

    if len(extracted) < num_bits:
        raise ValueError("Image does not contain enough data.")

    return ''.join(extracted)
