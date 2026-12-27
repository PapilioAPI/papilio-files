# Contributing to Papilio Files

Use Python 3.11–3.14, libmagic and Docker with BuildKit for the live tests.
The test image uses the checksum-pinned Linux amd64 binary from MinIO’s
GitHub release. Other architectures need amd64 emulation.
From the checkout, create an isolated environment and run the same checks as CI.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade 'pip>=25.1'
python -m pip install --group dev '.[all]'
ruff check .
ruff format --check .
pyright --pythonpath "$(command -v python)"
bash scripts/test-s3.sh -q
python -m build
python -m twine check --strict dist/*
~~~

Run the offline subset with `python -m pytest`. The test script starts a disposable
MinIO server bound to loopback. Never point test fixtures at a production account.

Keep public imports in the owning capability. Prefix implementation modules with
an underscore. Share private code only where several capabilities actually use it.
Keep optional engines out of the base import path. Document new public behavior
in both READMEs and test normal use, cancellation and native failures as applicable.
See [release instructions](docs/release.md).

After building, run `bash scripts/test-extras.sh dist/*.whl` with uv installed.
It checks each optional feature in an isolated environment. Keep its import
list in sync with the extras in pyproject.toml.
