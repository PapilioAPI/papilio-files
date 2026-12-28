import os

import pytest

from papilio_files.convertor import text


def test_text(tmp_path):
    src = tmp_path / "source"
    src.write_bytes("درود".encode("utf-16"))
    text.convert(src, tmp_path / "copy", encoding="utf-16")
    assert (tmp_path / "copy").read_text() == "درود"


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
