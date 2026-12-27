from collections.abc import Generator, Iterable
from pathlib import Path


def segments(
    directory: str | Path, suffix: str, cuts: Iterable[float], overwrite: bool
) -> Generator[tuple[Path, float, float | None], None, None]:
    timestamps = [0.0, *cuts]
    if any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("Expected increasing positive cut points")
    paths = [Path(directory) / f"{n}{suffix}" for n in range(1, len(timestamps) + 1)]
    if not overwrite and any(path.exists() or path.is_symlink() for path in paths):
        raise FileExistsError("Segment already exists")
    for i, start in enumerate(timestamps):
        yield paths[i], start, timestamps[i + 1] if i + 1 < len(timestamps) else None
