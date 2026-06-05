# lazy singleton clients - initialised once, reused across calls.

from sentence_transformers import SentenceTransformer
from astrapy import DataAPIClient
from google import genai

from rag.config import (
    ASTRA_TOKEN, ASTRA_ENDPOINT, COLLECTION_NAME,
    GEMINI_API_KEY, EMBED_MODEL
)

_embed_model = None
_collection  = None
_gemini      = None


def get_embed_model() -> SentenceTransformer:
    global _embed_model
    if _embed_model is None:
        print("[clients] Loading embedding model...")
        _embed_model = SentenceTransformer(EMBED_MODEL)
        print("[clients] Embedding model ready.")
    return _embed_model


def get_collection():
    global _collection
    if _collection is None:
        print("[clients] Connecting to AstraDB...")
        client      = DataAPIClient(ASTRA_TOKEN)
        db          = client.get_database(ASTRA_ENDPOINT, token=ASTRA_TOKEN)
        _collection = db.get_collection(COLLECTION_NAME)
        print("[clients] AstraDB connected.")
    return _collection


def get_gemini() -> genai.Client:
    global _gemini
    if _gemini is None:
        print("[clients] Initialising Gemini...")
        _gemini = genai.Client(api_key=GEMINI_API_KEY)
        print("[clients] Gemini ready.")
    return _gemini