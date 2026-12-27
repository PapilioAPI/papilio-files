# Choosing output quality

Install only the engines you use. All examples run inside Python. CPU-intensive
work runs in the calling thread. Inputs below are trusted filesystem paths.
A target must be new unless you explicitly request overwrite.

## Images

~~~python
from papilio_files import image
from papilio_files.convertor import image as convertor

image.resize("photo.png", "thumbnail.webp", width=360, options=image.WebP(quality=80))
convertor.convert(
    "photo.png",
    "large.jpg",
    keep_icc=True,
    options=image.JPEG(quality=90, progressive=True, subsampling="4:4:4"),
)
image.compress("photo.png", "archive.png", options=image.PNG(compress_level=9))
image.compress("photo.png", "small.avif", options=image.AVIF(quality=65, speed=6))
chosen = image.fit_bytes("photo.png", "preview.jpg", 256_000)
~~~

JPEG, WebP and AVIF take quality from 1 through 100. PNG compression from 0
through 9 preserves pixels. WebP supports lossless mode and an effort setting
named method. JPEG subsampling affects sharp color edges. Use keep_exif and
keep_icc deliberately. EXIF may contain location data. fit_bytes searches for
a fitting quality at the original dimensions and checks the final size. It
raises FileTooLargeExc when it cannot meet the limit. The search assumes
approximately monotonic encoded size and makes no optimality guarantee.

Use image.adjust, color_space, text, border and background for individual edits.
thumbnails takes a mapping of destinations to bounding boxes. contact_sheet
lays out multiple sources. Pillow may decode the entire image. Use the vips
extra (includes Pillow) and image.large_thumbnail for large sources supported by libvips.
image.formats() lists Pillow's registered encoders.

## Video and audio

~~~python
from papilio_files import audio, video
from papilio_files.convertor import media

video.trim("source.mp4", "clip.mp4", start=2, stop=8, options=video.H264(crf=23, preset="medium"))
media.convert(
    "source.mp4",
    "stream.webm",
    fps=24,
    size=(1280, 720),
    video_options=video.VP9(crf=32, speed=4),
    audio_options=audio.Opus(bitrate=96000),
)
audio.normalize("source.wav", "music.mp3", options=audio.MP3(bitrate=192000))
audio.trim("source.wav", "clip.wav", stop=5, options=audio.WAV(bit_depth=24))
~~~

Choose CRF or bitrate in bits per second. A lower CRF generally improves quality
for a given encoder. H264 and H265 support preset and cbr with a target bitrate.
VP9 and AV1 have a speed option. Native encoder settings depend on the linked
libraries. Use video.Encoder(codec="h264_nvenc", bitrate=4000000) only on a
compatible machine. video.codecs() and audio.codecs() identify registered
encoders. A device, driver and compatible container may still be required.
formats() lists destinations supported by each module's default codecs.

Use MP3(vbr_quality=2) for variable quality or a fixed bitrate. Opus takes vbr,
AAC takes bitrate, FLAC takes compression_level, and WAV supports 16, 24 and 32
bit PCM. media.convert accepts sample_rate, layout, video_index and audio_index.
Indices are relative to the track type. remux takes absolute stream indices.
For compatible containers, add_audio, add_subtitle, remove_audio, extract_audio
and extract_subtitle copy compressed packets. add_audio accepts replace=True.
Packaging produces a single HLS or DASH rendition with cuts at available keyframes.

Use video.crop, rotate, label and watermark to edit frames. video.storyboard
samples ordered timestamps. video.animation encodes a bounded time range as GIF
or WebP, holding selected pictures in memory. Keep previews short. video.speed
rescales picture timestamps and stretches the first audio track through a
temporary audio file. Other audio tracks are dropped.

audio.waveform yields peaks by sample window. fade, remove_silence, mix,
join_channels and split_channels use bounded blocks. Fade-out and channel
splitting reread the source. Silence removal uses a separate decoder for
lookahead. Use stable local inputs. Speed, pitch and integrated loudness
require the complete decoded signal in memory. The sound
extra adds speed and pitch with Pedalboard, loudness and normalize_loudness
with pyloudnorm, and tag_mp3 and cover with Mutagen. Loudness is integrated
LUFS. Short or silent input may not have a meaningful measurement. Leave peak
headroom since output samples are clipped to the PCM range. Choose input limits
before offline processing.

## PDF

~~~python
from papilio_files.document import pdf

pdf.optimize("scan.pdf", "smaller.pdf", dpi=150, quality=80)
pdf.linearize("smaller.pdf", "web.pdf")
~~~

DPI controls downsampling of embedded images. Linearization prepares partial
access for clients that support byte ranges. Apply changes before signing.

## Optional engine licenses

The package source is MIT. Optional engines have independent licenses.
Review PyMuPDF (AGPL or commercial), Mutagen and Pedalboard (GPL), libvips
(LGPL), PyAV's linked FFmpeg libraries and selected codecs before distribution
or deployment. Installing all extras includes these engines.
