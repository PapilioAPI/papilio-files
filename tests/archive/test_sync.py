import pytest

from papilio_files import read
from papilio_files.archive import tar, zip
from papilio_files.crypto import digests, verify


@pytest.mark.parametrize("module,ext", [(zip, ".zip"), (tar, ".tar.gz")])
def test_archive(tmp_path, module, ext):
    file = tmp_path / "x"
    file.write_bytes(b"abc")
    target = tmp_path / ("archive" + ext)
    module.pack([file], target)
    assert module.members(target) == ["x"]
    module.extract(target, "x", tmp_path / "y", max_bytes=3)
    digest = digests(read(file))
    verify(read(tmp_path / "y"), digest["sha256"])
