import pytest

from papilio_files.archive import tar, zip
from papilio_files.tools.exceptions import FileTooLargeExc


@pytest.mark.parametrize("module,ext", [(zip, ".zip"), (tar, ".tar.gz"), (tar, ".tar.xz")])
def test_archive(module, ext, tmp_path):
    src = tmp_path / "src"
    src.write_bytes(b"abc")
    target = tmp_path / "output"
    archive = tmp_path / ("archive" + ext)
    module.pack([src], archive)
    assert module.members(archive) == ["src"]
    with pytest.raises(FileTooLargeExc):
        module.extract(archive, "src", target, max_bytes=2)
    assert not target.exists()
    module.extract(archive, "src", target, max_bytes=3)
    assert target.read_bytes() == b"abc"
