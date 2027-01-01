"""Upload validation for documents (type, size, filename safety)."""

from pathlib import PurePath

ALLOWED_EXTENSIONS = frozenset({".pdf", ".docx", ".txt", ".md"})
MAX_UPLOAD_BYTES = 5_000_000


class UploadValidationError(ValueError):
    """Raised when an uploaded file fails validation."""


def validate_upload(filename: str, content: bytes) -> str:
    """Validate filename and content, returning the normalized lowercase extension."""
    name = PurePath(filename).name
    if not name or name in (".", "..") or "\\" in filename or "/" in filename:
        raise UploadValidationError("invalid filename")
    extension = PurePath(name).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise UploadValidationError(f"unsupported file type: {extension or 'none'}")
    if not content:
        raise UploadValidationError("empty file")
    if len(content) > MAX_UPLOAD_BYTES:
        raise UploadValidationError("file exceeds maximum size")
    if b"\x00" in content:
        raise UploadValidationError("binary null bytes not permitted")
    return extension
