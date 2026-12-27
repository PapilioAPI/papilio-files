<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" alt="Papilio Files — async file processing and storage" width="100%">
  </picture>
  <h1>Papilio Files</h1>
  <p>تشخیص نوع، اعتبارسنجی، تبدیل و ذخیرهٔ فایل با پایتون</p>

  <p>
    <img alt="Package version" src="https://img.shields.io/badge/version-0.1.0-087F93">
    <img alt="Python 3.11–3.14" src="https://img.shields.io/badge/Python-3.11%E2%80%933.14-3776AB?logo=python&amp;logoColor=white">
    <a href="https://t.me/papilio_framework"><img alt="Telegram" src="https://img.shields.io/badge/Telegram-Papilio-26A5E4?logo=telegram&amp;logoColor=white"></a>
    <img alt="MIT" src="https://img.shields.io/badge/license-MIT-7C3AED">
  </p>
  <p><a href="README.md">English</a> · <a href="README.fa.md">فارسی</a> ·
  <a href="docs/README.md">Documentation</a> · <a href="CAPABILITIES.md">Capabilities</a> ·
  <a href="CHANGELOG.md">Changelog</a> · <a href="benchmarks/README.md">Benchmarks</a></p>
</div>

## نصب از مخزن

برای شناسایی نوع فایل در لینوکس به کتابخانهٔ سیستمی libmagic نیاز دارید.
دستور اول برای نصب پایه و دستور دوم برای نصب همهٔ قابلیت‌هاست.

~~~bash
python -m pip install .
python -m pip install '.[all]'
~~~

## اولین فایل

این مثال بدون تنظیمات اتصال، یک فایل را در پوشهٔ موقت می‌نویسد و سه بایت اول را می‌خواند.
آن را با پایتون اجرا کنید. خروجی `b'pap'` است.

~~~python
from tempfile import TemporaryDirectory
from papilio_files.storage.local import LocalStorage

with TemporaryDirectory() as root:
    store = LocalStorage(root)
    store.write("example.txt", [b"papilio"])
    with store.open("example.txt", length=3) as data:
        print(b"".join(data))
~~~

## انتخاب قابلیت‌ها

برای کار با مسیرهای مورد اعتماد از `LocalFile` و `LocalDir` استفاده کنید.
برای فایل‌های کوچک `MemoryStorage` و برای باکت‌ها `S3Storage` در دسترس‌اند.
هر مقصد را می‌توان مستقل ساخت. هش، تشخیص محتوا و رمزنگاری انتخابی‌اند.

برای نمونه، دستور زیر فقط قابلیت‌های S3 و تصویر را به نصب پایه اضافه می‌کند.

~~~bash
python -m pip install '.[s3,image]'
~~~

[Storage](docs/storage.md) · [Processing](docs/processing.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)


## Sync / aio

مسیر پیش‌فرض همگام است. برای ورودی و خروجی ناهمگام از زیرشاخهٔ
`aio` همان قابلیت استفاده کنید. AnyIO عملیات دیسک را در ترد انجام می‌دهد.
پردازش تصویر، صدا، ویدیو، سند و آرشیو همگام است و برنامهٔ خارجی اجرا نمی‌شود.
انتخاب روش اجرای کارهای سنگین با مصرف‌کننده است.

~~~bash
python -m pip install '.[local-aio,s3-aio]'
~~~

~~~python
from papilio_files.storage.local.aio import LocalStorage
from papilio_files.storage.s3.aio import S3Storage


async def backup(root, client, bucket, key):
    local = LocalStorage(root)
    remote = S3Storage(client, bucket)
    await local.copy(key, key, to=remote)
~~~

## پردازش سند و رسانه

برای عملیات صفحه‌های PDF از `.[pdf]` و برای رندر از `.[render]` استفاده کنید.
برای Word، Excel و PowerPoint می‌توانید به‌ترتیب `.[docx]`، `.[xlsx]` و `.[pptx]` را جدا نصب کنید.
گزینهٔ `.[document]` هر سه قالب Office و PDF را نصب می‌کند.

~~~python
from papilio_files.document import pdf


def prepare(source, target):
    pdf.select(source, target, pages=[2, 0])
~~~

شمارهٔ صفحه‌ها از صفر آغاز می‌شود. در این مثال، صفحهٔ سوم و سپس صفحهٔ اول در خروجی قرار می‌گیرند.
انتشار هر فایل خروجی مستقل است و در عملیات چندفایلی امکان باقی ماندن خروجی‌های موفق وجود دارد.

[راهنمای سند](docs/documents.md) · [پردازش تصویر، صوت و ویدیو](docs/processing.md)

## کنترل کیفیت و حجم

~~~python
from papilio_files import image, audio, video

image.resize("photo.png", "photo.webp", width=800, options=image.WebP(quality=80))
video.trim("input.mp4", "clip.mp4", stop=5, options=video.H264(crf=23))
audio.normalize("input.wav", "music.mp3", options=audio.MP3(bitrate=192000))
~~~

برای محدود کردن حجم تصویر از `image.fit_bytes` استفاده کنید. برای ویدیو
CRF کمتر عموماً کیفیت بالاتری می‌دهد. برای PDF می‌توانید DPI و کیفیت تصاویر
داخلی را در `pdf.optimize` تعیین کنید. میکس و اتصال کانال‌ها با بلوک‌های محدود انجام می‌شوند.
تغییر سرعت، زیر و بمی و اندازه‌گیری LUFS به کل صدای رمزگشایی‌شده در حافظه نیاز دارند.

برای بازخوانی جریان از `streams.spool` استفاده کنید و سقف حافظه و حجم
کل را جداگانه بدهید. برای SFTP کلاینت آماده و برای Azure، GCS و WebDAV
اپراتور OpenDAL را به مقصد دلخواه بدهید. تنظیمات هر مقصد مستقل است.

[کیفیت، حافظه و مجوز ابزارهای اختیاری](docs/quality.md) · [ذخیره‌سازی](docs/storage.md) · [پردازش سند](docs/documents.md)
