"""Measure the in-memory codec independently of PNG I/O and encryption."""

from random import Random
from statistics import median
from time import perf_counter

from PIL import Image

from src.stego.core.engine import decode, encode


def main():
    data = Random(42).randbytes(256 * 1024)
    encoding, decoding = [], []
    for _ in range(5):
        image = Image.new("RGBA", (1024, 1024), (97, 128, 61, 200))
        start = perf_counter()
        encode(image, data)
        encoded = perf_counter()
        recovered = decode(image)
        end = perf_counter()
        if recovered != data:
            raise RuntimeError("Decoded bytes differ from benchmark input.")
        encoding.append(encoded - start)
        decoding.append(end - encoded)
    print(f"Encode {median(encoding) * 1000:.2f} ms")
    print(f"Decode {median(decoding) * 1000:.2f} ms")


if __name__ == "__main__":
    main()
