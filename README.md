<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" alt="Papilio Files — async file processing and storage" width="100%">
  </picture>
  <h1>Papilio Files</h1>
  <p>Inspect, transform and store files with Python.</p>

  <p>
    <img alt="Package version" src="https://img.shields.io/badge/version-0.1.0-087F93">
    <img alt="Python 3.11–3.14" src="https://img.shields.io/badge/Python-3.11%E2%80%933.14-3776AB?logo=python&amp;logoColor=white">
    <a href="https://t.me/papilio_framework"><img alt="Telegram" src="https://img.shields.io/badge/Telegram-Papilio-26A5E4?logo=telegram&amp;logoColor=white"></a>
    <img alt="MIT" src="https://img.shields.io/badge/license-MIT-7C3AED">
  </p>
  <p><a href="README.md">English</a> · <a href="README.fa.md">فارسی</a> ·
  <a href="docs/README.md">Documentation</a> · <a href="CAPABILITIES.md">Capabilities</a> ·
  <a href="CHANGELOG.md">Changelog</a> · <a href="benchmarks/README.md">Benchmarks</a></p>
</div>

## Install from a checkout

Install system libmagic for MIME detection. Choose the base package or all extras.

~~~bash
python -m pip install .
python -m pip install '.[all]'
~~~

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
python -m pip install '.[s3,image]'
~~~

[Storage](docs/storage.md) · [Processing](docs/processing.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)


## Sync / aio

Synchronous APIs work without an event loop. Import the same names under
`aio` for async I/O. Local async I/O uses AnyIO worker threads. Media, document,
archive and image processing run synchronously in the caller's process.
The library launches no external commands. Choose your own execution policy.

~~~bash
python -m pip install '.[local-aio,s3-aio]'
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

Install `.[pdf]` for page operations, `.[render]` for PDF rasterization, or one
of `.[docx]`, `.[xlsx]` and `.[pptx]` for a single Office format.
`.[document]` includes PDF and all three Office libraries. See the
[document guide](docs/documents.md) and [processing examples](docs/processing.md).

~~~python
from papilio_files.document import pdf


def prepare(source, target):
    pdf.select(source, target, pages=[2, 0])
~~~

The example selects the third page followed by the first. By default an existing
target survives a failed write. A group of output files is published one file at a time.

## Control output quality

~~~python
from papilio_files import image, audio, video

image.resize("photo.png", "photo.webp", width=800, options=image.WebP(quality=80))
video.trim("input.mp4", "clip.mp4", stop=5, options=video.H264(crf=23))
audio.normalize("input.wav", "music.mp3", options=audio.MP3(bitrate=192000))
~~~

See [quality, memory and optional engine licenses](docs/quality.md) before
choosing extras. Use [storage](docs/storage.md) for SFTP, Azure Blob, Google
Cloud Storage, WebDAV and resumable transfers. Each client owns its settings.
