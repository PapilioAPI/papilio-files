<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" width="540" alt="Papilio Files">
  </picture>
  <h1>Papilio Files</h1>
</div>

[فارسی](README.fa.md) · [Guides](docs/README.md) · [Architecture](ARCHITECTURE.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE)

Inspect bytes, enforce file policies, replay a bounded prefix and hash or encrypt data while streaming.

Inspect and replay the initial bytes of a stream. File policies restrict media types and size when the application requests those limits.

## Install from source

Development build • Python >=3.11. Run in a virtual environment from the repository root.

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

## Optional features

`aio`, `crypto`, `7z`, `pdf`, `all`

Example installation

```sh
python -m pip install ".[aio]"
```

[Usage and configuration](docs/README.md) · [GitHub Issues](https://github.com/PapilioAPI/papilio-files/issues)
