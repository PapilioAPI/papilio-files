
import pytest

from papilio_files.convertor import text
from papilio_files.tools.exceptions import ConversionExc


def test_text(tmp_path):
    src = tmp_path / "a.txt"
    dest = tmp_path / "b.txt"
    src.write_bytes("سلام".encode("utf-16"))
    text.convert(src, dest, encoding="utf-16")
    assert dest.read_bytes() == "سلام".encode()
    with pytest.raises(ConversionExc):
        text.convert(src, dest, encoding="ascii", overwrite=True)
    assert dest.read_bytes() == "سلام".encode()
