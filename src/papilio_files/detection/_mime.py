from mimetypes import guess_all_extensions
from pathlib import Path

HEADER_SIZE = 8192


def detect_mime(header: bytes) -> str:
    import magic

    return magic.from_buffer(header[:HEADER_SIZE], mime=True)


def detect_file(path: str | Path) -> str:
    with Path(path).open("rb") as file:
        return detect_mime(file.read(HEADER_SIZE))


def extensions(mime_type: str) -> tuple[str, ...]:
    return tuple(guess_all_extensions(mime_type, strict=False))


def encoding(header: bytes) -> str:
    import magic

    return magic.Magic(mime_encoding=True).from_buffer(header[:HEADER_SIZE])


def matches(path: str | Path, mime_type: str | None = None) -> bool:
    """Compare a filename extension with an observed MIME type."""
    from mimetypes import guess_type

    expected, _ = guess_type(str(path), strict=False)
    actual = mime_type or detect_file(path)
    return expected == actual or Path(path).suffix.lower() in extensions(actual)
