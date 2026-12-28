from collections.abc import Generator, Iterable

from papilio_files.tools.exceptions import EncryptionExc


class StreamCipher:
    frame_size = 256 * 1024

    def __init__(self, key: bytes):
        self._key = key

    def encrypt(
        self, source: Iterable[bytes], *, aad: bytes | None = None
    ) -> Generator[bytes, None, None]:
        from papilio_security.crypto.stream import StreamWriter

        from papilio_files.streams import blocks

        writer = StreamWriter(self._key, aad=aad)
        yield writer.header
        for part in blocks(source, self.frame_size):
            if len(part) < self.frame_size:
                yield writer.finish(part)
                return
            yield writer.push(part)
        yield writer.finish()

    def decrypt(
        self, source: Iterable[bytes], *, aad: bytes | None = None
    ) -> Generator[bytes, None, None]:
        from nacl.bindings import crypto_secretstream_xchacha20poly1305_ABYTES as overhead
        from nacl.bindings import crypto_secretstream_xchacha20poly1305_HEADERBYTES as header_size
        from papilio_security.crypto.stream import CryptoError, StreamReader

        from papilio_files.streams import blocks

        incoming = iter(source)
        header = bytearray()
        for part in incoming:
            needed = header_size - len(header)
            header.extend(part[:needed])
            if len(header) == header_size:
                break
        else:
            raise EncryptionExc(operation="header")

        def payload() -> Generator[bytes, None, None]:
            yield part[needed:]
            for data in incoming:
                yield data

        try:
            prefix = bytes(header)
            reader = StreamReader(self._key, prefix, aad=aad)
            ciphertext = payload()
            for frame in blocks(ciphertext, self.frame_size + overhead):
                if len(frame) < overhead:
                    raise EncryptionExc(operation="frame")
                plain = reader.pull(frame)
                if plain:
                    yield plain
            reader.finish()
        except CryptoError as exc:
            raise EncryptionExc(operation="decrypt") from exc
