from pathlib import Path
from shutil import copyfileobj

from ..diagnostics import translate
from ..paths import output
from ..tools.exceptions import ConversionExc


def convert(
    source: str | Path,
    target: str | Path,
    *,
    encoding: str,
    to: str = "utf-8",
    overwrite: bool = False,
) -> None:
    with (
        output(target, overwrite) as temp,
        translate(ConversionExc, "text", OSError, UnicodeError, LookupError),
    ):
        with (
            Path(source).open(encoding=encoding, newline="") as src,
            temp.open("w", encoding=to, newline="") as dst,
        ):
            copyfileobj(src, dst)
