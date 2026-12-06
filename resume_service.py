"""
resume_service.py - Document Parsing, Text Extraction & Resume Validation for Coach.AI
Supports both PDF (PyPDF2/pypdf) and DOCX (python-docx) files, detects scanned PDFs,
and prepares structured payloads for AI resume matching.
"""

import io
import re
from typing import Dict, Any, Tuple, Optional, List
import docx
import PyPDF2


class ScannedPDFException(Exception):
    """Raised when an uploaded PDF consists of scanned/raster images without selectable text."""
    pass


class InvalidResumeException(Exception):
    """Raised when an uploaded file is empty, corrupted, or not a recognized resume format."""
    pass


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extracts text from PDF bytes.
    Detects scanned PDFs (files with pages but no selectable text).
    """
    if not file_bytes or len(file_bytes) < 30:
        raise InvalidResumeException("The uploaded PDF file is empty or corrupted.")

    try:
        stream = io.BytesIO(file_bytes)
        reader = PyPDF2.PdfReader(stream)
        total_pages = len(reader.pages)

        if total_pages == 0:
            raise InvalidResumeException("The uploaded PDF does not contain any readable pages.")

        extracted_pages = []
        for i, page in enumerate(reader.pages):
            txt = page.extract_text() or ""
            if txt.strip():
                extracted_pages.append(txt.strip())

        full_text = "\n\n".join(extracted_pages).strip()

        # If pages exist but extracted text is negligible, it's a scanned/raster PDF
        if total_pages > 0 and len(full_text.split()) < 15:
            raise ScannedPDFException(
                f"Scanned PDF Detected: The uploaded document has {total_pages} page(s), but contains "
                f"only {len(full_text.split())} selectable words. This usually indicates a scanned image. "
                "Optical Character Recognition (OCR) is not configured in this environment. "
                "Please upload a standard text-based PDF or a DOCX document."
            )

        # Normalize whitespace while preserving paragraphs
        cleaned = re.sub(r"[ \t]+", " ", full_text)
        return cleaned

    except ScannedPDFException:
        raise
    except Exception as e:
        raise InvalidResumeException(f"Failed to parse PDF document: {str(e)}")


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extracts text from DOCX (Word document) bytes."""
    if not file_bytes or len(file_bytes) < 50:
        raise InvalidResumeException("The uploaded DOCX file is empty or corrupted.")

    try:
        stream = io.BytesIO(file_bytes)
        doc = docx.Document(stream)
        paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]

        # Also extract table cells
        table_texts = []
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    table_texts.append(row_text)

        full_text = "\n".join(paragraphs + table_texts).strip()

        if len(full_text.split()) < 15:
            raise InvalidResumeException("The uploaded DOCX file contains insufficient text for analysis.")

        cleaned = re.sub(r"[ \t]+", " ", full_text)
        return cleaned

    except Exception as e:
        raise InvalidResumeException(f"Failed to parse DOCX document: {str(e)}")


def parse_resume_document(file_name: str, file_bytes: bytes) -> Tuple[str, str, Dict[str, Any]]:
    """
    Dispatcher to parse resume based on file extension.
    Returns: (extracted_text, file_type, document_stats)
    """
    ext = file_name.split(".")[-1].lower() if "." in file_name else ""

    if ext == "pdf":
        text = extract_text_from_pdf(file_bytes)
        file_type = "PDF"
    elif ext in ["docx", "doc"]:
        if ext == "doc":
            raise InvalidResumeException("Legacy .doc format is not supported. Please save your resume as .docx or .pdf.")
        text = extract_text_from_docx(file_bytes)
        file_type = "DOCX"
    else:
        raise InvalidResumeException(f"Unsupported file format '.{ext}'. Supported formats are: PDF (.pdf) and Word (.docx).")

    words = text.split()
    lines = [l for l in text.split("\n") if l.strip()]

    # Extract email & phone if present
    emails = re.findall(r"[\w\.-]+@[\w\.-]+\.\w+", text)
    phones = re.findall(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", text)

    stats = {
        "word_count": len(words),
        "char_count": len(text),
        "line_count": len(lines),
        "detected_email": emails[0] if emails else None,
        "detected_phone": phones[0] if phones else None,
        "file_name": file_name,
        "file_type": file_type
    }

    return text, file_type, stats


def calculate_rubric_score(
    skills_match_score: int,       # 0 - 35
    experience_score: int,         # 0 - 25
    education_score: int,          # 0 - 15
    impact_score: int,             # 0 - 15
    formatting_score: int          # 0 - 10
) -> Tuple[int, Dict[str, int]]:
    """
    Enforces a strict transparent rubric for resume readiness:
    - Skills Match: 35 points
    - Experience & Project Depth: 25 points
    - Education & Foundations: 15 points
    - Measurable Impact & Action Verbs: 15 points
    - Structure & Formatting: 10 points
    Total: 100 points
    """
    s_skills = max(0, min(35, skills_match_score))
    s_exp = max(0, min(25, experience_score))
    s_edu = max(0, min(15, education_score))
    s_imp = max(0, min(15, impact_score))
    s_fmt = max(0, min(10, formatting_score))

    total = s_skills + s_exp + s_edu + s_imp + s_fmt
    breakdown = {
        "skills_match": s_skills,
        "experience_depth": s_exp,
        "education": s_edu,
        "measurable_impact": s_imp,
        "formatting_structure": s_fmt,
        "total_score": total
    }
    return total, breakdown
