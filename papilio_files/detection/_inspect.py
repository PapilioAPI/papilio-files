from pathlib import Path
from zipfile import ZipFile, is_zipfile

from ._mime import detect_file


def encrypted(path: str | Path) -> bool | None:
    """Return None when encryption is unknown for this container."""
    if is_zipfile(path):
        with ZipFile(path) as archive:
            return any(item.flag_bits & 1 for item in archive.infolist())
    mime = detect_file(path)
    if mime == "application/pdf":
        from pypdf import PdfReader
        from pypdf.errors import PyPdfError

        from ..diagnostics import translate
        from ..tools.exceptions import MetadataExc

        with translate(MetadataExc, "pdf", PyPdfError, OSError), Path(path).open("rb") as src:
            return PdfReader(src).is_encrypted
    if mime == "application/x-7z-compressed":
        from py7zr import SevenZipFile

        with SevenZipFile(path) as archive:
            return archive.needs_password()
    return None


def signatures(path: str | Path) -> tuple[str, ...]:
    """Report the leading MIME signature and any independently readable ZIP directory."""
    mime = detect_file(path)
    if is_zipfile(path) and mime != "application/zip":
        with ZipFile(path) as archive:
            if "[Content_Types].xml" in archive.namelist() and mime.startswith(
                "application/vnd.openxmlformats-"
            ):
                return (mime,)
        return mime, "application/zip"
    return (mime,)
