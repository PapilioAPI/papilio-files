from pathlib import Path

from .._internal._paths import output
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
        file.writelines(cipher.encrypt(read(source), aad=aad))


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
        file.writelines(cipher.decrypt(read(source), aad=aad))
