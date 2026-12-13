"""Run the installed CLI on a deterministic cover and display its measurements."""

import argparse
import json
import subprocess
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont


def make_cover():
    """Render a reproducible contour field using an RGB palette."""
    y, x = np.mgrid[-1:1:160j, -1.5:1.5:240j]
    height = np.sin(3 * x + 1.8 * y) + 0.6 * np.cos(4 * y - x) + 0.25 * x
    bands = np.floor((height + 2.1) * 4).astype(int)
    palette = np.array([
        (18, 34, 53), (24, 57, 73), (32, 85, 93), (47, 115, 115),
        (75, 142, 133), (124, 170, 147), (181, 194, 156), (223, 207, 167),
    ], dtype=np.uint8)
    return Image.fromarray(palette[bands % len(palette)])


def save_figure(cover, encoded, path):
    delta = ImageChops.difference(cover, encoded)
    channels = delta.split()
    changed = ImageChops.lighter(ImageChops.lighter(*channels[:2]), channels[2])
    mask = Image.new("RGB", cover.size, "#122235")
    mask.paste("#ffd18a", (0, 0, *cover.size), changed.point(lambda v: 255 if v else 0))
    sheet = Image.new("RGB", (760, 212), "#122235")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=16)
    for index, (view, title) in enumerate([
        (cover, "Original cover"), (encoded, "Encoded PNG"), (mask, "Changed pixels"),
    ]):
        x = 10 + 250 * index
        sheet.paste(view, (x, 10))
        draw.text((x, 181), title, font=font, fill="#fff5e6")
    with path.open("xb") as target:
        sheet.save(target, format="PNG")


def run_demo(directory, figure):
    cover = make_cover()
    cover.save(directory / "cover.png")
    data = Random(42).randbytes(4096)
    (directory / "payload.bin").write_bytes(data)

    def cli(*args):
        return subprocess.check_output(["secure-steg", *args], cwd=directory, text=True)

    cli("encode", "cover.png", "payload.bin", "encoded.png")
    print(cli("detect", "encoded.png").strip())
    print(cli("inspect", "encoded.png").strip())
    metrics = json.loads(cli("compare", "cover.png", "encoded.png", "--json"))
    print(json.dumps(metrics, indent=2))
    cli("decode", "encoded.png", "recovered.bin")
    recovered = (directory / "recovered.bin").read_bytes()
    if recovered != data:
        raise RuntimeError("Recovered payload differs from input.")
    print(f"Recovered {len(data)} bytes. SHA-256 {sha256(recovered).hexdigest()}")
    if figure:
        with Image.open(directory / "encoded.png") as encoded:
            save_figure(cover, encoded, figure)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figure", type=Path, help="Write a comparison to a new PNG.")
    args = parser.parse_args()
    with TemporaryDirectory() as directory:
        run_demo(Path(directory), args.figure)
