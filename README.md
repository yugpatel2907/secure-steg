# secure-steg
A secure, research-oriented steganography toolkit for hiding, extracting, encrypting, and detecting hidden data.

## Usage

From the repository root, create a virtual environment and install the dependencies.

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Embed and extract any file using an RGB or RGBA cover image. Choose new output paths for each command.

```sh
.venv/bin/python -m src.stego.cli encode cover.png payload.bin stego.png
.venv/bin/python -m src.stego.cli detect stego.png
.venv/bin/python -m src.stego.cli decode stego.png recovered.bin
```

Add `--encrypt` when encoding and `--decrypt` when decoding to use password-based authenticated encryption. Both commands prompt for the password. Use the original PNG for extraction because resizing or lossy compression can change the embedded bits.

Detection checks for a Secure-SteG header with a payload length that fits the image. It does not scan for other steganographic formats or verify the contents. Exit codes are 0 for a matching header, 1 for no match, and 2 for command errors.

Run the tests with `.venv/bin/python -m pytest`.
