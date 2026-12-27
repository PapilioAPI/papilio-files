# Processing files

On Debian or Ubuntu install libmagic1 for MIME detection.
The media extra uses PyAV directly in the calling process. The caller chooses where to run CPU-intensive work.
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
from papilio_files.convertor import image, media, document, text
from papilio_files.document import pdf


def examples():
    image.convert("input.png", "thumb.webp", fit=(320, 320))
    media.convert("clip.mp4", "audio.flac", timeout=60)
    pdf.merge(["a.pdf", "b.pdf"], "both.pdf")
    document.text("both.pdf", "pages.txt")
    text.convert("legacy.txt", "utf8.txt", encoding="utf-16")
~~~

Install image, media and pdf for these examples. Images are single-frame and may
be fully decoded in memory. EXIF orientation is applied before fitting. PDF extraction
uses embedded text and does not perform OCR. Codec availability depends on the PyAV build.
Metadata helpers are metadata.image(path, exif=True), metadata.pdf(path) and
metadata.media(path). Keep sensitive EXIF and container tags private.

## Archives

Import zip or tar from papilio_files.archive. Both offer pack(paths, target),
members(path) and extract(path, member, target, max_bytes=limit). Each extract
writes to a caller-selected path. No archive filename becomes an automatic path.
Use trusted destination directories. Budget CPU and input size independently of
the output byte limit. TAR writes support tar, tar.gz, tgz, tar.bz2 and tar.xz.

Use archive.seven for 7z and archive.compression.compress or decompress for gzip,
bzip2, xz and Zstandard streams. Install the archive extra for 7z and Zstandard.

Use `zip.verify(path, max_bytes=limit, max_files=count)` to check CRCs under
an output budget. Encrypted 7z archives accept a string password on pack,
members and extract. ZIP extraction accepts password bytes for supported legacy
ZIP encryption. Repack regular files directly with `convertor.archive.to_zip`
or `to_tar`, supplying both limits. No member paths are created on disk.

## Image operations

~~~python
from papilio_files import image, validation


def preview(source, target):
    validation.image(source, max_pixels=40_000_000, verify=True)
    image.resize(source, target, width=800)
~~~

Use crop, rotate, flip, thumbnail, grayscale, blur, sharpen, watermark, compress,
set_exif or strip_metadata separately. Use frames for animation input and
animate for GIF or WebP output. The encoder can buffer multiple frames.
`convertor.image.formats()` lists the encoders in the current Pillow build.

## Media

~~~python
from papilio_files import audio, video
from papilio_files.convertor import media


def highlights(source, clip, soundtrack):
    video.trim(source, clip, start=2, stop=8)
    media.convert(clip, soundtrack, sample_rate=48000, layout="stereo")
    return audio.peak(soundtrack)
~~~

Audio and video both support frames, trim, split and merge. Split accepts absolute
cut times in seconds and requires an existing output directory. Each segment is
encoded independently. Use matching tracks, rates and layouts when merging.
Video editing follows the first video and audio tracks and uses frame boundaries.
Use video.thumbnail or video.resize for geometry. Set fps on media.convert for
frame rate conversion. An audio suffix selects audio extraction. Check
`media.formats()` for available muxer and encoder pairs.
A timeout cannot preempt a single native codec call.

Audio editing supports mono and stereo. Volume uses decibels. Normalize scans
twice for peak normalization. Silence yields time intervals where all channels
are below the threshold. This measures sample peaks, not perceptual loudness.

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
with async handles. See the [quality guide](quality.md) for codec choices.

Use validation.image, media and pdf for metadata checks. Pass verify=True to
decode images and media or inspect PDF pages with strict parsing. Set
dimensions, frame count, duration and permitted codecs as applicable.
Full decoding takes time and does not guarantee discovery of every malformed
file. detection.encrypted reports an unknown state for unsupported formats.
detection.signatures checks for a readable ZIP directory alongside a leading
signature. It is a heuristic with legitimate matches such as layered formats.
