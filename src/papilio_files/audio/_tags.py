from pathlib import Path
from shutil import copyfile

from .._internal._diagnostics import translate
from .._internal._paths import output
from ..tools.exceptions import ConversionExc, MetadataExc


def tag_mp3(
    source: str | Path,
    target: str | Path,
    *,
    title: str | None = None,
    artist: str | None = None,
    album: str | None = None,
    art: tuple[str, bytes] | None = None,
    overwrite: bool = False,
) -> None:
    from mutagen import MutagenError
    from mutagen.id3 import APIC, TALB, TIT2, TPE1
    from mutagen.mp3 import MP3

    with output(target, overwrite) as temp, translate(ConversionExc, "id3", OSError, MutagenError):
        copyfile(source, temp)
        file = MP3(temp)
        if file.tags is None:
            file.add_tags()
        tags = file.tags
        if tags is None:
            raise ConversionExc(operation="id3")
        for field, value in ((TIT2, title), (TPE1, artist), (TALB, album)):
            if value is not None:
                tags.add(field(encoding=3, text=[value]))
        if art is not None:
            mime, data = art
            tags.add(APIC(encoding=3, mime=mime, type=3, data=data))
        file.save()


def cover(source: str | Path) -> tuple[str, bytes] | None:
    from mutagen import MutagenError
    from mutagen.mp3 import MP3

    with translate(MetadataExc, "id3", OSError, MutagenError):
        tags = MP3(source).tags
    if tags:
        for pic in tags.getall("APIC"):
            if pic.type == 3:
                return pic.mime, pic.data
    return None
