from pypdf import PdfReader


def load_pdf_text(pdf_path: str) -> str:
    """
    Extract text from a PDF file.

    Args:
        pdf_path: Path of the uploaded PDF.

    Returns:
        Extracted text as a single string.
    """

    reader = PdfReader(pdf_path)
    pages_text = []

    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages_text.append(text)

    return "\n\n".join(pages_text)