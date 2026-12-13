# Secure-SteG

Secure-SteG is a Python toolkit for embedding a file in the RGB channels of a lossless image, recovering it byte for byte, and measuring exactly which samples changed. It supports optional AES-256-GCM encryption and preserves the alpha channel of RGBA covers.

![An original contour map beside its encoded PNG and a mask highlighting changed pixels in the first rows](docs/demo.png)

The demo embeds 4,096 bytes in a 240 × 160 cover. Of 115,200 RGB samples, 16,428 change by one intensity level. The highlighted pixels cluster at the top because the encoder writes rows in order. Both the image and the measurements can be reproduced locally.

## Run the demo

From the repository root on Linux or macOS, with Python 3.11 or newer, run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install '.[test]'
python examples/demo.py
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`. The demo creates its own cover and payload in a temporary directory, runs the installed CLI, checks the recovered bytes against the input, and prints the SHA-256 digest. Add `--figure comparison.png` to save the three-panel image.

## Use your own files

Choose an RGB or RGBA cover, a file to embed, and new output paths.

```sh
secure-steg inspect cover.png
secure-steg encode cover.png message.txt encoded.png --encrypt
secure-steg detect encoded.png
secure-steg compare cover.png encoded.png --json
secure-steg decode encoded.png recovered.txt --decrypt
```

On Linux or macOS, run `cmp message.txt recovered.txt` to verify the round trip. Identical files produce no output and an exit status of 0.

| Command | Result |
| --- | --- |
| `inspect` | Reports dimensions, channel mode, plaintext and encrypted capacity in bytes, and the size of a detected frame. Supports `--json`. |
| `encode` | Saves a lossless PNG. With `--encrypt`, it prompts for and confirms a password. |
| `detect` | Exits with 0 for a matching Secure-SteG header, 1 for no match, or 2 for command errors. |
| `compare` | Measures changed RGB samples, maximum absolute change, mean squared error, peak signal-to-noise ratio (PSNR), and changed alpha samples. Inputs must match in dimensions and mode. |
| `decode` | Extracts the stored bytes. Use `--decrypt` to authenticate an encrypted payload and recover its plaintext. |

The demo measures **56.59 dB RGB PSNR**. Identical RGB samples give infinite PSNR, represented as `null` in JSON. The capacity report also uses `null` when a cover is too small for the selected frame header. A capacity of zero means an empty file fits.

## What the format protects

The public `STG1` header identifies the format and declares its length. Anyone with the PNG can detect that header and extract the stored bytes. Encryption protects the contents using a scrypt-derived key and AES-GCM authentication. Plaintext frames have no integrity check. Resizing, cropping, or saving as JPEG can destroy the embedded data. See the [byte layout and encryption parameters](docs/algorithm.md).

## Codec benchmark

Median wall-clock time across five encode/decode round trips of a **256 KiB** payload in a **1024 × 1024 RGBA** cover, measured on an Intel Core i5-12450HX with CPython 3.14.10. Each run verifies the recovered bytes. Timing covers the in-memory codec and excludes PNG I/O and encryption.

| Operation | Original per-pixel codec (`ea8ae32`) | NumPy stripe codec |
| --- | ---: | ---: |
| Encode | 466.29 ms | 32.28 ms |
| Decode | 427.67 ms | 16.12 ms |

Run the current benchmark and tests from the repository root.

```sh
python -m benchmarks.codec
python -m pytest -q
```

The compatibility tests compare output pixels against the original bit-by-bit implementation, including full-capacity images and stripe boundaries. See the [architecture](docs/architecture.md) for the data flow.
