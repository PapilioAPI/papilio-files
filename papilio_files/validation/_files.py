from pathlib import Path

from ..tools.exceptions import FilePropertyExc


def extension(path: str | Path, allowed: tuple[str, ...], *, verify: bool = False) -> None:
    from ..detection import matches

    suffix = Path(path).suffix.lower()
    if suffix not in allowed or (verify and not matches(path)):
        expected = ",".join(allowed)
        raise FilePropertyExc("extension", suffix, expected)
