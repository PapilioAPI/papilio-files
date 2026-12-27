from importlib.metadata import version
from importlib.resources import files


def test_install():
    from papilio_files import FileStream
    from papilio_files.storage.local import LocalStorage

    assert version("papilio-files")
    assert files("papilio_files").joinpath("py.typed").is_file()
    assert FileStream and LocalStorage
