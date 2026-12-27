from collections.abc import Iterable

from ..detection import detect_mime
from ..tools.exceptions import FileTooLargeExc, FileTypeExc


class Rules:
    def __init__(
        self,
        *,
        accept: Iterable[str | frozenset[str]] = (),
        min_bytes: int = 0,
        max_bytes: int | None = None,
    ):
        self.min_bytes = min_bytes
        if min_bytes < 0 or (max_bytes is not None and max_bytes < min_bytes):
            raise ValueError("Invalid file size limits")
        self.max_bytes = max_bytes
        self.accept = frozenset(
            t for group in accept for t in ((group,) if isinstance(group, str) else group)
        )

    def check_size(self, size: int) -> None:
        if self.max_bytes is not None and size > self.max_bytes:
            raise FileTooLargeExc(self.max_bytes)

    def check_type(self, header: bytes) -> str:
        mime = detect_mime(header)
        if self.accept and mime not in self.accept:
            raise FileTypeExc(mime)
        return mime
