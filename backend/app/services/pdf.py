
from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PdfReadError


def extract_pdf_text(content: bytes) -> str:
    """
    Extract text from a PDF file.

    Args:
        content: PDF file content in bytes.

    Returns:
        Extracted text from all pages.

    Raises:
        ValueError: If the PDF is invalid, encrypted,
                    or contains no extractable text.
    """

    try:
        reader = PdfReader(BytesIO(content), strict=False)

    except PdfReadError as e:
        raise ValueError("Invalid or unreadable PDF file.") from e

    if reader.is_encrypted:
        raise ValueError("Password-protected PDF is not supported.")

    extracted_pages = []

    for page in reader.pages:
        page_text = page.extract_text() or ""
        extracted_pages.append(page_text)

    full_text = "\n".join(extracted_pages)

    # Remove unnecessary blank lines and spaces
    cleaned_text = "\n".join(
        line.strip()
        for line in full_text.splitlines()
        if line.strip()
    )

    if not cleaned_text:
        raise ValueError(
            "No extractable text found. This PDF may be scanned."
        )

    return cleaned_text
