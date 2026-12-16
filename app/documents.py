import io

from docx import Document as WordDocument
from pypdf import PdfReader

ALLOWED_EXTENSIONS = (".pdf", ".docx", ".txt")
MAX_BYTES = 2 * 1024 * 1024  # 2 MB
MAX_CHARS = 15_000  # roughly a one-to-two page document


class DocumentError(Exception):
    """A problem with the uploaded file that the user can fix."""


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if not name.endswith(ALLOWED_EXTENSIONS):
        raise DocumentError("The file must be a PDF, Word (.docx) or text (.txt) file.")
    if len(data) == 0:
        raise DocumentError("The file is empty.")
    if len(data) > MAX_BYTES:
        raise DocumentError("The file must be smaller than 2 MB.")

    try:
        if name.endswith(".txt"):
            text = data.decode("utf-8", errors="replace")
        elif name.endswith(".pdf"):
            reader = PdfReader(io.BytesIO(data))
            text = "\n\n".join(page.extract_text() or "" for page in reader.pages)
        else:  # .docx
            word = WordDocument(io.BytesIO(data))
            text = "\n\n".join(p.text for p in word.paragraphs if p.text.strip())
    except Exception:
        raise DocumentError("The file could not be read. Try saving it again or use another format.")

    if not text.strip():
        raise DocumentError("No text was found. Scanned PDFs (images of text) are not supported.")
    if len(text) > MAX_CHARS:
        raise DocumentError("The document is too long. Upload a one or two page document.")
    return text


MAX_WORDS = 200


def split_paragraphs(text: str) -> dict[int, str]:
    text = text.replace("\r\n", "\n")
    blocks = [" ".join(b.split()) for b in text.split("\n\n") if b.strip()]

    chunks: list[str] = []
    for block in blocks:
        words = block.split()
        for start in range(0, len(words), MAX_WORDS):
            chunks.append(" ".join(words[start:start + MAX_WORDS]))

    return {number: chunk for number, chunk in enumerate(chunks, start=1)}