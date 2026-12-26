import re
from dataclasses import dataclass

import fitz


@dataclass
class ExtractedDocument:
    text: str
    pages: list[str]
    page_count: int
    word_count: int


def clean_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_pdf(file_path: str) -> ExtractedDocument:
    document = fitz.open(file_path)
    pages = [clean_text(page.get_text("text")) for page in document]
    document.close()
    text = "\n\n".join(f"\n[PAGE {i}]\n{page}" for i, page in enumerate(pages, start=1))
    return ExtractedDocument(
        text=clean_text(text),
        pages=pages,
        page_count=len(pages),
        word_count=sum(len(page.split()) for page in pages),
    )
