from fractions import Fraction

import pytest

av = pytest.importorskip("av")
video = pytest.importorskip("papilio_files.video")


@pytest.fixture
def movie(tmp_path):
    path = tmp_path / "movie.mp4"
    with av.open(str(path), "w") as out:
        track = out.add_stream("mpeg4", rate=10, width=64, height=64)
        sound = out.add_stream("aac", rate=48000, layout="mono")
        for index in range(10):
            frame = av.VideoFrame(64, 64, "yuv420p")
            for plane in frame.planes:
                plane.update(bytes(plane.buffer_size))
            frame.pts = index
            out.mux(track.encode(frame))
            sample = av.AudioFrame(format="fltp", layout="mono", samples=4800)
            sample.planes[0].update(bytes(sample.planes[0].buffer_size))
            sample.sample_rate = 48000
            sample.time_base = Fraction(1, 48000)
            sample.pts = index * 4800
            out.mux(sound.encode(sample))
        out.mux(track.encode())
        out.mux(sound.encode())
    return path


def test_trim(movie, tmp_path):
    path = tmp_path / "clip.mp4"
    video.trim(movie, path, start=0.2, stop=0.7)
    assert len(list(video.frames(path))) == 5
    with av.open(str(path)) as clip:
        assert sum(part.samples for part in clip.decode(audio=0)) == pytest.approx(24000, abs=1024)


def test_merge(movie, tmp_path):
    path = tmp_path / "long.mp4"
    video.merge([movie, movie], path)
    assert len(list(video.frames(path))) == 20
    with av.open(str(path)) as clip:
        assert sum(part.samples for part in clip.decode(audio=0)) == pytest.approx(96000, abs=2048)


def test_resize(movie, tmp_path):
    path = tmp_path / "small.mp4"
    video.resize(movie, path, (32, 32))
    assert next(video.frames(path)).width == 32


def test_split(movie, tmp_path):
    parts = video.split(movie, tmp_path, [0.4])
    assert [len(list(video.frames(path))) for path in parts] == [4, 6]


def test_frame_rate(movie, tmp_path):
    from papilio_files.convertor import media

    path = tmp_path / "rate.mp4"
    media.convert(movie, path, fps=20)
    assert len(list(video.frames(path))) == 20


def test_extract_audio(movie, tmp_path):
    from papilio_files.convertor import media

    dest = tmp_path / "audio.wav"
    media.convert(movie, dest)
    with av.open(str(dest)) as clip:
        assert not clip.streams.video
        assert sum(part.samples for part in clip.decode(audio=0)) == pytest.approx(48000, abs=1024)


def test_encoder_choice(movie, tmp_path):
    from papilio_files.audio import AAC

    assert "libx264" in video.codecs()
    output = tmp_path / "encoded.mp4"
    video.trim(
        movie, output, options=video.H264(crf=21, preset="fast"), audio_options=AAC(bitrate=96000)
    )
    with av.open(str(output)) as src:
        assert src.streams.video[0].codec_context.name == "h264"
        assert src.streams.audio[0].codec_context.name == "aac"


def test_remux(movie, tmp_path):
    out = tmp_path / "mute.mp4"
    video.remove_audio(movie, out)
    with av.open(str(out)) as result:
        assert not result.streams.audio
        assert len(list(result.decode(video=0))) == 10


@pytest.mark.parametrize("kind", ["hls", "dash"])
def test_segments(movie, tmp_path, kind):
    path = video.package(movie, tmp_path / "output", format=kind, seconds=1)
    assert path.is_file()
    assert len(list(path.parent.iterdir())) > 1


def test_crop(movie, tmp_path):
    out = tmp_path / "crop.mp4"
    video.crop(movie, out, (0, 0, 20, 40))
    assert next(video.frames(out)).height == 40


def test_add_audio(movie, tmp_path):
    path = tmp_path / "both.mp4"
    video.add_audio(movie, movie, path)
    with av.open(str(path)) as clip:
        assert len(clip.streams.audio) == 2


def test_add_subtitle(movie, tmp_path):
    sub = tmp_path / "test.srt"
    sub.write_text("1\n00:00:00,000 --> 00:00:00,500\nHi\n")
    path = tmp_path / "sub.mkv"
    video.add_subtitle(movie, sub, path)
    out = tmp_path / "result.srt"
    video.extract_subtitle(path, out)
    assert "Hi" in out.read_text()


def test_speed(movie, tmp_path):
    pytest.importorskip("pedalboard")
    path = tmp_path / "fast.mp4"
    video.speed(movie, path, 2)
    with av.open(str(path)) as clip:
        assert clip.duration / av.time_base == pytest.approx(0.5, abs=0.05)
        assert len(clip.streams.audio) == 1


def test_storyboard(movie, tmp_path):
    from PIL import Image

    path = tmp_path / "preview.png"
    video.storyboard(movie, path, [0.1, 0.4, 0.7], columns=2, cell=(32, 32))
    with Image.open(path) as im:
        assert im.size == (64, 64)


@pytest.mark.parametrize("ext", [".webp", ".gif"])
def test_animation(movie, tmp_path, ext):
    path = tmp_path / ("preview" + ext)
    video.animation(movie, path, stop=0.8)
    assert path.stat().st_size > 0


def test_validate_movie(movie):
    from papilio_files import validation
    from papilio_files.tools.exceptions import FilePropertyExc

    info = validation.media(movie, verify=True, max_frames=10, codecs=("mpeg4", "aac"))
    assert info["streams"][0].get("fps") == 10
    with pytest.raises(FilePropertyExc):
        validation.media(movie, max_frames=9)
    with pytest.raises(FilePropertyExc):
        validation.media(movie, codecs=("h264",))


@pytest.mark.parametrize(
    ("name", "options", "extension"),
    [
        ("hevc", video.H265(crf=26, preset="ultrafast"), "mp4"),
        ("vp9", video.VP9(crf=32, speed=4), "webm"),
        ("av1", video.AV1(crf=38, speed=10), "mp4"),
        ("h264", video.H264(bitrate=250000, cbr=True), "mp4"),
    ],
)
def test_encoder(movie, tmp_path, name, options, extension):
    if options.codec not in video.codecs():
        pytest.skip(f"Missing native encoder {options.codec}")
    path = tmp_path / f"out.{extension}"
    video.trim(movie, path, options=options)
    with av.open(str(path)) as clip:
        assert clip.streams.video[0].codec_context.codec.canonical_name == name
        assert len(list(clip.decode(video=0))) == 10
