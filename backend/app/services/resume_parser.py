import pymupdf


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extract text from an uploaded PDF resume.
    """

    try:
        pdf_document = pymupdf.open(
            stream=file_bytes,
            filetype="pdf"
        )

        extracted_text = ""

        for page in pdf_document:
            extracted_text += page.get_text() + "\n"

        pdf_document.close()

        if not extracted_text.strip():
            raise ValueError(
                "No readable text found in PDF."
            )

        return extracted_text.strip()

    except Exception as error:
        raise ValueError(
            f"Resume extraction failed: {error}"
        ) from error