# Architecture

- `src.stego.cli` reads and writes files, handles password prompts, and saves encoded images as PNG.
- `src.stego.core.engine` coordinates payload framing and RGB least-significant-bit storage. Encoding changes the supplied image in place.
- `src.stego.core.payload` builds and validates the shared binary frame.
- `src.stego.crypto.encryption` provides the optional authenticated envelope used by the CLI.
- `src.stego.analysis.detector` checks the frame header and declared capacity without extracting the payload.
