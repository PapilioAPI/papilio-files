import asyncio
from collections.abc import AsyncGenerator
from hashlib import sha256

import pytest

from papilio_files import (
    PDF,
    Image,
    Video,
)
from papilio_files.crypto.aio import StreamHash
from papilio_files.streams.aio import FileStream
from papilio_files.tools.exceptions import FileTooLargeExc, FileTypeExc
from papilio_files.validation.aio import FilePolicy


async def chunks(*parts: bytes) -> AsyncGenerator[bytes, None]:
    for part in parts:
        yield part


def test_limit_during_read() -> None:
    async def check() -> None:
        checked = await FilePolicy(max_bytes=3).open(chunks(b"abc", b"d"))
        stream = StreamHash(checked)
        with pytest.raises(FileTooLargeExc):
            async for _ in stream:
                pass
        assert stream.hexdigest() == sha256(b"abc").hexdigest()

    asyncio.run(check())


def test_detection_and_replay(monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("magic")

    async def check() -> None:
        body = b"%PDF-1.7\n" + b"x" * 32768
        policy = FilePolicy(accept=(PDF, Image, Video), max_bytes=len(body))
        checked = await policy.open(chunks(body[:2], b"", body[2:], b""))
        assert checked.mime_type == PDF
        monkeypatch.setattr("papilio_files.streams.aio._file.detect_mime", None)
        stream = FileStream(checked)
        assert b"".join([part async for part in stream]) == body
        assert stream.size == len(body)
        assert stream.hexdigest() == sha256(body).hexdigest()

    asyncio.run(check())


def test_rejected_type() -> None:
    pytest.importorskip("magic")
    with pytest.raises(FileTypeExc):
        asyncio.run(FilePolicy(accept=(Image, Video)).open(chunks(b"fake")))


def test_peek_empty_and_partial():
    from papilio_files.streams import peek, take

    head, rest = peek([b"", b"ab", b"cdef", b"g"], 4)
    assert head == b"abcd"
    assert b"".join(take(rest, 4, offset=1)) == b"bcde"


@pytest.mark.anyio
async def test_peek_aio(source):
    from papilio_files.streams.aio import peek, take

    head, rest = await peek(source(b"ab", b"cdef", b"g"), 4)
    assert head == b"abcd"
    assert [chunk async for chunk in take(rest, 4, offset=1)] == [b"bcd", b"e"]


def test_broadcast():
    from papilio_files.streams import broadcast

    left, right = bytearray(), bytearray()
    assert broadcast([b"a", b"b"], left.extend, right.extend) == 2
    assert left == right == b"ab"


def test_small_file():
    from papilio_files.tools.exceptions import FileTooSmallExc
    from papilio_files.validation import FilePolicy

    with pytest.raises(FileTooSmallExc):
        list(FilePolicy(min_bytes=2).open([b"a"]))


def test_crypto_file(tmp_path):
    from papilio_files.crypto import decrypt, encrypt
    from papilio_files.tools.exceptions import EncryptionExc

    pytest.importorskip("papilio_security")
    src = tmp_path / "plain"
    src.write_bytes(b"abc" * 100000)
    dest = tmp_path / "out"
    encoded = tmp_path / "encrypted"
    encrypt(src, encoded, b"x" * 32)
    with pytest.raises(EncryptionExc):
        decrypt(encoded, dest, b"y" * 32)
    assert not dest.exists()
    decrypt(encoded, dest, b"x" * 32)
    assert dest.read_bytes() == src.read_bytes()


def test_spool():
    from papilio_files.streams import reader, spool

    with spool([b"abc", b"de"], memory=3) as file:
        assert file.read() == b"abcde"
        file.seek(0)
        assert list(reader(file, size=3)) == [b"abc", b"de"]
    assert file.closed


@pytest.mark.anyio
async def test_async_spool(source):
    from papilio_files.streams.aio import reader, spool

    async with spool(source(b"abc", b"de"), memory=3) as file:
        assert await file.read() == b"abcde"
        await file.seek(0)
        assert [x async for x in reader(file, size=3)] == [b"abc", b"de"]
