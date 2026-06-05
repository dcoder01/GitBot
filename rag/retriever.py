
#Embeds the user query and retrieves top-k chunks from AstraDB.

from rag.clients import get_embed_model, get_collection
from rag.config  import TOP_K


def embed_query(query: str) -> list[float]:
    """Convert query string to embedding vector."""
    model = get_embed_model()
    return model.encode(
        query,
        normalize_embeddings=True,
        show_progress_bar=False
    ).tolist()


def retrieve(query: str, top_k: int = TOP_K) -> list[dict]:
    """
    Vector search AstraDB for the most relevant chunks.
    Deduplicates by URL — keeps highest-ranked chunk per page.

    Returns list of dicts with keys: title, url, text, chunk_index
    """
    vector     = embed_query(query)
    collection = get_collection()

    cursor = collection.find(
        {},
        sort={"$vector": vector},
        limit=top_k,
        projection={
            "title":       True,
            "url":         True,
            "text":        True,
            "chunk_index": True,
        }
    )

    chunks = list(cursor)


    seen, unique = set(), []
    for chunk in chunks:
        url = chunk.get("url", "")
        if url not in seen:
            seen.add(url)
            unique.append(chunk)

    return unique