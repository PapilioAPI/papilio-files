<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" width="540" alt="Papilio Files">
  </picture>
  <h1>Papilio Files</h1>
</div>

[English](README.md) · [راهنما](docs/README.md) · [معماری](ARCHITECTURE.md) · [مشارکت](CONTRIBUTING.md) · [امنیت](SECURITY.md) · [MIT](LICENSE)

تشخیص نوع واقعی فایل، بررسی محتوا و حجم، پردازش جریانی، هش و رمزنگاری.

بایت‌های اول جریان را بدون حذف آن‌ها از خروجی بررسی کنید. نوع و اندازهٔ مجاز فایل را برنامه تعیین می‌کند.

## نصب از سورس

نسخهٔ توسعه • پایتون >=3.11. در محیط مجازی و از ریشهٔ مخزن اجرا کنید.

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

## امکانات اختیاری

`aio`, `crypto`, `7z`, `pdf`, `all`

نمونهٔ نصب

```sh
python -m pip install ".[aio]"
```

[راهنمای استفاده و تنظیمات](docs/README.md) · [GitHub Issues](https://github.com/PapilioAPI/papilio-files/issues)
