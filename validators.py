"""
utils/validators.py
===================
Input validation helpers run before any parsing begins.

Checks performed:
  - File object is not None
  - File size is within the allowed limit
  - File has a .pdf extension
  - File magic bytes confirm it is a real PDF (not a renamed file)
"""

from __future__ import annotations

from typing import Tuple

# Maximum allowed upload size: 10 MB
_MAX_FILE_SIZE_BYTES: int = 10 * 1024 * 1024

# Real PDF files start with the magic bytes: %PDF-
_PDF_MAGIC: bytes = b"%PDF-"


def validate_pdf_file(uploaded_file) -> Tuple[bool, str]:
    """
    Validate an uploaded file object (Streamlit ``UploadedFile``).

    Parameters
    ----------
    uploaded_file : streamlit.runtime.uploaded_file_manager.UploadedFile
        The file object returned by ``st.file_uploader``.

    Returns
    -------
    (is_valid, error_message) : Tuple[bool, str]
        ``is_valid``      – True if all checks pass.
        ``error_message`` – Descriptive message if invalid, else "".
    """

    # ── Guard: file object must exist ─────────
    if uploaded_file is None:
        return False, "No file was uploaded."

    # ── Check filename extension ──────────────
    filename: str = uploaded_file.name or ""
    if not filename.lower().endswith(".pdf"):
        return (
            False,
            f"'{filename}' does not appear to be a PDF. "
            "Please upload a file with a .pdf extension.",
        )

    # ── Check file size ───────────────────────
    # ``uploaded_file.size`` is available in Streamlit 1.x+
    file_size: int = getattr(uploaded_file, "size", 0)
    if file_size == 0:
        # If .size attribute is missing, try reading and measuring
        content = uploaded_file.read()
        uploaded_file.seek(0)  # Reset pointer for downstream readers
        file_size = len(content)

    if file_size == 0:
        return False, "The uploaded file is empty (0 bytes)."

    if file_size > _MAX_FILE_SIZE_BYTES:
        size_mb = file_size / (1024 * 1024)
        return (
            False,
            f"File size ({size_mb:.1f} MB) exceeds the 10 MB limit. "
            "Please upload a smaller PDF.",
        )

    # ── Check magic bytes (PDF signature) ─────
    # Read the first 5 bytes then reset the stream pointer
    try:
        header: bytes = uploaded_file.read(5)
        uploaded_file.seek(0)  # Always reset so downstream code can read the full file
    except Exception as exc:  # noqa: BLE001
        return False, f"Could not read file header: {exc}"

    if header != _PDF_MAGIC:
        return (
            False,
            "The file does not appear to be a valid PDF "
            "(magic bytes mismatch). It may be corrupted or renamed.",
        )

    return True, ""
