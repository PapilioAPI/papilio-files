<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" width="540" alt="Papilio Files">
  </picture>
  <h1>Papilio Files</h1>
  <p dir="ltr">
    <a href="https://github.com/PapilioAPI/papilio-files/blob/main/CHANGELOG.md"><img alt="Repository version 0.1.0" src="https://img.shields.io/badge/version-0.1.0-2458B8"></a>
    <a href="https://pypi.org/project/papilio-files/"><img alt="PyPI" src="https://img.shields.io/pypi/v/papilio-files?color=2458B8"></a>
    <a href="https://t.me/papilio_framework"><img alt="Papilio Telegram channel" src="https://img.shields.io/badge/Telegram-Papilio-26A5E4?logo=telegram&amp;logoColor=white"></a>
    <a href="https://pypi.org/project/papilio-files/"><img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&amp;logoColor=white"></a>
    <a href="https://github.com/PapilioAPI/papilio-files/blob/main/LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-7C3AED"></a>
  </p>
  <p>
    <a href="https://github.com/PapilioAPI/papilio-files/tree/main/docs">Documentation</a> ·
    <a href="https://github.com/PapilioAPI/papilio-files/releases">Releases</a> ·
    <a href="https://github.com/PapilioAPI/papilio-files/blob/main/CHANGELOG.md">Changelog</a> ·
    <a href="https://github.com/PapilioAPI/papilio-files/blob/main/CONTRIBUTING.md">Contributing</a> ·
    <a href="https://github.com/PapilioAPI/papilio-files/issues">Issues</a> ·
    <a href="https://github.com/PapilioAPI/papilio-files/blob/main/README.fa.md">فارسی</a>
  </p>
</div>

Inspect the first bytes of a stream, replay them for the next consumer and enforce size or media limits as data arrives. Hash, encrypt or archive files independently of the storage backend.

## Installation

MIME detection requires libmagic. On Debian or Ubuntu, install `libmagic1`.

```sh
python -m pip install papilio-files
```

## Quickstart

Inspect a stream before consuming it. The first chunk remains available to the reader after MIME detection.

```python
from papilio_files import PDF, FilePolicy

stream = FilePolicy(accept=(PDF,)).open([b"%PDF-1.6\n"])
assert stream.mime_type == PDF
```

## Archives

[ZIP and TAR](https://github.com/PapilioAPI/papilio-files/blob/main/docs/archive.md) work with the base installation. Choose the output path and set the extraction limit in bytes. Install the `archive` extra for 7z and Zstandard.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

from papilio_files.archive import zip

with TemporaryDirectory() as folder:
    root = Path(folder)
    note = root / "note.txt"
    note.write_text("hello", encoding="utf-8")
    bundle = root / "notes.zip"
    zip.pack([note], bundle)
    zip.extract(bundle, "note.txt", root / "copy.txt", max_bytes=1024)
    assert (root / "copy.txt").read_bytes() == note.read_bytes()
```

## Optional features

`aio`, `crypto`, `7z`, `archive`, `pdf`, `all`

```sh
python -m pip install "papilio-files[archive]"
```

## Guides

- [File errors](https://github.com/PapilioAPI/papilio-files/blob/main/docs/errors.md)
- [Processing files](https://github.com/PapilioAPI/papilio-files/blob/main/docs/processing.md)

## Related packages

[`papilio-storage`](https://github.com/PapilioAPI/papilio-storage) · [`papilio-image`](https://github.com/PapilioAPI/papilio-image) · [`papilio-pdf`](https://github.com/PapilioAPI/papilio-pdf) · [All Papilio packages](https://github.com/PapilioAPI/papilio#explore-the-ecosystem)

## License

This project is distributed under the [MIT License](https://github.com/PapilioAPI/papilio-files/blob/main/LICENSE).

---

[Architecture](https://github.com/PapilioAPI/papilio-files/blob/main/ARCHITECTURE.md) · [Contributing](https://github.com/PapilioAPI/papilio-files/blob/main/CONTRIBUTING.md) · [Security](https://github.com/PapilioAPI/papilio-files/blob/main/SECURITY.md)
