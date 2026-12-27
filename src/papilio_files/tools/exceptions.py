"""Public messages are independent of potentially sensitive native diagnostics."""


class FilesExc(Exception):
    message = "File operation failed."

    def __init__(self, *, operation: str | None = None, native_code: int | str | None = None):
        super().__init__(self.message)
        self.operation = operation
        self.native_code = native_code


class StorageExc(FilesExc):
    message = "Storage operation failed."

    def __init__(
        self,
        *,
        backend: str,
        operation: str,
        key: str | None = None,
        bucket: str | None = None,
        native_code: int | str | None = None,
        request_id: str | None = None,
        part_number: int | None = None,
    ):
        super().__init__(operation=operation, native_code=native_code)
        self.backend = backend
        self.key = key
        self.bucket = bucket
        self.request_id = request_id
        self.part_number = part_number


class ValidationExc(FilesExc):
    message = "File rejected."


class FileTooLargeExc(ValidationExc):
    message = "File size limit exceeded."

    def __init__(self, limit: int):
        super().__init__(operation="size")
        self.limit = limit


class FileTypeExc(ValidationExc):
    message = "Unsupported file type."

    def __init__(self, mime_type: str):
        super().__init__(operation="type")
        self.mime_type = mime_type


class AlreadyExistsExc(StorageExc):
    message = "Destination exists."


class NotFoundExc(StorageExc):
    message = "File or directory not found."


class PermissionExc(StorageExc):
    message = "Access denied."


class ConnectionExc(StorageExc):
    message = "Storage connection failed."


class TimeoutExc(StorageExc):
    message = "Storage timeout."


class CapacityExc(StorageExc):
    message = "Insufficient storage space."


class MultipartExc(StorageExc):
    message = "Multipart operation failed."


class ChecksumExc(ValidationExc):
    message = "Checksum mismatch."


class ArchiveExc(FilesExc):
    message = "Archive operation failed."


class ConversionExc(FilesExc):
    message = "Conversion failed."


class EncryptionExc(FilesExc):
    message = "File encryption or decryption failed."


class MetadataExc(FilesExc):
    message = "Could not read metadata."


class FileTooSmallExc(ValidationExc):
    message = "File is too small."

    def __init__(self, limit: int):
        super().__init__(operation="size")
        self.limit = limit


class FilePropertyExc(ValidationExc):
    message = "File property outside allowed range."

    def __init__(self, property: str, value: int | float | str | None, limit: int | float | str):
        super().__init__(operation=property)
        self.value = value
        self.limit = limit


class ObjectChangedExc(StorageExc):
    message = "The source changed during transfer."
