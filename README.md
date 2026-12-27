<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/amupouya/papilio-files/main/assets/banner-dark.svg">
    <img src="https://raw.githubusercontent.com/amupouya/papilio-files/main/assets/banner-light.svg" alt="Papilio Files — async file processing and storage" width="100%">
  </picture>
  <h1>Papilio Files</h1>
  <p>Inspect, transform and store files with Python.</p>

  <p>
    <a href="https://pypi.org/project/papilio-files/"><img alt="PyPI" src="https://img.shields.io/pypi/v/papilio-files?color=087F93"></a>
    <a href="https://github.com/amupouya/papilio-files/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/amupouya/papilio-files/actions/workflows/ci.yml/badge.svg?branch=main&amp;event=push"></a>
    <img alt="Python 3.11–3.14" src="https://img.shields.io/badge/Python-3.11%E2%80%933.14-3776AB?logo=python&amp;logoColor=white">
    <a href="https://t.me/papilio_framework"><img alt="Telegram" src="https://img.shields.io/badge/Telegram-Papilio-26A5E4?logo=telegram&amp;logoColor=white"></a>
    <img alt="MIT" src="https://img.shields.io/badge/license-MIT-7C3AED">
  </p>
  <p><a href="https://github.com/amupouya/papilio-files/blob/main/README.md">English</a> · <a href="https://github.com/amupouya/papilio-files/blob/main/README.fa.md">فارسی</a> ·
  <a href="https://github.com/amupouya/papilio-files/blob/main/docs/README.md">Documentation</a> · <a href="https://github.com/amupouya/papilio-files/blob/main/CAPABILITIES.md">Capabilities</a> ·
  <a href="https://github.com/amupouya/papilio-files/blob/main/CHANGELOG.md">Changelog</a> · <a href="https://github.com/amupouya/papilio-files/blob/main/benchmarks/README.md">Benchmarks</a></p>
</div>

## Install from PyPI

Use Python 3.11 through 3.14. Start with the base package.

~~~bash
python -m pip install papilio-files
~~~

Import the package as `papilio_files`. Content-based MIME detection requires
the system library `libmagic` (`libmagic1` on Debian and Ubuntu).

## Your first file

Run this script on a POSIX system. It writes one file in a temporary directory
and prints its first three bytes, `b'pap'`.

~~~python
from tempfile import TemporaryDirectory
from papilio_files.storage.local import LocalStorage

with TemporaryDirectory() as root:
    store = LocalStorage(root)
    store.write("example.txt", [b"papilio"])
    with store.open("example.txt", length=3) as data:
        print(b"".join(data))
~~~

## Choose your capabilities

Use LocalFile and LocalDir for trusted filesystem paths, MemoryStorage for
small data, and S3Storage for buckets. Create each destination independently.
Hashing, type detection and encryption are opt-in.

For example, add just S3 and image conversion to the base installation.

~~~bash
python -m pip install 'papilio-files[s3,image]'
~~~

| Use case | Selectable extras |
|---|---|
| Image editing, large thumbnails, text recognition | `image`, `vips`, `ocr` |
| Transcoding, tracks, loudness and pitch | `audio`, `video`, `sound` |
| Office, PDF editing, rendering and signing | `document`, `pdf-edit`, `render`, `sign` |
| Async local files and S3-compatible buckets | `local-aio`, `s3`, `s3-aio` |
| SFTP, Azure Blob, Google Cloud Storage and WebDAV | `sftp`, `sftp-aio`, `remote` |
| 7z and Zstandard, stream encryption, dependency injection | `archive`, `crypto`, `dishka` |

To install every extra, review the engine licenses and run the following command.

~~~bash
python -m pip install 'papilio-files[all]'
~~~

[Storage](https://github.com/amupouya/papilio-files/blob/main/docs/storage.md) · [Processing](https://github.com/amupouya/papilio-files/blob/main/docs/processing.md) · [Contributing](https://github.com/amupouya/papilio-files/blob/main/CONTRIBUTING.md) · [MIT](https://github.com/amupouya/papilio-files/blob/main/LICENSE)

## Sync and async I/O

Synchronous APIs work without an event loop. Import the same names under
`aio` for async I/O. Local async I/O uses AnyIO worker threads. Media, document,
archive and image processing run synchronously in the caller's process.
The library launches no external commands. Choose your own execution policy.

~~~bash
python -m pip install 'papilio-files[local-aio,s3-aio]'
~~~

~~~python
from papilio_files.storage.local.aio import LocalStorage
from papilio_files.storage.s3.aio import S3Storage


async def backup(root, client, bucket, key):
    local = LocalStorage(root)
    remote = S3Storage(client, bucket)
    await local.copy(key, key, to=remote)
~~~

## Work with individual formats

Install `papilio-files[pdf]` for page operations, `papilio-files[render]` for PDF rasterization, or one
of `papilio-files[docx]`, `papilio-files[xlsx]` and `papilio-files[pptx]` for a single Office format.
`papilio-files[document]` includes PDF and all three Office libraries. See the
[document guide](https://github.com/amupouya/papilio-files/blob/main/docs/documents.md) and [processing examples](https://github.com/amupouya/papilio-files/blob/main/docs/processing.md).

~~~bash
python -m pip install 'papilio-files[pdf]'
~~~

~~~python
from papilio_files.document import pdf


def prepare(source, target):
    pdf.select(source, target, pages=[2, 0])
~~~

The example selects the third page followed by the first. By default an existing
target survives a failed write. A group of output files is published one file at a time.

## Control output quality

~~~bash
python -m pip install 'papilio-files[image,audio,video]'
~~~

~~~python
from papilio_files import image, audio, video

image.resize("photo.png", "photo.webp", width=800, options=image.WebP(quality=80))
video.trim("input.mp4", "clip.mp4", stop=5, options=video.H264(crf=23))
audio.normalize("input.wav", "music.mp3", options=audio.MP3(bitrate=192000))
~~~

See [quality, memory and optional engine licenses](https://github.com/amupouya/papilio-files/blob/main/docs/quality.md) before
choosing extras. Use [storage](https://github.com/amupouya/papilio-files/blob/main/docs/storage.md) for SFTP, Azure Blob, Google
Cloud Storage, WebDAV and resumable transfers. Each client owns its settings.
