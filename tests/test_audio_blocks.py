import wave

import pytest

np = pytest.importorskip("numpy")
audio = pytest.importorskip("papilio_files.audio")


def save(path, values):
    with wave.open(str(path), "wb") as file:
        file.setparams((1, 2, 8000, len(values), "NONE", ""))
        file.writeframes(np.asarray(values, dtype="<i2").tobytes())
    return path


def read(path):
    with wave.open(str(path)) as clip:
        return np.frombuffer(clip.readframes(clip.getnframes()), dtype="<i2")


@pytest.mark.parametrize("offset", [0, 8191, 8192, 9001, 24000])
def test_mixed_samples(tmp_path, offset):
    base = np.arange(12800, dtype="<i2")
    other = np.arange(9000, dtype="<i2")
    left = save(tmp_path / "a.wav", base)
    right = save(tmp_path / "b.wav", other)
    out = tmp_path / "mix.wav"
    audio.mix(left, right, out, offset=offset / 8000, gain=-1)
    expected = np.zeros(max(len(base), offset + len(other)), dtype="<i2")
    expected[: len(base)] = base
    expected[offset : offset + len(other)] -= other
    np.testing.assert_array_equal(read(out), expected)


def test_fade_overlaps(tmp_path):
    data = np.full(16385, 16000, dtype="<i2")
    path = save(tmp_path / "full.wav", data)
    result = tmp_path / "fade.wav"
    audio.fade(path, result, fade_in=1.5, fade_out=1.5)
    gain = np.linspace(0, 1, 12000)
    expected = data.astype(float)
    expected[:12000] *= gain
    expected[-12000:] *= gain[::-1]
    np.testing.assert_allclose(read(result), expected, atol=1)


def test_silence_crosses_blocks(tmp_path):
    voice = np.full(5900, 5000, dtype="<i2")
    short = np.zeros(1999, dtype="<i2")
    gap = np.zeros(22000, dtype="<i2")
    path = save(tmp_path / "full.wav", np.concatenate([gap, voice, short, voice, gap, voice, gap]))
    result = tmp_path / "cut.wav"
    audio.remove_silence(path, result, min_duration=0.25)
    np.testing.assert_array_equal(read(result), np.concatenate([voice, short, voice, voice]))


def test_join_different_lengths(tmp_path):
    from papilio_files.tools.exceptions import ConversionExc

    a = save(tmp_path / "a.wav", np.zeros(8192))
    b = save(tmp_path / "b.wav", np.zeros(8193))
    result = tmp_path / "stereo.wav"
    with pytest.raises(ConversionExc):
        audio.join_channels(a, b, result)
    assert not result.exists()


def test_split_in_place(tmp_path):
    a = save(tmp_path / "a.wav", np.arange(18000))
    b = save(tmp_path / "b.wav", -np.arange(18000))
    stereo = tmp_path / "stereo.wav"
    audio.join_channels(a, b, stereo)
    out = tmp_path / "right.wav"
    audio.split_channels(stereo, stereo, out, overwrite=True)
    np.testing.assert_array_equal(read(stereo), read(a))
    np.testing.assert_array_equal(read(out), read(b))
