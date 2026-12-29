<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" width="1120" alt="Papilio Files">
  </picture>
  <h1>Papilio Files</h1>
</div>

[English](README.md) · [راهنما](docs/README.md) · [معماری](ARCHITECTURE.md) · [مشارکت](CONTRIBUTING.md) · [امنیت](SECURITY.md) · [MIT](LICENSE)

بایت‌های اول جریان را برای تشخیص نوع فایل بخوانید و همان بایت‌ها را هم به مصرف‌کننده تحویل دهید. محدودیت حجم و نوع را هنگام دریافت اعمال کنید. هش، رمزنگاری و آرشیو مستقل از مقصد ذخیره‌سازی هستند.

## نصب از کد محلی

پایتون >=3.11 · دستور را از ریشهٔ مخزن در یک محیط مجازی اجرا کنید.

برای تشخیص نوع فایل به libmagic نیاز دارید. در دبیان یا اوبونتو `libmagic1` را نصب کنید.

```sh
python -m pip install .
```

## نمونه

```python
from papilio_files import PDF, FilePolicy

stream = FilePolicy(accept=(PDF,)).open([b"%PDF-1.6\n"])
assert stream.mime_type == PDF
```

## آرشیو

[ZIP و TAR](docs/archive.md) در نصب پایه در دسترس‌اند. هنگام استخراج، مسیر خروجی و حداکثر حجم را بر حسب بایت مشخص کنید. برای 7z و Zstandard افزونهٔ `archive` را نصب کنید.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

from papilio_files.archive import zip

with TemporaryDirectory() as folder:
    root = Path(folder)
    note = root / "note.txt"
    note.write_text("hello", encoding="utf-8")
    bundle = root / "notes.zip"
    zip.pack([note], bundle)
    zip.extract(bundle, "note.txt", root / "copy.txt", max_bytes=1024)
    assert (root / "copy.txt").read_bytes() == note.read_bytes()
```

## امکانات اختیاری

`aio`, `crypto`, `7z`, `archive`, `pdf`, `all`

نمونهٔ نصب

```sh
python -m pip install ".[archive]"
```

## بسته‌های مرتبط

[`papilio-storage`](https://github.com/PapilioAPI/papilio-storage) · [`papilio-image`](https://github.com/PapilioAPI/papilio-image) · [`papilio-pdf`](https://github.com/PapilioAPI/papilio-pdf) · [همهٔ بسته‌های Papilio](https://github.com/PapilioAPI/papilio/blob/main/README.fa.md#ابزارهای-اکوسیستم)

[راهنمای استفاده و تنظیمات](docs/README.md) · [GitHub Issues](https://github.com/PapilioAPI/papilio-files/issues)
