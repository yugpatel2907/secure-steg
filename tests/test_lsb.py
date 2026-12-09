import pytest
from PIL import Image

from src.stego.analysis.detector import detect
from src.stego.cli import main
from src.stego.core.engine import decode, encode
from src.stego.core.lsb import embed_bits, extract_bits
from src.stego.core.payload import MAGIC
from src.stego.crypto.encryption import decrypt, encrypt
from src.stego.utils.binary import bytes_to_bits


@pytest.mark.parametrize("bits", ["", "1", "11", "111", "1111", "11111", "111111"])
def test_partial_pixels_preserve_other_channels(bits):
    image = Image.new("RGBA", (2, 1), (100, 100, 100, 42))
    assert embed_bits(image, bits) is image
    assert extract_bits(image, 6) == bits + "0" * (6 - len(bits))
    assert image.getchannel("A").tobytes() == bytes([42, 42])


@pytest.mark.parametrize("bits", ["1111", "10x"])
def test_invalid_embedding_preserves_image(bits):
    image = Image.new("RGB", (1, 1))
    with pytest.raises(ValueError):
        embed_bits(image, bits)
    assert image.getpixel((0, 0)) == (0, 0, 0)


@pytest.mark.parametrize("data", [b"", b"\x00\xff", b"abc"])
def test_payload_round_trip(data):
    image = Image.new("RGB", (32, 1))
    assert not detect(image)
    assert detect(encode(image, data))
    assert decode(image) == data


def test_detector_rejects_impossible_length_and_small_images():
    image = Image.new("RGB", (22, 1))
    embed_bits(image, bytes_to_bits(MAGIC + b"\x00\x00\x00\x01"))
    assert not detect(image)
    assert not detect(Image.new("RGB", (1, 1)))
    with pytest.raises(ValueError, match="length exceeds"):
        decode(image)


def test_encryption_authenticates_data():
    data = encrypt(b"binary\x00data", "test password")
    assert decrypt(data, "test password") == b"binary\x00data"
    with pytest.raises(ValueError, match="Incorrect password"):
        decrypt(data, "wrong password")
    modified = data[:-1] + bytes([data[-1] ^ 1])
    with pytest.raises(ValueError, match="damaged"):
        decrypt(modified, "test password")


def test_cli_round_trip(tmp_path, monkeypatch):
    cover, stego = tmp_path / "cover.png", tmp_path / "stego.png"
    payload, recovered = tmp_path / "input.bin", tmp_path / "output.bin"
    Image.new("RGB", (32, 32)).save(cover)
    payload.write_bytes(b"\x00\xff")
    monkeypatch.setattr("src.stego.cli.getpass", lambda prompt: "test password")

    assert main(["detect", str(cover)]) == 1
    assert main(["encode", str(cover), str(payload), str(stego), "--encrypt"]) == 0
    assert main(["detect", str(stego)]) == 0
    assert main(["decode", str(stego), str(recovered), "--decrypt"]) == 0
    assert recovered.read_bytes() == payload.read_bytes()
