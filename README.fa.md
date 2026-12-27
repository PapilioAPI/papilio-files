<div align="center" dir="rtl">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/amupouya/papilio-files/main/assets/banner-dark.svg">
    <img src="https://raw.githubusercontent.com/amupouya/papilio-files/main/assets/banner-light.svg" width="540" alt="Papilio Files">
  </picture>
  <h1>Papilio Files</h1>
  <p>ابزارهای پایتون برای پردازش جریان داده، تبدیل فایل و ذخیره‌سازی محلی و ابری.</p>
  <p>با پشتیبانی از <a href="https://pillow.readthedocs.io/">Pillow</a> برای تصویر، <a href="https://pyav.org/">PyAV</a> برای صدا و ویدیو و <a href="https://dishka.readthedocs.io/">Dishka</a> برای تزریق وابستگی.</p>
  <p>
    <a href="https://github.com/amupouya/papilio-files/blob/main/CHANGELOG.md"><img alt="نسخهٔ مخزن 0.1.0" src="https://img.shields.io/badge/version-0.1.0-087F93"></a>
    <a href="https://pypi.org/project/papilio-files/"><img alt="نسخهٔ منتشرشده در PyPI" src="https://img.shields.io/pypi/v/papilio-files?color=087F93"></a>
    <a href="https://github.com/amupouya/papilio-files/actions/workflows/ci.yml"><img alt="وضعیت CI روی main" src="https://github.com/amupouya/papilio-files/actions/workflows/ci.yml/badge.svg?branch=main&amp;event=push"></a>
    <a href="https://t.me/papilio_framework"><img alt="کانال تلگرام Papilio" src="https://img.shields.io/badge/Telegram-Papilio-26A5E4?logo=telegram&amp;logoColor=white"></a>
    <a href="https://pypi.org/project/papilio-files/"><img alt="پایتون 3.11–3.14" src="https://img.shields.io/badge/Python-3.11%E2%80%933.14-3776AB?logo=python&amp;logoColor=white"></a>
    <a href="https://github.com/amupouya/papilio-files/blob/main/LICENSE"><img alt="مجوز MIT" src="https://img.shields.io/badge/license-MIT-7C3AED"></a>
  </p>
  <p>
    <a href="https://github.com/amupouya/papilio-files/blob/main/docs/README.md">مستندات</a> ·
    <a href="https://github.com/amupouya/papilio-files/releases">انتشارها</a> ·
    <a href="https://github.com/amupouya/papilio-files/blob/main/CHANGELOG.md">تغییرات</a> ·
    <a href="https://github.com/amupouya/papilio-files/blob/main/README.md">English</a>
  </p>
</div>

جریان فایل را هنگام ذخیره‌سازی اعتبارسنجی کنید و هش آن را در همان عبور بگیرید.
برای هر مقصد، کلاینت و تنظیمات خودش را به کتابخانه بدهید.

## قابلیت‌های اصلی

| ابزار | کاربرد |
| --- | --- |
| [**جریان داده**][processing] | خواندن قطعه‌ای، بازخوانی از بافر، محدودیت حجم، هش و رمزنگاری |
| [**ذخیره‌سازی**][storage] | جابه‌جایی فایل بین دیسک، حافظه، S3، SFTP، Azure Blob، GCS و WebDAV |
| [**تصویر**][quality] | تغییر اندازه، ساخت تصویر بندانگشتی، OCR و کنترل حجم خروجی |
| [**صدا و ویدیو**][quality] | برش، میکس، مدیریت ترک‌ها، تبدیل کُدک و ساخت HLS یا DASH |
| [**اسناد**][documents] | ویرایش و امضای PDF و کار با Word، Excel، PowerPoint و CSV |
| [**آرشیو**][processing] | ساخت و استخراج فایل‌های فشرده با محدودیت حجم خروجی |

## نصب از PyPI

برای شروع با پایتون ۳٫۱۱ تا ۳٫۱۴ بستهٔ پایه کافی است.

```sh
python -m pip install papilio-files
```

برای تشخیص نوع فایل از روی محتوا، کتابخانهٔ سیستمی `libmagic` را نصب کنید.
نام این بسته در دبیان و اوبونتو `libmagic1` است.

## ذخیره و خواندن اولین فایل

این مثال را روی یک سیستم سازگار با POSIX در `example.py` ذخیره کنید و
`python example.py` را اجرا کنید. سه بایت اول فایل، یعنی `b'pap'`، چاپ می‌شود.
با خروج از بلوک، پوشهٔ موقت و فایلش پاک می‌شوند.

```python
from tempfile import TemporaryDirectory
from papilio_files.storage.local import LocalStorage

with TemporaryDirectory() as root:
    store = LocalStorage(root)
    store.write("example.txt", [b"papilio"])
    with store.open("example.txt", length=3) as data:
        print(b"".join(data))
```

## انتخاب افزونه‌ها

دستورهای زیر مستقل‌اند. به‌ترتیب برای تصویر و S3، ورودی و خروجی ناهمگام
محلی و S3، پردازش اسناد، و نصب همهٔ افزونه‌ها کاربرد دارند.

```sh
python -m pip install 'papilio-files[image,s3]'
python -m pip install 'papilio-files[local-aio,s3-aio]'
python -m pip install 'papilio-files[document]'
python -m pip install 'papilio-files[all]'
```

برای ورودی و خروجی ناهمگام، کلاس را از زیرشاخهٔ `aio` همان قابلیت وارد کنید.
برای نمونه، `LocalStorage` در `papilio_files.storage.local.aio` در دسترس است.
پردازش رسانه در فرایند فراخواننده اجرا می‌شود.

[فهرست افزونه‌ها][capabilities] · [نمونه‌های پردازش][processing] · [بنچمارک‌ها][benchmarks]

## مجوز

Papilio Files با [مجوز MIT][license] منتشر می‌شود.
[مجوز موتورهای اختیاری][engines] را پیش از توزیع بررسی کنید.

[تغییرات][changelog] · [راهنمای مشارکت][contributing] · [گزارش مشکل][issues]

[storage]: https://github.com/amupouya/papilio-files/blob/main/docs/storage.md
[processing]: https://github.com/amupouya/papilio-files/blob/main/docs/processing.md
[quality]: https://github.com/amupouya/papilio-files/blob/main/docs/quality.md
[documents]: https://github.com/amupouya/papilio-files/blob/main/docs/documents.md
[engines]: https://github.com/amupouya/papilio-files/blob/main/docs/quality.md#optional-engine-licenses
[capabilities]: https://github.com/amupouya/papilio-files/blob/main/CAPABILITIES.md
[benchmarks]: https://github.com/amupouya/papilio-files/blob/main/benchmarks/README.md
[changelog]: https://github.com/amupouya/papilio-files/blob/main/CHANGELOG.md
[contributing]: https://github.com/amupouya/papilio-files/blob/main/CONTRIBUTING.md
[license]: https://github.com/amupouya/papilio-files/blob/main/LICENSE
[issues]: https://github.com/amupouya/papilio-files/issues
