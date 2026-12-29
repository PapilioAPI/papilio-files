# Papilio Files guide

[Archives and compressed streams](archive.md)

Inspect bytes, enforce file policies and hash or encrypt streams. Pack, verify and extract archives with explicit output limits.

```python
from papilio_files import PDF, FilePolicy

stream = FilePolicy(accept=(PDF,)).open([b"%PDF-1.6\n"])
assert stream.mime_type == PDF
```

## Guides

- [File errors](errors.md)
- [Processing files](processing.md)

## Optional dependencies

- `aio` — `anyio>=4.12,<5` for asynchronous filesystem I/O
- `crypto` — `papilio-security[secretstream]==0.1.0.dev0`, `PyNaCl>=1.6.2,<2`
- `7z` — `py7zr>=1,<2`
- `archive` — `papilio-files[7z]`, `zstandard>=0.23,<1`
- `pdf` — `pypdf[crypto]>=6,<8`
- `all` — `papilio-files[aio,archive,crypto,pdf]`
