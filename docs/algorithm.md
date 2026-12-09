# Payload format

Secure-SteG visits pixels in row-major order and uses the least significant bit of each red, green, and blue channel in that order. Alpha is preserved. Bytes are embedded most significant bit first.

The byte stream starts with the four ASCII bytes `STG1` and a four-byte unsigned big-endian payload length. The payload follows immediately. For a cover of width W and height H, the maximum plaintext payload size without encryption is `floor(W * H * 3 / 8) - 8` bytes. A negative result means the header itself cannot fit.

Encrypted payloads start with `ENC1`, a 16-byte random salt, and a 12-byte random nonce. The remainder is AES-256-GCM ciphertext followed by its 16-byte authentication tag. The envelope header is authenticated as associated data. The key is derived from the UTF-8 password using scrypt with N = 131072, r = 8, and p = 1. Encryption adds 48 bytes to the embedded payload. The outer `STG1` header remains visible to detection.
