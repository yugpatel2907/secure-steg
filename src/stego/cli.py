import argparse
import json
from contextlib import contextmanager
from getpass import getpass
from pathlib import Path

from PIL import Image

from .analysis.detector import detect
from .analysis.report import compare_images, inspect_image
from .core.engine import decode, encode, payload_capacity
from .crypto.encryption import ENVELOPE_OVERHEAD, decrypt, encrypt


@contextmanager
def _new_output(path):
    """Create a new file and remove partial output if writing fails."""
    output = path.open("xb")
    try:
        with output:
            yield output
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def _encode(args, image):
    if args.output.suffix.lower() != ".png":
        raise ValueError("The encoded output must have a .png extension.")
    limit = payload_capacity(image) - (ENVELOPE_OVERHEAD if args.encrypt else 0)
    if limit < 0:
        raise ValueError("Cover image is too small for the selected header.")
    with args.payload.open("rb") as source:
        data = source.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"Cover capacity is {limit} bytes for this operation.")
    if args.encrypt:
        password = getpass("Password: ")
        if password != getpass("Confirm password: "):
            raise ValueError("Passwords do not match.")
        data = encrypt(data, password)
    encode(image, data)
    with _new_output(args.output) as output:
        image.save(output, format="PNG")


def _decode(args, image):
    data = decode(image)
    if args.decrypt:
        data = decrypt(data, getpass("Password: "))
    with _new_output(args.output) as output:
        output.write(data)


def _report(args, values):
    if args.json:
        print(json.dumps(values, allow_nan=False))
        return
    for key, value in values.items():
        if value is None:
            value = "infinite (identical RGB)" if key == "rgb_psnr_db" else "n/a"
        elif isinstance(value, float):
            value = f"{value:.6g}"
        print(f"{key.replace('_', ' ')}: {value}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Embed, extract, and measure Secure-SteG payloads.")
    commands = parser.add_subparsers(dest="command", required=True)
    encoder = commands.add_parser("encode", help="Embed a file and save a lossless PNG.")
    encoder.add_argument("image", type=Path)
    encoder.add_argument("payload", type=Path)
    encoder.add_argument("output", type=Path)
    encoder.add_argument("--encrypt", action="store_true", help="Prompt for a password.")

    decoder = commands.add_parser("decode", help="Extract a payload to a file.")
    decoder.add_argument("image", type=Path)
    decoder.add_argument("output", type=Path)
    decoder.add_argument("--decrypt", action="store_true", help="Prompt for a password.")

    detector = commands.add_parser("detect", help="Check for a Secure-SteG header.")
    detector.add_argument("image", type=Path)
    inspector = commands.add_parser("inspect", help="Report image capacity and frame size.")
    inspector.add_argument("image", type=Path)
    comparison = commands.add_parser("compare", help="Measure RGB distortion and alpha changes.")
    comparison.add_argument("image", type=Path, help="Original cover image.")
    comparison.add_argument("candidate", type=Path, help="Encoded or modified image.")
    for command in (inspector, comparison):
        command.add_argument("--json", action="store_true", help="Print a JSON report.")
    args = parser.parse_args(argv)

    try:
        with Image.open(args.image) as image:
            if args.command == "encode":
                _encode(args, image)
            elif args.command == "decode":
                _decode(args, image)
            elif args.command == "inspect":
                _report(args, inspect_image(image))
            elif args.command == "compare":
                with Image.open(args.candidate) as candidate:
                    _report(args, compare_images(image, candidate))
            else:
                found = detect(image)
                print("Secure-SteG header found." if found else "Secure-SteG header not found.")
                return 0 if found else 1
    except (OSError, ValueError, EOFError, Image.DecompressionBombError) as error:
        parser.exit(2, f"error: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
