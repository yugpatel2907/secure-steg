import argparse
from getpass import getpass
from pathlib import Path

from PIL import Image

from src.stego.analysis.detector import detect
from src.stego.core.engine import decode, encode
from src.stego.crypto.encryption import decrypt, encrypt


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Embed, extract, or detect Secure-SteG payloads.")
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
    args = parser.parse_args(argv)

    try:
        with Image.open(args.image) as image:
            if args.command == "encode":
                if args.output.suffix.lower() != ".png":
                    raise ValueError("The encoded output must have a .png extension.")
                data = args.payload.read_bytes()
                if args.encrypt:
                    password = getpass("Password: ")
                    if password != getpass("Confirm password: "):
                        raise ValueError("Passwords do not match.")
                    data = encrypt(data, password)
                image.load()
                encode(image, data)
                with args.output.open("xb") as output:
                    image.save(output, format="PNG")
            elif args.command == "decode":
                data = decode(image)
                if args.decrypt:
                    data = decrypt(data, getpass("Password: "))
                with args.output.open("xb") as output:
                    output.write(data)
            else:
                found = detect(image)
                print("Secure-SteG header found." if found else "Secure-SteG header not found.")
                return 0 if found else 1
    except (OSError, ValueError, EOFError, Image.DecompressionBombError) as error:
        parser.exit(2, f"error: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
