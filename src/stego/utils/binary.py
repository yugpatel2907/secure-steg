def text_to_bits(text: str) -> str:
    return ''.join(format(byte, '08b') for byte in text.encode('utf-8'))


def bits_to_text(bits: str) -> str:
    if len(bits) % 8 != 0:
        raise ValueError("Bit string length must be a multiple of 8.")

    data = bytes(
        int(bits[i:i + 8], 2)
        for i in range(0, len(bits), 8)
    )

    return data.decode('utf-8')
