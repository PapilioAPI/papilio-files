#!/usr/bin/env bash
# Check the public imports of each extra without packages from the dev environment.
set -euo pipefail

wheel=$(realpath "${1:?Pass the path to one wheel}")
check_extra() {
    local extra=$1
    shift
    echo "Testing [$extra]"
    uv run --isolated --no-project --with "$wheel[$extra]" python -I - "$@" <<'PY'
from importlib import import_module
import sys

for name in sys.argv[1:]:
    import_module(name)
PY
}

check_extra remote papilio_files.storage.remote papilio_files.storage.remote.aio opendal
check_extra sftp papilio_files.storage.sftp paramiko
check_extra sftp-aio papilio_files.storage.sftp.aio asyncssh
check_extra vips papilio_files.image pyvips
check_extra ocr papilio_files.image tesserocr
check_extra pdf-edit papilio_files.document.pdf pymupdf pikepdf
check_extra sign papilio_files.document.pdf.aio pyhanko.sign.signers
check_extra sound papilio_files.audio pedalboard pyloudnorm mutagen
check_extra local papilio_files.storage.local portalocker
check_extra local-aio papilio_files.storage.local.aio anyio
check_extra s3 papilio_files.storage.s3 boto3
check_extra s3-aio papilio_files.storage.s3.aio aiobotocore
check_extra archive papilio_files.archive.seven py7zr zstandard
check_extra audio papilio_files.audio
check_extra video papilio_files.video PIL
check_extra docx papilio_files.document.docx docx
check_extra xlsx papilio_files.document.xlsx openpyxl
check_extra pptx papilio_files.document.pptx pptx
check_extra document papilio_files.document.pdf docx openpyxl pptx pypdf
check_extra image papilio_files.image PIL
check_extra watch papilio_files.storage.local watchfiles
check_extra media papilio_files.convertor.media av
check_extra render papilio_files.document.pdf pypdfium2
check_extra pdf papilio_files.document.pdf pypdf
check_extra crypto papilio_files.crypto papilio_files.crypto.aio papilio_security.crypto.stream
check_extra dishka papilio_files.storage.dishka papilio_files.storage.aio.dishka
