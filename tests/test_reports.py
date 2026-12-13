import json
from math import log10
from random import Random

import pytest
from PIL import Image

from src.stego.analysis.report import compare_images, inspect_image
from src.stego.cli import main
from src.stego.core.engine import decode, encode, payload_capacity
from src.stego.core.lsb import embed_bits
from src.stego.core.payload import build_payload
from src.stego.utils.binary import bytes_to_bits


@pytest.mark.parametrize("mode", ["RGB", "RGBA"])
def test_codec_matches_original_wire_format_across_stripes(mode):
    size = (191, 415)
    rng = Random(7)
    cover = Image.frombytes(mode, size, rng.randbytes(size[0] * size[1] * len(mode)))
    data = rng.randbytes(payload_capacity(cover))
    legacy = embed_bits(cover.copy(), bytes_to_bits(build_payload(data)))
    assert encode(cover, data).tobytes() == legacy.tobytes()
    assert decode(legacy) == data
    with pytest.raises(ValueError, match="capacity"):
        encode(cover, data + b"x")


def test_identical_rgb_and_separate_alpha():
    cover = Image.new("RGBA", (1, 1), (2, 3, 4, 0))
    candidate = Image.new("RGBA", (1, 1), (2, 3, 4, 255))
    report = compare_images(cover, candidate)
    assert report["changed_alpha_samples"] == 1
    assert report["rgb_mse"] == 0
    assert report["rgb_psnr_db"] is None
    assert report["max_rgb_delta"] == 0


def test_measurement_matches_hand_calculation():
    a = Image.new("RGB", (1, 1), (0, 0, 1))
    b = Image.new("RGB", (1, 1), (0, 1, 3))
    report = compare_images(a, b)
    assert report["changed_rgb_samples"] == 2
    assert report["max_rgb_delta"] == 2
    assert report["rgb_mse"] == pytest.approx(5 / 3)
    assert report["rgb_psnr_db"] == pytest.approx(10 * log10(255**2 / (5 / 3)))
    assert report["changed_alpha_samples"] == 0


def test_inspect_distinguishes_no_room_from_empty_frame():
    small = inspect_image(Image.new("RGB", (1, 1)))
    assert small["plaintext_capacity_bytes"] is None
    assert small["frame_body_bytes"] is None
    empty = inspect_image(encode(Image.new("RGB", (22, 1)), b""))
    assert empty["plaintext_capacity_bytes"] == 0
    assert empty["frame_detected"]
    assert empty["frame_body_bytes"] == 0
    assert empty["encrypted_capacity_bytes"] is None


def test_cli_capacity_before_password_prompt(tmp_path, monkeypatch):
    cover = tmp_path / "cover.png"
    Image.new("RGB", (16, 16)).save(cover)
    data = tmp_path / "bytes"
    data.write_bytes(bytes(41))  # 96 raw bytes minus the 56 bytes of framing
    output = tmp_path / "output.png"
    monkeypatch.setattr("src.stego.cli.getpass", lambda _: pytest.fail("prompted"))
    with pytest.raises(SystemExit) as exc:
        main(["encode", str(cover), str(data), str(output), "--encrypt"])
    assert exc.value.code == 2
    assert not output.exists()


def test_cli_json(tmp_path, capsys):
    cover = tmp_path / "cover.png"
    Image.new("RGB", (16, 16)).save(cover)
    assert main(["inspect", str(cover), "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["encrypted_capacity_bytes"] == 40
    assert report["plaintext_capacity_bytes"] == 88
    assert main(["compare", str(cover), str(cover), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["rgb_psnr_db"] is None


def test_failed_write_can_be_retried_and_existing_output_is_preserved(tmp_path, monkeypatch):
    cover, data, output = (tmp_path / s for s in ("cover.png", "data", "output.png"))
    Image.new("RGB", (16, 16)).save(cover)
    data.write_bytes(b"test")
    args = ["encode", str(cover), str(data), str(output)]

    def fail_save(self, stream, **kwargs):
        stream.write(b"partial")
        raise OSError("simulated write failure")

    with monkeypatch.context() as patch:
        patch.setattr(Image.Image, "save", fail_save)
        with pytest.raises(SystemExit):
            main(args)
    assert not output.exists()
    assert main(args) == 0
    before = output.read_bytes()
    with pytest.raises(SystemExit):
        main(args)
    assert output.read_bytes() == before
