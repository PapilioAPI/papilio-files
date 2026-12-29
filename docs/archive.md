# Archives and compressed streams

ZIP, TAR, gzip, bzip2 and xz work with the base installation. Install `papilio-files[archive]` for 7z and Zstandard.

Pack, list, verify, extract and convert archives with explicit limits on output.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from papilio_files.archive import zip

with TemporaryDirectory() as folder:
    note = Path(folder) / "note.txt"
    note.write_text("hello", encoding="utf-8")
    bundle = note.with_suffix(".zip")
    zip.pack([note], bundle)
    assert zip.members(bundle) == ["note.txt"]
```

## Archives

Import `zip` or `tar` from `papilio_files.archive`. Both offer `pack(paths, target)`,
`members(path)` and `extract(path, member, target, max_bytes=limit)`. Each extract
writes to a caller-selected path. No archive filename becomes an automatic path.
Use trusted destination directories. Budget CPU and input size independently of
the output byte limit. TAR writes support tar, tar.gz, tgz, tar.bz2 and tar.xz.

Use `papilio_files.archive.seven` for 7z and `papilio_files.archive.compression` for gzip,
bzip2, xz and Zstandard streams.

Use `zip.verify(path, max_bytes=limit, max_files=count)` to check CRCs under
an output budget. Encrypted 7z archives accept a string password on pack,
members and extract. ZIP extraction accepts password bytes for supported legacy
ZIP encryption. Repack regular files directly with `papilio_files.archive.to_zip`
or `to_tar`, supplying both limits. No member paths are created on disk.
