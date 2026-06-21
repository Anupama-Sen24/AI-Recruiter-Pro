"""
Text Extraction Module.

Responsible for reading binary resume files (PDF, DOCX) and returning
clean, raw text. Uses PyMuPDF as the primary PDF engine and pdfplumber
as a fallback for complex, table-heavy layouts.
"""
import os
from loguru import logger


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from a PDF file.

    Strategy:
    1. Try PyMuPDF (fitz) first — fast and reliable for most layouts.
    2. If PyMuPDF yields very little text (e.g. image-based or complex table PDF),
       fall back to pdfplumber which handles tabular data better.
    """
    text = ""

    # --- Primary: PyMuPDF ---
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(file_path)
        pages = []
        for page in doc:
            pages.append(page.get_text("text"))
        doc.close()
        text = "\n".join(pages).strip()
        logger.debug(f"PyMuPDF extracted {len(text)} characters from {file_path}")
    except Exception as e:
        logger.warning(f"PyMuPDF extraction failed for {file_path}: {e}")

    # --- Fallback: pdfplumber ---
    if len(text) < 50:
        logger.info(f"PyMuPDF yielded minimal text ({len(text)} chars), trying pdfplumber fallback.")
        try:
            import pdfplumber

            with pdfplumber.open(file_path) as pdf:
                pages = []
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        pages.append(page_text)
                text = "\n".join(pages).strip()
            logger.debug(f"pdfplumber extracted {len(text)} characters from {file_path}")
        except Exception as e:
            logger.error(f"pdfplumber extraction also failed for {file_path}: {e}")

    return text


def extract_text_from_docx(file_path: str) -> str:
    """Extract text from a DOCX file using python-docx."""
    try:
        from docx import Document

        doc = Document(file_path)
        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
        text = "\n".join(paragraphs).strip()
        logger.debug(f"python-docx extracted {len(text)} characters from {file_path}")
        return text
    except Exception as e:
        logger.error(f"DOCX extraction failed for {file_path}: {e}")
        return ""


def extract_text(file_path: str) -> str:
    """
    Dispatch text extraction to the appropriate handler based on file extension.

    Args:
        file_path: Absolute path to the resume file on disk.

    Returns:
        Raw text content of the resume.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file extension is not supported.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Resume file not found: {file_path}")

    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    elif ext == ".docx":
        return extract_text_from_docx(file_path)
    else:
        raise ValueError(f"Unsupported file extension: {ext}. Supported: .pdf, .docx")
