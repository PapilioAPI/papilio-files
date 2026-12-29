# Papilio Files architecture

Inspect bytes, enforce file policies and hash or encrypt streams. Pack, verify and extract archives with explicit output limits.

## Usage boundary

Inspect and replay the initial bytes of a stream. File policies restrict media types and size when the application requests those limits.

## Package boundary

The repository builds `papilio_files` from the directory of the same name at the repository root. Start at [the public API](papilio_files/__init__.py).

The package groups its public code under [`archive`](docs/archive.md), `convertor`, `crypto`, `detection`, `diagnostics.py`, `paths.py`, `streams`, `text`, `tools`, `validation`.

## Family dependencies

```mermaid
graph LR
    papilio-files -. optional .-> papilio-security
```

## Import migration

Archive operations live in `papilio_files.archive`. ZIP and TAR use the standard library. The `archive` extra adds 7z and Zstandard. [See usage](docs/README.md).
