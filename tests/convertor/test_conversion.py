import wave

import pytest

from papilio_files import metadata
from papilio_files.convertor import text
from papilio_files.tools.exceptions import ConversionExc


def test_text(tmp_path):
    src = tmp_path / "a.txt"
    dest = tmp_path / "b.txt"
    src.write_bytes("سلام".encode("utf-16"))
    text.convert(src, dest, encoding="utf-16")
    assert dest.read_bytes() == "سلام".encode()
    with pytest.raises(ConversionExc):
        text.convert(src, dest, encoding="ascii", overwrite=True)
    assert dest.read_bytes() == "سلام".encode()


def test_image(tmp_path):
    pillow = pytest.importorskip("PIL.Image")
    from papilio_files.convertor import image

    src = tmp_path / "example.png"
    dst = tmp_path / "result.jpg"
    pillow.new("RGBA", (100, 50)).save(src)
    image.convert(src, dst, fit=(50, 50))
    info = metadata.image(dst)
    assert (info.format, info.width, info.height) == ("JPEG", 50, 25)


def test_document(tmp_path):
    pypdf = pytest.importorskip("pypdf")
    from papilio_files.convertor import document

    src = tmp_path / "a.pdf"
    dst = tmp_path / "merged.pdf"
    writer = pypdf.PdfWriter()
    writer.add_blank_page(150, 150)
    writer.write(src)
    from papilio_files.document import pdf

    pdf.merge([src, src], dst)
    assert (metadata.pdf(dst)).pages == 2
    document.text(dst, tmp_path / "pages.txt")
    assert (tmp_path / "pages.txt").read_bytes() == b"\n\n"


def test_audio(tmp_path):
    pytest.importorskip("av")
    from papilio_files.convertor import media

    src = tmp_path / "source.wav"
    with wave.open(str(src), "wb") as file:
        file.setparams((1, 2, 8000, 800, "NONE", ""))
        file.writeframes(bytes(1600))
    target = tmp_path / "out.flac"
    media.convert(src, target)
    info = metadata.media(target)
    assert info["streams"][0]["codec_name"] == "flac"


def test_video(tmp_path):
    av = pytest.importorskip("av")
    from papilio_files.convertor import media

    src = tmp_path / "input.mp4"
    out = tmp_path / "output.webm"
    with av.open(str(src), "w") as container:
        track = container.add_stream("mpeg4", rate=24, width=64, height=64)
        for index in range(3):
            frame = av.VideoFrame(64, 64, "yuv420p")
            for plane in frame.planes:
                plane.update(bytes(plane.buffer_size))
            frame.pts = index
            container.mux(track.encode(frame))
        container.mux(track.encode())
    media.convert(src, out, timeout=10)
    info = metadata.media(out)
    assert info["streams"][0]["codec_type"] == "video"
    with av.open(str(out)) as result:
        assert len(list(result.decode(video=0))) == 3


@pytest.mark.parametrize("ext", ["mp3", "ogg", "m4a", "opus", "aac", "wav"])
def test_audio_formats(tmp_path, ext):
    pytest.importorskip("av")
    from papilio_files.convertor import media

    src = tmp_path / "in.wav"
    with wave.open(str(src), "wb") as file:
        file.setparams((1, 2, 44100, 44100, "NONE", ""))
        file.writeframes(bytes(88200))
    target = tmp_path / ("audio." + ext)
    media.convert(src, target)
    info = metadata.media(target)
    assert info["streams"][0]["codec_type"] == "audio"
