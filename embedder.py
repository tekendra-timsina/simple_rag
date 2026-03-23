import os
from sentence_transformers import SentenceTransformer

# Set to "1" after the model has been downloaded once to block HF network calls
os.environ.setdefault("HF_HUB_OFFLINE", "0")

MODEL_NAME = "mixedbread-ai/mxbai-embed-large-v1"

# Prefix required by mxbai-embed-large-v1 for retrieval queries only
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

_model: SentenceTransformer | None = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def embed_documents(texts: list[str]) -> list[list[float]]:
    """Embed document/chunk texts (no prefix needed)."""
    model = get_model()
    vectors = model.encode(texts, normalize_embeddings=True)
    return vectors.tolist()


def embed_query(query: str) -> list[float]:
    """Embed a user query with the retrieval prefix."""
    model = get_model()
    vector = model.encode(QUERY_PREFIX + query, normalize_embeddings=True)
    return vector.tolist()
