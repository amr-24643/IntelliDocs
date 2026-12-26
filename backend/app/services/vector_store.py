from app.config import get_settings
from app.services.embedding_service import embed_text, embed_texts
from app.services.text_chunker import TextChunk


class VectorStoreError(RuntimeError):
    pass


def _get_collection(document_id: int, user_id: int):
    import chromadb
    from chromadb.config import Settings as ChromaSettings

    settings = get_settings()
    client = chromadb.PersistentClient(
        path=settings.chroma_persist_directory,
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    collection_name = f"document_{document_id}_user_{user_id}"
    return client, client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )


def index_document(document_id: int, user_id: int, chunks: list[TextChunk]) -> int:
    if not chunks:
        return 0
    _client, collection = _get_collection(document_id, user_id)
    embeddings = embed_texts([chunk.text for chunk in chunks])
    collection.add(
        ids=[f"{document_id}:{chunk.chunk_id}" for chunk in chunks],
        embeddings=embeddings,
        documents=[chunk.text for chunk in chunks],
        metadatas=[
            {"document_id": document_id, "user_id": user_id, "page": chunk.page, "chunk_id": chunk.chunk_id}
            for chunk in chunks
        ],
    )
    return len(chunks)


def search_document(document_id: int, user_id: int, question: str, limit: int = 5) -> list[dict]:
    try:
        _client, collection = _get_collection(document_id, user_id)
        collection_count = collection.count()
        if collection_count == 0:
            return []
        result = collection.query(
            query_embeddings=[embed_text(question)],
            n_results=min(limit, collection_count),
            where={"$and": [{"document_id": document_id}, {"user_id": user_id}]},
        )
    except Exception as exc:
        raise VectorStoreError("Unable to search the document index") from exc
    hits = []
    for index, chunk_id in enumerate(result.get("ids", [[]])[0]):
        distance = result.get("distances", [[]])[0][index]
        similarity = 1 - distance
        metadata = result.get("metadatas", [[]])[0][index]
        if similarity < 0.42:
            continue
        hits.append({
            "text": result["documents"][0][index],
            "page": int(metadata["page"]),
            "chunk_id": metadata["chunk_id"],
            "similarity": similarity,
        })
    return hits


def delete_document_vectors(document_id: int, user_id: int) -> None:
    try:
        client, collection = _get_collection(document_id, user_id)
        client.delete_collection(collection.name)
    except Exception as exc:
        raise VectorStoreError("Unable to delete the document index") from exc
