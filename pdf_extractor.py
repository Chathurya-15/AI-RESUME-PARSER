"""
utils/pdf_extractor.py
======================
Handles all PDF-related I/O.

Uses pdfplumber as the primary engine and falls back to PyPDF2 when
pdfplumber cannot extract usable text (e.g. some encrypted PDFs).
"""

from __future__ import annotations

import os
from typing import Tuple

# pdfplumber — robust text extraction with layout awareness
try:
    import pdfplumber
except ImportError:
    pdfplumber = None  # type: ignore[assignment]

# PyPDF2 — lightweight fallback
try:
    from PyPDF2 import PdfReader
    from PyPDF2.errors import PdfReadError
except ImportError:
    PdfReader = None  # type: ignore[assignment,misc]
    PdfReadError = Exception  # type: ignore[assignment,misc]


# ─────────────────────────────────────────────
#  PUBLIC FUNCTION
# ─────────────────────────────────────────────
def extract_text_from_pdf(filepath: str) -> Tuple[str, str]:
    """
    Extract all text from a PDF file.

    Parameters
    ----------
    filepath : str
        Absolute path to the PDF file on disk.

    Returns
    -------
    (text, error) : Tuple[str, str]
        ``text``  – the extracted plain text (empty string on failure).
        ``error`` – human-readable error message (empty string on success).
    """

    # ── Basic file checks ─────────────────────
    if not os.path.exists(filepath):
        return "", "File not found on disk."

    if os.path.getsize(filepath) == 0:
        return "", "The uploaded file is empty (0 bytes)."

    # ── Try pdfplumber first ──────────────────
    if pdfplumber is not None:
        text, error = _extract_with_pdfplumber(filepath)
        if text.strip():
            return text, ""
        # If pdfplumber returned nothing, fall through to PyPDF2
        if error:
            fallback_text, fallback_err = _extract_with_pypdf2(filepath)
            if fallback_text.strip():
                return fallback_text, ""
            return "", error  # return the original pdfplumber error

    # ── Fall back to PyPDF2 ───────────────────
    if PdfReader is not None:
        return _extract_with_pypdf2(filepath)

    return "", (
        "No PDF library available. "
        "Install pdfplumber or PyPDF2: pip install pdfplumber PyPDF2"
    )


# ─────────────────────────────────────────────
#  PRIVATE HELPERS
# ─────────────────────────────────────────────
def _extract_with_pdfplumber(filepath: str) -> Tuple[str, str]:
    """Extract text using pdfplumber."""
    try:
        pages: list[str] = []
        with pdfplumber.open(filepath) as pdf:
            if len(pdf.pages) == 0:
                return "", "The PDF contains no pages."

            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    pages.append(page_text)

        if not pages:
            return "", (
                "pdfplumber could not extract any text. "
                "This may be a scanned/image-based PDF."
            )

        # Join pages with a clear separator so section heuristics work better
        return "\n\n".join(pages), ""

    except Exception as exc:  # noqa: BLE001
        return "", f"pdfplumber error: {exc}"


def _extract_with_pypdf2(filepath: str) -> Tuple[str, str]:
    """Extract text using PyPDF2 as a fallback."""
    if PdfReader is None:
        return "", "PyPDF2 is not installed."

    try:
        reader = PdfReader(filepath)

        # Detect encrypted PDFs that cannot be read without a password
        if reader.is_encrypted:
            return "", (
                "This PDF is password-protected. "
                "Please provide an unlocked version."
            )

        if len(reader.pages) == 0:
            return "", "The PDF contains no pages."

        pages: list[str] = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                pages.append(page_text)

        if not pages:
            return "", (
                "PyPDF2 could not extract any text. "
                "This may be a scanned/image-based PDF."
            )

        return "\n\n".join(pages), ""

    except PdfReadError as exc:
        return "", f"Corrupted or invalid PDF: {exc}"
    except Exception as exc:  # noqa: BLE001
        return "", f"PyPDF2 error: {exc}"
