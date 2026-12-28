import hashlib
from collections.abc import Iterable

from papilio_files.tools.exceptions import ChecksumExc


def digests(source: Iterable[bytes], *algorithms: str) -> dict[str, str]:
    hashes = {name: hashlib.new(name) for name in algorithms or ("sha256",)}
    if any(not item.digest_size for item in hashes.values()):
        raise ValueError("Expected fixed-length digest")
    for data in source:
        for item in hashes.values():
            item.update(data)
    return {name: item.hexdigest() for name, item in hashes.items()}


def verify(source: Iterable[bytes], expected: str, *, algorithm: str = "sha256") -> None:
    actual = digests(source, algorithm)
    if actual[algorithm] != expected.lower():
        raise ChecksumExc(operation=algorithm)
