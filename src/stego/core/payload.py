MAGIC = b"STG1"
HEADER_SIZE = 8


def build_payload(data: bytes) -> bytes:
    """Build a payload containing the magic value, data length, and data."""

    length = len(data)

    header = MAGIC + length.to_bytes(4, byteorder="big")

    return header + data


def parse_payload(payload: bytes) -> bytes:
    """Parse and validate a Secure-SteG payload."""

    if len(payload) < HEADER_SIZE:
        raise ValueError("Payload is too short.")

    magic = payload[:4]

    if magic != MAGIC:
        raise ValueError("Invalid payload magic.")

    length = int.from_bytes(payload[4:8], byteorder="big")

    data = payload[HEADER_SIZE:]

    if len(data) != length:
        raise ValueError("Payload length does not match header.")

    return data
