# Architecture

The installed `secure-steg` command opens images with Pillow. Encoding checks the cover's capacity before requesting an encryption password, wraps the input in an optional authenticated envelope, then writes a length-prefixed frame to a new PNG. Decoding bounds the declared length against the cover before reading the body. A decryption request authenticates the complete body before the CLI creates the output file.

## Codec

`stego.core.engine` coordinates the STG1 frame. The byte codec in `stego.core.lsb` processes rectangular stripes of RGB samples using NumPy bit packing. Full stripes contain a multiple of eight rows, so the next stripe always starts on a byte boundary, including at odd image widths. The last stripe updates only the channels needed for the remaining bytes. Encoding changes the supplied Pillow image in place.

The original bit-string helpers are available for bit-level callers. Tests build reference frames with those helpers and compare all output channels with the byte codec.

## Inspection and measurement

`stego.analysis.detector` checks the magic value and bounded length. `stego.analysis.report` computes cover capacity and uses per-channel absolute-difference histograms to measure distortion. RGB mean squared error uses all three color channels across all pixels. Alpha changes have their own count. The CLI serves the same measurement values as text and JSON.

## Encryption

`stego.crypto.encryption` handles password derivation, random salt and nonce generation, authenticated encryption, and verification. Both plaintext and encrypted bodies use the same outer STG1 frame. The complete byte layout is in the [format specification](algorithm.md).
