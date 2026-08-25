def text_to_bits(text: str) -> str:
    return bytes_to_bits(text.encode("utf-8"))


def bits_to_text(bits: str) -> str:
    return bits_to_bytes(bits).decode("utf-8")


def bytes_to_bits(data: bytes) -> str:
    """Convert bytes into a binary string."""
    return ''.join(format(byte, '08b') for byte in data)


def bits_to_bytes(bits: str) -> bytes:
    """Convert a binary string into bytes."""

    if len(bits) % 8 != 0:
        raise ValueError("Bit string length must be a multiple of 8.")

    return bytes(
        int(bits[i:i + 8], 2)
        for i in range(0, len(bits), 8)
    )
