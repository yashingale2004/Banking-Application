from io import BytesIO
from pypdf import PdfReader


def extract_document(filename, content):
    if filename.lower().endswith(".txt"):
        return content.decode("utf-8")

    if filename.lower().endswith(".pdf"):
        reader = PdfReader(BytesIO(content))

        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    raise ValueError("Only PDF and TXT files supported")
