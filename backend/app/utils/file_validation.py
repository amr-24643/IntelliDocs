from fastapi import UploadFile
from pathlib import Path


async def read_upload_limited(upload: UploadFile, max_size_mb: int) -> bytes:
    max_size = max_size_mb * 1024 * 1024
    content = bytearray()
    while len(content) <= max_size:
        chunk = await upload.read(min(64 * 1024, max_size + 1 - len(content)))
        if not chunk:
            break
        content.extend(chunk)
    if len(content) > max_size:
        raise ValueError(f"PDF exceeds the {max_size_mb} MB upload limit")
    return bytes(content)


def validate_pdf_upload(filename: str, content: bytes, max_size_mb: int) -> None:
    suffix = Path(filename).suffix.lower()
    if suffix != ".pdf":
        raise ValueError("Only PDF files are accepted")
    if len(content) > max_size_mb * 1024 * 1024:
        raise ValueError(f"PDF exceeds the {max_size_mb} MB upload limit")
    if not content.startswith(b"%PDF-"):
        raise ValueError("The uploaded file is not a valid PDF")
