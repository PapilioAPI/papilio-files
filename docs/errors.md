# File errors

## Failures

Import public exceptions from `papilio_files.tools.exceptions`. Catch `FilesExc`
for library failures or `StorageExc` for storage diagnostics. Typical subclasses
include `AlreadyExistsExc`, `NotFoundExc`, `PermissionExc` and `CapacityExc`.
Inspect operation, backend, key, native_code, bucket, request_id and part_number when
available. Native causes can contain sensitive data. Keep them out of public responses.
Caller input errors such as negative offsets raise ValueError. Source iterator failures
propagate. Optional SDK setup and low-level tools can also raise native errors.
