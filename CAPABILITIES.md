# Public capability map

Imports are relative to papilio_files. Only the listed aio paths expose asynchronous APIs.

| Capability | Sync | Async | Install extra |
|---|---|---|---|
| LocalStorage, LocalFile, LocalDir | storage.local | storage.local.aio | base or local-aio |
| Advisory locks and mapped files | storage.local | — | local for locks |
| Watcher | storage.local | storage.local.aio | local or local-aio |
| S3Storage, Multipart, Buckets, versions, delete_markers | storage.s3 | storage.s3.aio | s3 or s3-aio |
| MemoryStorage | storage.memory | storage.memory.aio | base |
| Storage, Storages | storage | storage.aio | base |
| StorageProvider | storage.dishka | storage.aio.dishka | dishka |
| FileStream, read, blocks, progress, throttle, peek, take, broadcast | streams | streams.aio | local-aio for async paths |
| FilePolicy, CheckedStream | validation | validation.aio | base |
| StreamHash, digests, verify | crypto | crypto.aio | base |
| StreamCipher | crypto | crypto.aio | crypto |
| MIME, encoding, extensions | detection | — | system libmagic |
| Metadata | metadata | — | image, pdf or media |
| ZIP, TAR, gzip, xz, bzip2 | archive | — | base |
| Zstandard, 7z | archive | — | archive |
| Transcoding | convertor.text, image, document, archive, media | — | base, image, document or media |
| Crop, resize, rotate and watermark | image | — | image |
| PDF pages, security, forms, attachments and metadata | document.pdf | — | pdf |
| PDF rasterization | document.pdf.render | — | render |
| Word paragraphs, headings and tables | document.docx | — | docx |
| Sheets, rows and CSV export | document.xlsx | — | xlsx |
| Slides and speaker notes | document.pptx | — | pptx |
| Search, replace, merge and split by line | text | — | base |
| EXIF, effects and animation | image | — | image |
| Trim, split and merge | audio, video | — | media |
| Peak, volume, silence and normalization | audio | — | audio |
| Audio and video frames | audio, video | — | audio or video |
| Thumbnail | video | — | video and image |
| JPEG, PNG, AVIF, WebP, size budget, sheets | image | — | image |
| Large thumbnails and OCR | image | — | vips or ocr |
| Seekable spool, reader, writer | streams | streams.aio | base or local-aio |
| SFTPStorage | storage.sftp | storage.sftp.aio | sftp or sftp-aio |
| Azure Blob, GCS, WebDAV via OpenDAL | storage.remote | storage.remote.aio | remote |
| PDF editing and optimization | document.pdf | — | pdf-edit |
| PDF OCR | document.pdf | — | render and ocr |
| Signing | document.pdf | document.pdf.aio | sign |
| CSV dialect, rows and creation | document.csv | — | base |
| Pitch, speed, LUFS and MP3 tags | audio | — | sound |
| Remux, tracks, packaging, previews | video | — | video |
| Video speed with audio | video | — | video and sound |


Read the [guide](docs/README.md) for ownership, limits and examples.
