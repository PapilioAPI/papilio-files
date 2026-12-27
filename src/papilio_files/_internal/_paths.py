from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile


@contextmanager
def output(target: str | Path, overwrite: bool) -> Generator[Path, None, None]:
    """Publish a completed file on the same filesystem."""
    path = Path(target).absolute()
    with NamedTemporaryFile(dir=path.parent, suffix=path.suffix, delete=False) as file:
        temp = Path(file.name)
    try:
        yield temp
        if overwrite:
            temp.replace(path)
        else:
            path.hardlink_to(temp)
    finally:
        temp.unlink(missing_ok=True)
