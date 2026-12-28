# Processing files

On Debian or Ubuntu install libmagic1 for MIME detection.
Install the `aio` and `crypto` extras for the encrypted file example. The caller supplies the destination.
Detection examines up to 8192 bytes and cannot establish that a file is safe.
Validate untrusted inputs independently before parsing them in resource-limited workers.

~~~python
from papilio_files import Image, PDF
from papilio_files.streams.aio import FileStream, read
from papilio_files.validation.aio import FilePolicy
from papilio_files.crypto.aio import StreamCipher


async def save(store, key, path, secret):
    policy = FilePolicy(accept=(Image, PDF), max_bytes=8 * 1024**2)
    checked = await policy.open(read(path))
    original = FileStream(checked)
    cipher = StreamCipher(secret)
    await store.write(key, cipher.encrypt(original, aad=key.encode()))
    return original.hexdigest(), original.mime_type, original.size
~~~

Supply a 32-byte secretstream key. Decrypt with the same key and associated data.
Ciphertext contains a secretstream header and authenticated frames with 256 KiB
plaintext blocks and a final frame. Consume to EOF to validate completion before
publishing plaintext. The plaintext checksum is available after successful consumption.
Use crypto.digests(source, "sha256", "sha512") for a single-pass multi-hash.
Use streams.blocks(source, size) to rechunk or streams.progress(source, callback)
to await a cumulative byte callback. Callbacks apply backpressure.

## Convert trusted paths

~~~python
from papilio_image import conversion as image
from papilio_av import conversion as media
from papilio_documents import conversion as document
from papilio_files.convertor import text
import papilio_pdf as pdf


def examples():
    image.convert("input.png", "thumb.webp", fit=(320, 320))
    media.convert("clip.mp4", "audio.flac", timeout=60)
    pdf.merge(["a.pdf", "b.pdf"], "both.pdf")
    document.text("both.pdf", "pages.txt")
    text.convert("legacy.txt", "utf8.txt", encoding="utf-16")
~~~

Install the separate papilio-image, papilio-av, papilio-documents and papilio-pdf packages for these examples. Images are single-frame and may
be fully decoded in memory. EXIF orientation is applied before fitting. PDF extraction
uses embedded text and does not perform OCR. Codec availability depends on the PyAV build.
Keep sensitive EXIF and container tags private.

## Streams, text and policy

Use `header, replay = peek(chunks, 8192)` for a non-seekable source. Read replay
once to recover the complete content. Use take for slices and broadcast to send
each chunk to all sinks with backpressure. In aio, await peek and broadcast.
The slowest writer limits throughput. Callers own sinks and rollback policy.

`FilePolicy(min_bytes=1, max_bytes=limit)` checks the minimum at EOF. File checks
for dimensions, duration, page count or extension are separate functions in
validation. MIME detection reads a bounded header and cannot prove that the entire
file is valid. crypto.encrypt and crypto.decrypt publish only on completion.
The text module exposes lines, search, replace, merge and split. Search and
replace are line-oriented. Memory usage depends on the longest line.

## Replay and verification

Use streams.spool(chunks, memory=..., max_bytes=...) as a context manager for
seekable input. It stages the complete source before yielding, rolling over to
disk at the memory threshold. Account separately for the current input chunk.
Use reader and writer with caller-owned binary handles. The aio variants work
with async handles. See the [quality guide](https://github.com/PapilioAPI/papilio-av/blob/main/docs/quality.md) for codec choices.

Use validation.image, media and pdf for metadata checks. Pass verify=True to
decode images and media or inspect PDF pages with strict parsing. Set
dimensions, frame count, duration and permitted codecs as applicable.
Full decoding takes time and does not guarantee discovery of every malformed
file. detection.encrypted reports an unknown state for unsupported formats.
detection.signatures checks for a readable ZIP directory alongside a leading
signature. It is a heuristic with legitimate matches such as layered formats.
