import os
from typing import List

# Wrapper: use OpenAI if API key present, else fallback to sentence-transformers

def get_embedding_model_name():
    return os.environ.get("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except Exception:
    OPENAI_AVAILABLE = False

def embed_texts(texts: List[str]) -> List[List[float]]:
    """Return embeddings for a list of texts. Prefer OpenAI if API key is available, else local SBERT."""
    if OPENAI_AVAILABLE and os.environ.get("OPENAI_API_KEY"):
        client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        resp = client.embeddings.create(model="text-embedding-3-small", input=texts)
        return [d.embedding for d in resp.data]
    else:
        from sentence_transformers import SentenceTransformer
        model_name = get_embedding_model_name()
        model = SentenceTransformer(model_name)
        return model.encode(texts, show_progress_bar=False).tolist()
