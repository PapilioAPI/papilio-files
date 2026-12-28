import hashlib

import pytest

from papilio_files.crypto.aio import digests, verify
from papilio_files.detection import detect_file, extensions
from papilio_files.streams.aio import blocks, progress
from papilio_files.tools.exceptions import ChecksumExc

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
