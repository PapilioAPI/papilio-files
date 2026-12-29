<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" width="1120" alt="Papilio Files">
  </picture>
  <h1>Papilio Files</h1>
</div>

[فارسی](README.fa.md) · [Guides](docs/README.md) · [Architecture](ARCHITECTURE.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE)

Inspect the first bytes of a stream, replay them for the next consumer and enforce size or media limits as data arrives. Hash, encrypt or archive files independently of the storage backend.

## Install from a checkout

Python >=3.11 · Run from the repository root in a virtual environment.

MIME detection requires libmagic. On Debian or Ubuntu, install `libmagic1`.

```sh
python -m pip install .
```

## Example

```python
from papilio_files import PDF, FilePolicy

stream = FilePolicy(accept=(PDF,)).open([b"%PDF-1.6\n"])
assert stream.mime_type == PDF
```

## Archives

[ZIP and TAR](docs/archive.md) work with the base installation. Choose the output path and set the extraction limit in bytes. Install the `archive` extra for 7z and Zstandard.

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

Example installation

```sh
python -m pip install ".[archive]"
```

## Related packages

[`papilio-storage`](https://github.com/PapilioAPI/papilio-storage) · [`papilio-image`](https://github.com/PapilioAPI/papilio-image) · [`papilio-pdf`](https://github.com/PapilioAPI/papilio-pdf) · [All Papilio packages](https://github.com/PapilioAPI/papilio#explore-the-ecosystem)

[Usage and configuration](docs/README.md) · [GitHub Issues](https://github.com/PapilioAPI/papilio-files/issues)
