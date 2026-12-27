# Papilio Files guide

[Quality](quality.md) · [Storage](storage.md) · [Documents](documents.md) · [File processing](processing.md) · [Release](release.md) · [Matrix](../CAPABILITIES.md)

~~~mermaid
flowchart TD
    Caller --> Policy[FilePolicy]
    Policy --> Stream[FileStream]
    Stream --> Cipher[Optional StreamCipher]
    Stream --> Storage
    Cipher --> Storage
    Storage --> Local
    Storage --> Memory
    Storage --> S3
    Storage --> SFTP
    Storage --> OpenDAL
    Caller --> Paths[Trusted paths]
    Paths --> Metadata
    Paths --> Convertor
    Paths --> Archive
    Paths --> Document
    Document --> PDF
    Document --> Office
    Paths --> Image
    Paths --> Audio
    Paths --> Video
    Paths --> Text
~~~

Each path is independently usable. Engines receive bytes, streams, filesystem paths
or native clients. The application owns credentials, retention, object names,
persistence, transactions and access control. A store does not require a registry.

## Failures

Import public exceptions from `papilio_files.tools.exceptions`. Catch `FilesExc`
for library failures or `StorageExc` for storage diagnostics. Typical subclasses
include `AlreadyExistsExc`, `NotFoundExc`, `PermissionExc` and `CapacityExc`.
Inspect operation, backend, key, native_code, bucket, request_id and part_number when
available. Native causes can contain sensitive data. Keep them out of public responses.
Caller input errors such as negative offsets raise ValueError. Source iterator failures
propagate. Optional SDK setup and low-level tools can also raise native errors.
