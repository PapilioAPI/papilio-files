from collections.abc import Generator
from contextlib import contextmanager

from ..tools.exceptions import FilesExc


@contextmanager
def translate(
    error: type[FilesExc], operation: str, *failures: type[Exception]
) -> Generator[None, None, None]:
    try:
        yield
    except failures as exc:
        code = exc.errno if isinstance(exc, OSError) else None
        raise error(operation=operation, native_code=code) from exc
