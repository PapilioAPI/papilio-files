from pathlib import Path

from ..paths import output
from ._cipher import StreamCipher


def encrypt(
    source: str | Path,
    target: str | Path,
    key: bytes,
    *,
    aad: bytes | None = None,
    overwrite: bool = False,
) -> None:
    from ..streams import read

    cipher = StreamCipher(key)
    with output(target, overwrite) as temp, temp.open("wb") as file:
        chunks = read(source)
        output_chunks = cipher.encrypt(chunks, aad=aad)
        file.writelines(output_chunks)


def decrypt(
    source: str | Path,
    target: str | Path,
    key: bytes,
    *,
    aad: bytes | None = None,
    overwrite: bool = False,
) -> None:
    from ..streams import read

    cipher = StreamCipher(key)
    with output(target, overwrite) as temp, temp.open("wb") as file:
        chunks = read(source)
        output_chunks = cipher.decrypt(chunks, aad=aad)
        file.writelines(output_chunks)
