from mimetypes import guess_all_extensions
from pathlib import Path

HEADER_SIZE = 8192


def detect_mime(header: bytes) -> str:
    import magic

    return magic.from_buffer(header[:HEADER_SIZE], mime=True)


def detect_file(path: str | Path) -> str:
    with Path(path).open("rb") as file:
        header = file.read(HEADER_SIZE)
    return detect_mime(header)


def extensions(mime_type: str) -> tuple[str, ...]:
    suffixes = guess_all_extensions(mime_type, strict=False)
    return tuple(suffixes)


def encoding(header: bytes) -> str:
    import magic

    return magic.Magic(mime_encoding=True).from_buffer(header[:HEADER_SIZE])


def matches(path: str | Path, mime_type: str | None = None) -> bool:
    """Compare a filename extension with an observed MIME type."""
    from mimetypes import guess_type

    name = str(path)
    expected, _ = guess_type(name, strict=False)
    actual = mime_type or detect_file(path)
    return expected == actual or Path(path).suffix.lower() in extensions(actual)
