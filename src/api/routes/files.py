"""File upload and text extraction routes."""

import io
from typing import Optional

import structlog
from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

logger = structlog.get_logger(__name__)

router = APIRouter(prefix="/v1/files", tags=["Files"])


class TextExtractionResponse(BaseModel):
    """Response from text extraction."""

    filename: str
    content_type: str
    text: str
    character_count: int
    word_count: int


SUPPORTED_TYPES = {
    "text/plain": "txt",
    "text/markdown": "md",
    "text/csv": "csv",
    "application/pdf": "pdf",
    "application/json": "json",
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


def extract_text_from_pdf(file_content: bytes) -> str:
    """Extract text from PDF file."""
    try:
        from PyPDF2 import PdfReader

        pdf_reader = PdfReader(io.BytesIO(file_content))
        text_parts = []

        for page_num, page in enumerate(pdf_reader.pages):
            page_text = page.extract_text()
            if page_text:
                text_parts.append(f"--- Page {page_num + 1} ---\n{page_text}")

        return "\n\n".join(text_parts)
    except ImportError:
        raise HTTPException(
            status_code=500,
            detail="PDF extraction not available. Install PyPDF2: pip install PyPDF2",
        )
    except Exception as e:
        logger.error("PDF extraction failed", error=str(e))
        raise HTTPException(
            status_code=400,
            detail=f"Failed to extract text from PDF: {str(e)}",
        )


def extract_text_from_file(content: bytes, content_type: str, filename: str) -> str:
    """Extract text from uploaded file based on content type."""
    # Handle PDF files
    if content_type == "application/pdf" or filename.lower().endswith(".pdf"):
        return extract_text_from_pdf(content)

    # Handle text-based files
    try:
        # Try UTF-8 first
        return content.decode("utf-8")
    except UnicodeDecodeError:
        try:
            # Fall back to latin-1
            return content.decode("latin-1")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Unable to decode file content. Ensure the file is text-based.",
            )


@router.post("/extract-text", response_model=TextExtractionResponse)
async def extract_text(
    file: UploadFile = File(..., description="File to extract text from"),
) -> TextExtractionResponse:
    """
    Extract text from an uploaded file.

    Supports:
    - PDF files (.pdf)
    - Plain text files (.txt)
    - Markdown files (.md)
    - CSV files (.csv)
    - JSON files (.json)

    Maximum file size: 10MB
    """
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    # Read file content
    content = await file.read()

    # Check file size
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {MAX_FILE_SIZE // (1024 * 1024)}MB",
        )

    # Determine content type
    content_type = file.content_type or "application/octet-stream"
    filename = file.filename

    # Check if supported
    is_supported = (
        content_type in SUPPORTED_TYPES
        or filename.lower().endswith((".pdf", ".txt", ".md", ".csv", ".json"))
    )

    if not is_supported:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {content_type}. Supported types: PDF, TXT, MD, CSV, JSON",
        )

    logger.info(
        "Extracting text from file",
        filename=filename,
        content_type=content_type,
        size=len(content),
    )

    # Extract text
    text = extract_text_from_file(content, content_type, filename)

    # Calculate stats
    word_count = len(text.split())

    logger.info(
        "Text extraction complete",
        filename=filename,
        characters=len(text),
        words=word_count,
    )

    return TextExtractionResponse(
        filename=filename,
        content_type=content_type,
        text=text,
        character_count=len(text),
        word_count=word_count,
    )
