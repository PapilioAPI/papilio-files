<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/amupouya/papilio-files/main/assets/banner-dark.svg">
    <img src="https://raw.githubusercontent.com/amupouya/papilio-files/main/assets/banner-light.svg" width="540" alt="Papilio Files">
  </picture>
  <h1>Papilio Files</h1>
  <p>Typed Python tools for byte streams, file conversion, and local and cloud storage.</p>
  <p>Optional integrations include <a href="https://pillow.readthedocs.io/">Pillow</a> for images, <a href="https://pyav.org/">PyAV</a> for media, and <a href="https://dishka.readthedocs.io/">Dishka</a> for dependency injection.</p>
  <p>
    <a href="https://github.com/amupouya/papilio-files/blob/main/CHANGELOG.md"><img alt="Repository version 0.1.0" src="https://img.shields.io/badge/version-0.1.0-087F93"></a>
    <a href="https://pypi.org/project/papilio-files/"><img alt="Published version on PyPI" src="https://img.shields.io/pypi/v/papilio-files?color=087F93"></a>
    <a href="https://github.com/amupouya/papilio-files/actions/workflows/ci.yml"><img alt="CI status on main" src="https://github.com/amupouya/papilio-files/actions/workflows/ci.yml/badge.svg?branch=main&amp;event=push"></a>
    <a href="https://t.me/papilio_framework"><img alt="Papilio Telegram channel" src="https://img.shields.io/badge/Telegram-Papilio-26A5E4?logo=telegram&amp;logoColor=white"></a>
    <a href="https://pypi.org/project/papilio-files/"><img alt="Python 3.11–3.14" src="https://img.shields.io/badge/Python-3.11%E2%80%933.14-3776AB?logo=python&amp;logoColor=white"></a>
    <a href="https://github.com/amupouya/papilio-files/blob/main/LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-7C3AED"></a>
  </p>
  <p>
    <a href="https://github.com/amupouya/papilio-files/blob/main/docs/README.md">Documentation</a> ·
    <a href="https://github.com/amupouya/papilio-files/releases">Releases</a> ·
    <a href="https://github.com/amupouya/papilio-files/blob/main/CHANGELOG.md">Changelog</a> ·
    <a href="https://github.com/amupouya/papilio-files/blob/main/README.fa.md">فارسی</a>
  </p>
</div>

Validate incoming chunks and compute a digest as you store a file.
Each destination uses its own client and configuration.

## What you can build

| Tool | What you can do |
| --- | --- |
| [**Streams**][processing] | Read chunks, replay buffered input, limit upload size, hash and encrypt data. |
| [**Storage**][storage] | Transfer files across disk, memory, S3, SFTP, Azure Blob, GCS and WebDAV. |
| [**Images**][quality] | Resize photos, generate thumbnails, recognize text and fit a byte budget. |
| [**Audio and video**][quality] | Trim clips, mix audio, select tracks, transcode and package HLS or DASH. |
| [**Documents**][documents] | Edit and sign PDFs and work with Word, Excel, PowerPoint and CSV. |
| [**Archives**][processing] | Create archives and extract members with a limit on expanded bytes. |

## Installation from PyPI

The base package supports Python 3.11 through 3.14.

```sh
python -m pip install papilio-files
```

For content-based MIME detection, install the system library `libmagic`
(`libmagic1` on Debian and Ubuntu).

## Write and read your first file

On a POSIX system, save this as `example.py` and run `python example.py`.
It prints the first three bytes, `b'pap'`. The temporary directory and file
are removed when the block exits.

```python
from tempfile import TemporaryDirectory
from papilio_files.storage.local import LocalStorage

with TemporaryDirectory() as root:
    store = LocalStorage(root)
    store.write("example.txt", [b"papilio"])
    with store.open("example.txt", length=3) as data:
        print(b"".join(data))
```

## Choose your extras

Pick one of these examples for images and S3, asynchronous local and S3 I/O,
document processing, or all optional integrations.

```sh
python -m pip install 'papilio-files[image,s3]'
python -m pip install 'papilio-files[local-aio,s3-aio]'
python -m pip install 'papilio-files[document]'
python -m pip install 'papilio-files[all]'
```

For asynchronous I/O, import from the capability’s `aio` package.
For example, use `LocalStorage` from `papilio_files.storage.local.aio`.
Media processing runs in the caller’s process.

[All extras][capabilities] · [Processing examples][processing] · [Benchmarks][benchmarks]

## License

Papilio Files is distributed under the [MIT License][license].
Review [optional engine licenses][engines] before distribution.

[Changelog][changelog] · [Contributing][contributing] · [Report an issue][issues]

[storage]: https://github.com/amupouya/papilio-files/blob/main/docs/storage.md
[processing]: https://github.com/amupouya/papilio-files/blob/main/docs/processing.md
[quality]: https://github.com/amupouya/papilio-files/blob/main/docs/quality.md
[documents]: https://github.com/amupouya/papilio-files/blob/main/docs/documents.md
[engines]: https://github.com/amupouya/papilio-files/blob/main/docs/quality.md#optional-engine-licenses
[capabilities]: https://github.com/amupouya/papilio-files/blob/main/CAPABILITIES.md
[benchmarks]: https://github.com/amupouya/papilio-files/blob/main/benchmarks/README.md
[changelog]: https://github.com/amupouya/papilio-files/blob/main/CHANGELOG.md
[contributing]: https://github.com/amupouya/papilio-files/blob/main/CONTRIBUTING.md
[license]: https://github.com/amupouya/papilio-files/blob/main/LICENSE
[issues]: https://github.com/amupouya/papilio-files/issues
