from dataclasses import dataclass


@dataclass
class TextChunk:
    text: str
    page: int
    chunk_id: str


def chunk_pages(pages: list[str], chunk_size: int = 1000, overlap: int = 150) -> list[TextChunk]:
    chunks: list[TextChunk] = []
    for page_number, page in enumerate(pages, start=1):
        words = page.split()
        if not words:
            continue
        start = 0
        chunk_index = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            text = " ".join(words[start:end]).strip()
            if text:
                chunks.append(TextChunk(text=text, page=page_number, chunk_id=f"p{page_number}-c{chunk_index}"))
                chunk_index += 1
            if end >= len(words):
                break
            start = max(end - overlap, start + 1)
    return chunks
