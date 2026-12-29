import pytest

from papilio_files.archive import compression
from papilio_files.tools.exceptions import FileTooLargeExc


@pytest.mark.parametrize("ext", [".gz", ".bz2", ".xz", ".zst"])
def test_compressed_stream(tmp_path, ext):
    if ext == ".zst":
        pytest.importorskip("zstandard")
    source = tmp_path / "source"
    source.write_bytes(b"data" * 4096)
    packed = tmp_path / ("source" + ext)
    output = tmp_path / "content"
    compression.compress(source, packed)
    with pytest.raises(FileTooLargeExc):
        compression.decompress(packed, output, max_bytes=5)
    assert not output.exists()
    compression.decompress(packed, output, max_bytes=16384)
    assert output.read_bytes() == source.read_bytes()


def test_seven(tmp_path):
    pytest.importorskip("py7zr")
    from papilio_files.archive import seven

    source = tmp_path / "source"
    source.write_bytes(b"payload")
    packed = tmp_path / "file.7z"
    seven.pack([source], packed)
    assert seven.members(packed) == ["source"]
    dest = tmp_path / "result"
    with pytest.raises(FileTooLargeExc):
        seven.extract(packed, "source", dest, max_bytes=1)
    assert not dest.exists()
    seven.extract(packed, "source", dest, max_bytes=7)
    assert dest.read_bytes() == b"payload"


def test_password(tmp_path):
    pytest.importorskip("py7zr")
    from papilio_files.archive import seven
    from papilio_files.tools.exceptions import ArchiveExc

    src = tmp_path / "secret"
    src.write_bytes(b"data")
    dest = tmp_path / "encrypted.7z"
    seven.pack([src], dest, password="password")
    with pytest.raises(ArchiveExc):
        seven.members(dest)
    seven.extract(dest, "secret", tmp_path / "out", max_bytes=4, password="password")
    assert (tmp_path / "out").read_bytes() == b"data"


def test_zip_verify(tmp_path):
    from papilio_files.archive import zip
    from papilio_files.tools.exceptions import FilePropertyExc

    src = tmp_path / "data"
    src.write_bytes(b"123")
    dest = tmp_path / "file.zip"
    zip.pack([src], dest)
    zip.verify(dest, max_bytes=3, max_files=1)
    with pytest.raises(FilePropertyExc):
        zip.verify(dest, max_bytes=3, max_files=0)


def test_archive_conversion(tmp_path):
    from papilio_files.archive import conversion as archive
    from papilio_files.archive import zip

    src = tmp_path / "a.txt"
    src.write_bytes(b"hello")
    zip.pack([src], tmp_path / "a.zip")
    archive.to_tar(tmp_path / "a.zip", tmp_path / "a.tar.gz", max_bytes=5, max_files=1)
    archive.to_zip(tmp_path / "a.tar.gz", tmp_path / "b.zip", max_bytes=5, max_files=1)
    zip.extract(tmp_path / "b.zip", "a.txt", tmp_path / "out", max_bytes=5)
    assert (tmp_path / "out").read_bytes() == b"hello"
