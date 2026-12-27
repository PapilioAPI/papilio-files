<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/amupouya/papilio-files/main/assets/banner-dark.svg">
    <img src="https://raw.githubusercontent.com/amupouya/papilio-files/main/assets/banner-light.svg" alt="Papilio Files — async file processing and storage" width="100%">
  </picture>
  <h1>Papilio Files</h1>
  <p>تشخیص نوع، اعتبارسنجی، تبدیل و ذخیرهٔ فایل با پایتون</p>

  <p>
    <a href="https://pypi.org/project/papilio-files/"><img alt="PyPI" src="https://img.shields.io/pypi/v/papilio-files?color=087F93"></a>
    <a href="https://github.com/amupouya/papilio-files/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/amupouya/papilio-files/actions/workflows/ci.yml/badge.svg?branch=main&amp;event=push"></a>
    <img alt="Python 3.11–3.14" src="https://img.shields.io/badge/Python-3.11%E2%80%933.14-3776AB?logo=python&amp;logoColor=white">
    <a href="https://t.me/papilio_framework"><img alt="Telegram" src="https://img.shields.io/badge/Telegram-Papilio-26A5E4?logo=telegram&amp;logoColor=white"></a>
    <img alt="MIT" src="https://img.shields.io/badge/license-MIT-7C3AED">
  </p>
  <p><a href="https://github.com/amupouya/papilio-files/blob/main/README.md">English</a> · <a href="https://github.com/amupouya/papilio-files/blob/main/README.fa.md">فارسی</a> ·
  <a href="https://github.com/amupouya/papilio-files/blob/main/docs/README.md">Documentation</a> · <a href="https://github.com/amupouya/papilio-files/blob/main/CAPABILITIES.md">Capabilities</a> ·
  <a href="https://github.com/amupouya/papilio-files/blob/main/CHANGELOG.md">Changelog</a> · <a href="https://github.com/amupouya/papilio-files/blob/main/benchmarks/README.md">Benchmarks</a></p>
</div>

## نصب از PyPI

برای Python 3.11 تا 3.14 بستهٔ پایه را نصب کنید.

~~~bash
python -m pip install papilio-files
~~~

نام بسته در پایتون `papilio_files` است. برای تشخیص نوع فایل از روی محتوا به
`libmagic` نیاز دارید. در دبیان و اوبونتو نام بستهٔ سیستمی `libmagic1` است.

## اولین فایل

در سیستم‌های سازگار با POSIX، این مثال بدون تنظیمات اتصال، یک فایل را در پوشهٔ موقت می‌نویسد و سه بایت اول را می‌خواند.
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
python -m pip install 'papilio-files[s3,image]'
~~~

| کاربرد | افزونه‌های قابل انتخاب |
|---|---|
| ویرایش تصویر، بندانگشتی بزرگ و تشخیص متن | `image`, `vips`, `ocr` |
| تبدیل رسانه، مدیریت ترک‌ها، بلندی و زیر و بمی صدا | `audio`, `video`, `sound` |
| اسناد آفیس، ویرایش، رندر و امضای PDF | `document`, `pdf-edit`, `render`, `sign` |
| فایل محلی ناهمگام و باکت‌های سازگار با S3 | `local-aio`, `s3`, `s3-aio` |
| اتصال به SFTP، Azure Blob، Google Cloud Storage و WebDAV | `sftp`, `sftp-aio`, `remote` |
| آرشیو 7z و Zstandard، رمزنگاری جریان و تزریق وابستگی | `archive`, `crypto`, `dishka` |

برای نصب همهٔ افزونه‌ها پس از بررسی مجوز وابستگی‌ها از دستور زیر استفاده کنید.

~~~bash
python -m pip install 'papilio-files[all]'
~~~

[Storage](https://github.com/amupouya/papilio-files/blob/main/docs/storage.md) · [Processing](https://github.com/amupouya/papilio-files/blob/main/docs/processing.md) · [Contributing](https://github.com/amupouya/papilio-files/blob/main/CONTRIBUTING.md) · [MIT](https://github.com/amupouya/papilio-files/blob/main/LICENSE)

## عملیات همگام و ناهمگام

مسیر پیش‌فرض همگام است. برای ورودی و خروجی ناهمگام از زیرشاخهٔ
`aio` همان قابلیت استفاده کنید. AnyIO عملیات دیسک را در ترد انجام می‌دهد.
پردازش تصویر، صدا، ویدیو، سند و آرشیو همگام است و برنامهٔ خارجی اجرا نمی‌شود.
انتخاب روش اجرای کارهای سنگین با مصرف‌کننده است.

~~~bash
python -m pip install 'papilio-files[local-aio,s3-aio]'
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

برای عملیات صفحه‌های PDF از `papilio-files[pdf]` و برای رندر از `papilio-files[render]` استفاده کنید.
برای Word، Excel و PowerPoint می‌توانید به‌ترتیب `papilio-files[docx]`، `papilio-files[xlsx]` و `papilio-files[pptx]` را جدا نصب کنید.
گزینهٔ `papilio-files[document]` هر سه قالب Office و PDF را نصب می‌کند.

~~~bash
python -m pip install 'papilio-files[pdf]'
~~~

~~~python
from papilio_files.document import pdf


def prepare(source, target):
    pdf.select(source, target, pages=[2, 0])
~~~

شمارهٔ صفحه‌ها از صفر آغاز می‌شود. در این مثال، صفحهٔ سوم و سپس صفحهٔ اول در خروجی قرار می‌گیرند.
انتشار هر فایل خروجی مستقل است و در عملیات چندفایلی امکان باقی ماندن خروجی‌های موفق وجود دارد.

[راهنمای سند](https://github.com/amupouya/papilio-files/blob/main/docs/documents.md) · [پردازش تصویر، صوت و ویدیو](https://github.com/amupouya/papilio-files/blob/main/docs/processing.md)

## کنترل کیفیت و حجم

~~~bash
python -m pip install 'papilio-files[image,audio,video]'
~~~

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

[کیفیت، حافظه و مجوز ابزارهای اختیاری](https://github.com/amupouya/papilio-files/blob/main/docs/quality.md) · [ذخیره‌سازی](https://github.com/amupouya/papilio-files/blob/main/docs/storage.md) · [پردازش سند](https://github.com/amupouya/papilio-files/blob/main/docs/documents.md)
