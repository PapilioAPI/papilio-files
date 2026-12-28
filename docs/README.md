# Papilio Files guide

Inspect bytes, enforce file policies, replay a bounded prefix and hash or encrypt data while streaming.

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
- `pdf` — `pypdf[crypto]>=6,<8`
- `all` — `papilio-files[7z,aio,crypto,pdf]`
