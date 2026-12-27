import struct
import wave

import pytest

audio = pytest.importorskip("papilio_files.audio")


@pytest.fixture
def sound(tmp_path):
    path = tmp_path / "a.wav"
    with wave.open(str(path), "wb") as file:
        file.setparams((1, 2, 8000, 8000, "NONE", ""))
        file.writeframes(bytes(8000) + struct.pack("<h", 8192) * 4000)
    return path


def test_silence(sound):
    assert list(audio.silence(sound)) == [(0, 0.5)]


def test_trim(sound, tmp_path):
    path = tmp_path / "result.wav"
    audio.trim(sound, path, start=0.41, stop=0.78)
    with wave.open(str(path)) as clip:
        assert clip.getnframes() == 2960


def test_merge(sound, tmp_path):
    path = tmp_path / "result.wav"
    audio.merge([sound, sound], path)
    with wave.open(str(path)) as clip:
        assert clip.getnframes() == 16000


def test_normalize(sound, tmp_path):
    path = tmp_path / "result.wav"
    audio.normalize(sound, path, peak_db=-6)
    assert audio.peak(path) == pytest.approx(10 ** (-6 / 20), abs=0.0001)


def test_volume(sound, tmp_path):
    path = tmp_path / "result.wav"
    audio.volume(sound, path, -6)
    assert audio.peak(path) == pytest.approx(0.25 * 10 ** (-6 / 20), abs=0.0001)


def test_bit_depth(sound, tmp_path):
    import av

    target = tmp_path / "24.wav"
    audio.normalize(sound, target, options=audio.WAV(bit_depth=24))
    with av.open(str(target)) as src:
        assert src.streams.audio[0].codec_context.name == "pcm_s24le"


def test_waveform(sound):
    assert list(audio.waveform(sound, window=4000)) == [0, 0.25]


def test_remove_silence(sound, tmp_path):
    path = tmp_path / "short.wav"
    audio.remove_silence(sound, path)
    assert list(audio.waveform(path, window=4000)) == [0.25]


def test_mix(sound, tmp_path):
    path = tmp_path / "mix.wav"
    audio.mix(sound, sound, path)
    assert audio.peak(path) == 0.5


def test_fade(sound, tmp_path):
    path = tmp_path / "fade.wav"
    audio.fade(sound, path, fade_out=0.5)
    assert list(audio.waveform(path, window=100))[-1] < 0.01


def test_channels(sound, tmp_path):
    path = tmp_path / "pair.wav"
    a, b = tmp_path / "l.wav", tmp_path / "r.wav"
    audio.join_channels(sound, sound, path)
    audio.split_channels(path, a, b)
    assert list(audio.waveform(a)) == list(audio.waveform(b)) == list(audio.waveform(sound))


def test_speed(sound, tmp_path):
    pytest.importorskip("pedalboard")
    path = tmp_path / "fast.wav"
    audio.speed(sound, path, 2)
    with wave.open(str(path)) as clip:
        assert clip.getnframes() == pytest.approx(4000, abs=100)


def test_cover(sound, tmp_path):
    pytest.importorskip("mutagen")
    path = tmp_path / "audio.mp3"
    audio.trim(sound, path)
    tagged = tmp_path / "tagged.mp3"
    audio.tag_mp3(path, tagged, art=("image/jpeg", b"data"), title="Sample")
    assert audio.cover(tagged) == ("image/jpeg", b"data")


def test_loudness(tmp_path):
    pytest.importorskip("pyloudnorm")
    import numpy as np

    path = tmp_path / "tone.wav"
    with wave.open(str(path), "wb") as file:
        file.setparams((1, 2, 48000, 48000, "NONE", ""))
        file.writeframes((8000 * np.sin(np.arange(48000) * np.pi / 24)).astype("<i2").tobytes())
    result = tmp_path / "norm.wav"
    audio.normalize_loudness(path, result, lufs=-18)
    assert audio.loudness(result) == pytest.approx(-18, abs=0.05)


@pytest.mark.parametrize(
    ("extension", "options"),
    [
        ("mp3", audio.MP3(vbr_quality=3)),
        ("m4a", audio.AAC(bitrate=32000)),
        ("flac", audio.FLAC(compression_level=8)),
        ("opus", audio.Opus(vbr=False, bitrate=32000)),
    ],
)
def test_encode_options(sound, tmp_path, extension, options):
    path = tmp_path / f"encoded.{extension}"
    audio.trim(sound, path, options=options)
    assert audio.peak(path) > 0
