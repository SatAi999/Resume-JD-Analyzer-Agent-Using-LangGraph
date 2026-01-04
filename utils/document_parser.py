"""
Utility functions for document parsing
Supports PDF, DOCX, and TXT formats
"""

import io
from typing import Optional
from pathlib import Path

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    from docx import Document
except ImportError:
    Document = None


def extract_text_from_pdf(file_content: bytes) -> str:
    """
    Extract text from PDF file
    
    Args:
        file_content: PDF file content as bytes
        
    Returns:
        Extracted text as string
    """
    if PyPDF2 is None:
        raise ImportError("PyPDF2 not installed. Install with: pip install PyPDF2")
    
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        raise ValueError(f"Failed to extract text from PDF: {str(e)}")


def extract_text_from_docx(file_content: bytes) -> str:
    """
    Extract text from DOCX file
    
    Args:
        file_content: DOCX file content as bytes
        
    Returns:
        Extracted text as string
    """
    if Document is None:
        raise ImportError("python-docx not installed. Install with: pip install python-docx")
    
    try:
        doc = Document(io.BytesIO(file_content))
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text.strip()
    except Exception as e:
        raise ValueError(f"Failed to extract text from DOCX: {str(e)}")


def extract_text_from_txt(file_content: bytes) -> str:
    """
    Extract text from TXT file
    
    Args:
        file_content: TXT file content as bytes
        
    Returns:
        Extracted text as string
    """
    try:
        # Try UTF-8 first, fallback to Latin-1
        try:
            return file_content.decode('utf-8').strip()
        except UnicodeDecodeError:
            return file_content.decode('latin-1').strip()
    except Exception as e:
        raise ValueError(f"Failed to extract text from TXT: {str(e)}")


def parse_document(file_content: bytes, filename: str) -> str:
    """
    Parse document based on file extension
    
    Args:
        file_content: File content as bytes
        filename: Original filename with extension
        
    Returns:
        Extracted text as string
        
    Raises:
        ValueError: If file format is unsupported or parsing fails
    """
    file_extension = Path(filename).suffix.lower().lstrip('.')
    
    parsers = {
        'pdf': extract_text_from_pdf,
        'docx': extract_text_from_docx,
        'txt': extract_text_from_txt,
    }
    
    parser = parsers.get(file_extension)
    if parser is None:
        raise ValueError(
            f"Unsupported file format: {file_extension}. "
            f"Supported formats: {', '.join(parsers.keys())}"
        )
    
    text = parser(file_content)
    
    if not text or len(text.strip()) < 10:
        raise ValueError(f"Extracted text is too short or empty. Please check the {file_extension.upper()} file.")
    
    return text


def validate_file_size(file_content: bytes, max_size_mb: int = 10) -> bool:
    """
    Validate file size
    
    Args:
        file_content: File content as bytes
        max_size_mb: Maximum allowed file size in MB
        
    Returns:
        True if valid, raises ValueError otherwise
    """
    size_mb = len(file_content) / (1024 * 1024)
    if size_mb > max_size_mb:
        raise ValueError(
            f"File too large: {size_mb:.2f}MB. Maximum allowed: {max_size_mb}MB"
        )
    return True
