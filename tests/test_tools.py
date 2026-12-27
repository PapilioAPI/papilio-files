import hashlib
import os

import pytest

from papilio_files.archive import tar, zip
from papilio_files.crypto.aio import digests, verify
from papilio_files.detection import detect_file, extensions
from papilio_files.streams.aio import FileStream, blocks, progress, read
from papilio_files.tools.exceptions import ChecksumExc, EncryptionExc, FileTooLargeExc

pytestmark = pytest.mark.anyio


async def test_mime(tmp_path):
    path = tmp_path / "wrong.jpg"
    path.write_bytes(b"%PDF-1.6\n")
    assert detect_file(path) == "application/pdf"
    assert ".pdf" in extensions("application/pdf")


async def test_multi_digest(source):
    dig = await digests(source(b"a", b"bc"), "sha256", "sha512")
    assert dig["sha512"] == hashlib.sha512(b"abc").hexdigest()
    with pytest.raises(ChecksumExc):
        await verify(source(b"changed"), dig["sha256"])


async def test_buffer(source):
    calls = []

    async def record(size):
        calls.append(size)

    data = blocks(source(b"a", b"bcdefg"), 3)
    assert [part async for part in progress(data, record)] == [b"abc", b"def", b"g"]
    assert calls == [3, 6, 7]


@pytest.mark.parametrize("module,ext", [(zip, ".zip"), (tar, ".tar.gz"), (tar, ".tar.xz")])
async def test_archive(module, ext, tmp_path):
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


@pytest.mark.parametrize("size", [0, 1, 262144, 524315])
async def test_encrypted_stream(size, tmp_path, source):
    pytest.importorskip("nacl")
    from papilio_files.crypto.aio import StreamCipher
    from papilio_files.storage.local.aio import LocalStorage

    cipher = StreamCipher(os.urandom(32))
    data = os.urandom(size)
    store = LocalStorage(tmp_path)
    plain = FileStream(source(data))
    await store.write("encrypted", cipher.encrypt(plain, aad=b"payload"))
    assert plain.hexdigest() == hashlib.sha256(data).hexdigest()
    encrypted = blocks(read(tmp_path / "encrypted"), 127)
    stream = cipher.decrypt(encrypted, aad=b"payload")
    assert b"".join([part async for part in stream]) == data
    with pytest.raises(EncryptionExc):
        await store.write("invalid", cipher.decrypt(read(tmp_path / "encrypted"), aad=b"other"))
    assert not await store.exists("invalid")


async def test_dishka():
    pytest.importorskip("dishka")
    from dishka import make_async_container

    from papilio_files.storage.aio import Storage
    from papilio_files.storage.aio.dishka import StorageProvider
    from papilio_files.storage.memory.aio import MemoryStorage

    a, b = MemoryStorage(), MemoryStorage()
    container = make_async_container(
        StorageProvider(a, component="a"), StorageProvider(b, component="b")
    )
    async with container:
        assert await container.get(Storage, component="a") is a
        assert await container.get(Storage, component="b") is b
