<div align="center" dir="rtl">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" width="540" alt="Papilio Files">
  </picture>
  <h1>Papilio Files</h1>
  <p dir="ltr">
    <a href="https://github.com/PapilioAPI/papilio-files/blob/main/CHANGELOG.md"><img alt="Repository version 0.1.0" src="https://img.shields.io/badge/version-0.1.0-2458B8"></a>
    <a href="https://pypi.org/project/papilio-files/"><img alt="PyPI" src="https://img.shields.io/pypi/v/papilio-files?color=2458B8"></a>
    <a href="https://t.me/papilio_framework"><img alt="Papilio Telegram channel" src="https://img.shields.io/badge/Telegram-Papilio-26A5E4?logo=telegram&amp;logoColor=white"></a>
    <a href="https://pypi.org/project/papilio-files/"><img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&amp;logoColor=white"></a>
    <a href="https://github.com/PapilioAPI/papilio-files/blob/main/LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-7C3AED"></a>
  </p>
  <p>
    <a href="https://github.com/PapilioAPI/papilio-files/tree/main/docs">مستندات</a> ·
    <a href="https://github.com/PapilioAPI/papilio-files/releases">انتشارها</a> ·
    <a href="https://github.com/PapilioAPI/papilio-files/blob/main/CHANGELOG.md">تغییرات</a> ·
    <a href="https://github.com/PapilioAPI/papilio-files/blob/main/CONTRIBUTING.md">مشارکت</a> ·
    <a href="https://github.com/PapilioAPI/papilio-files/issues">گزارش مشکل</a> ·
    <a href="https://github.com/PapilioAPI/papilio-files/blob/main/README.md">English</a>
  </p>
</div>

<div dir="rtl">

بایت‌های اول جریان را برای تشخیص نوع فایل بخوانید و همان بایت‌ها را هم به مصرف‌کننده تحویل دهید. محدودیت حجم و نوع را هنگام دریافت اعمال کنید. هش، رمزنگاری و آرشیو مستقل از مقصد ذخیره‌سازی هستند.

## نصب

برای تشخیص نوع فایل به libmagic نیاز دارید. در دبیان یا اوبونتو `libmagic1` را نصب کنید.

<div dir="ltr">

```sh
python -m pip install papilio-files
```

</div>

## نمونهٔ استفاده

پیش از مصرف جریان، نوع فایل را تشخیص دهید. پس از تشخیص نوع، اولین قطعه هم به خواننده تحویل داده می‌شود.

<div dir="ltr">

```python
from papilio_files import PDF, FilePolicy

stream = FilePolicy(accept=(PDF,)).open([b"%PDF-1.6\n"])
assert stream.mime_type == PDF
```

</div>

## آرشیو

[ZIP و TAR](https://github.com/PapilioAPI/papilio-files/blob/main/docs/archive.md) در نصب پایه در دسترس‌اند. هنگام استخراج، مسیر خروجی و حداکثر حجم را بر حسب بایت مشخص کنید. برای 7z و Zstandard افزونهٔ `archive` را نصب کنید.

<div dir="ltr">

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

</div>

## امکانات اختیاری

`aio`, `crypto`, `7z`, `archive`, `pdf`, `all`

<div dir="ltr">

```sh
python -m pip install "papilio-files[archive]"
```

</div>

## راهنماهای کاربردی

- [File errors](https://github.com/PapilioAPI/papilio-files/blob/main/docs/errors.md)
- [Processing files](https://github.com/PapilioAPI/papilio-files/blob/main/docs/processing.md)

## بسته‌های مرتبط

[`papilio-storage`](https://github.com/PapilioAPI/papilio-storage) · [`papilio-image`](https://github.com/PapilioAPI/papilio-image) · [`papilio-pdf`](https://github.com/PapilioAPI/papilio-pdf) · [همهٔ بسته‌های Papilio](https://github.com/PapilioAPI/papilio/blob/main/README.fa.md#ابزارهای-اکوسیستم)

## مجوز

کد این پروژه با [مجوز MIT](https://github.com/PapilioAPI/papilio-files/blob/main/LICENSE) منتشر می‌شود.

---

[معماری](https://github.com/PapilioAPI/papilio-files/blob/main/ARCHITECTURE.md) · [مشارکت](https://github.com/PapilioAPI/papilio-files/blob/main/CONTRIBUTING.md) · [امنیت](https://github.com/PapilioAPI/papilio-files/blob/main/SECURITY.md)

</div>
