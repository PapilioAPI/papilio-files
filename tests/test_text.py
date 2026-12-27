from papilio_files import text


def test_split_and_merge(tmp_path):
    src = tmp_path / "src.txt"
    src.write_bytes(b"one\r\ntwo\nthree")
    parts = text.split(src, tmp_path, every=2)
    assert len(parts) == 2
    text.merge(parts, tmp_path / "result")
    assert (tmp_path / "result").read_bytes() == src.read_bytes()


def test_replace(tmp_path):
    src = tmp_path / "source"
    src.write_text("one\nOne\n")
    assert len(list(text.search(src, "one", ignore_case=True))) == 2
    assert text.replace(src, tmp_path / "changed", "one", "two") == 1
    assert (tmp_path / "changed").read_text() == "two\nOne\n"
