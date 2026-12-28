# Papilio Files architecture

Inspect bytes, enforce file policies, replay a bounded prefix and hash or encrypt data while streaming.

## Usage boundary

Inspect and replay the initial bytes of a stream. File policies restrict media types and size when the application requests those limits.

## Package boundary

The repository builds `papilio_files` from the directory of the same name at the repository root. Start at [the public API](papilio_files/__init__.py).

The package groups its public code under `convertor`, `crypto`, `detection`, `diagnostics.py`, `paths.py`, `streams`, `text`, `tools`, `validation`.

## Family dependencies

```mermaid
graph LR

    papilio-files -. optional .-> papilio-security
```

## Import migration

This project owns the shared functionality extracted from `papilio-files`. Import it through `papilio_files`. [See usage](docs/README.md).
