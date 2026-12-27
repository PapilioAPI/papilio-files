import os
import wave

import pytest

from papilio_files import PDF, FilePolicy, metadata, read
from papilio_files.archive import tar, zip
from papilio_files.convertor import text
from papilio_files.crypto import digests, verify
from papilio_files.detection import detect_file
from papilio_files.storage.local import LocalFile, LocalStorage
from papilio_files.storage.memory import MemoryStorage


def test_local_and_memory(tmp_path):
    store = LocalStorage(tmp_path)
    memory = MemoryStorage()
    stream = FilePolicy(accept=(PDF,)).open([b"%PD", b"F-1.6\n"])
    store.write("docs/file", stream, parents=True)
    assert detect_file(tmp_path / "docs/file") == PDF
    store.copy("docs/file", "other", to=memory)
    with memory.open("other", length=4) as data:
        assert b"".join(data) == b"%PDF"
    assert store.delete_many(["docs/file"]) == {}


@pytest.mark.parametrize("module,ext", [(zip, ".zip"), (tar, ".tar.gz")])
def test_archive(tmp_path, module, ext):
    file = LocalFile(tmp_path / "x")
    file.write(b"abc")
    target = tmp_path / ("archive" + ext)
    module.pack([file.path], target)
    assert module.members(target) == ["x"]
    module.extract(target, "x", tmp_path / "y", max_bytes=3)
    digest = digests(read(file.path))
    verify(read(tmp_path / "y"), digest["sha256"])


def test_text(tmp_path):
    src = tmp_path / "source"
    src.write_bytes("درود".encode("utf-16"))
    text.convert(src, tmp_path / "copy", encoding="utf-16")
    assert (tmp_path / "copy").read_text() == "درود"


def test_media_without_path(tmp_path, monkeypatch):
    pytest.importorskip("av")
    from papilio_files.convertor import media

    monkeypatch.setenv("PATH", "")
    with wave.open(str(tmp_path / "sample.wav"), "wb") as file:
        file.setparams((1, 2, 16000, 16000, "NONE", ""))
        file.writeframes(bytes(32000))
    media.convert(tmp_path / "sample.wav", tmp_path / "sample.mp3")
    result = metadata.media(tmp_path / "sample.mp3")
    assert result["streams"][0].get("channels") == 1


@pytest.mark.anyio
async def test_cipher_modes(source):
    pytest.importorskip("nacl")
    from papilio_files.crypto import StreamCipher
    from papilio_files.crypto.aio import StreamCipher as AsyncCipher

    key = os.urandom(32)
    async_cipher = AsyncCipher(key)
    cipher = StreamCipher(key)
    data = os.urandom(262145)
    encrypted = list(cipher.encrypt([data]))
    assert b"".join([part async for part in async_cipher.decrypt(source(*encrypted))]) == data
    chunks = [part async for part in async_cipher.encrypt(source(data))]
    assert b"".join(cipher.decrypt(chunks)) == data


def test_bulk_paths(tmp_path):
    from papilio_files.storage.local import copy_many, delete_many, move_many, stat_many

    src = tmp_path / "a"
    dst = tmp_path / "b"
    other = tmp_path / "c"
    LocalFile(src).write_text("متن")
    assert not copy_many({src: dst})
    assert not move_many({dst: other})
    assert LocalFile(other).read_text() == "متن"
    assert stat_many([src])[src] == src.stat()
    assert not delete_many([src, other])
