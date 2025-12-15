from typing import List

import google.generativeai as genai

from app.core.config import settings

genai.configure(api_key=settings.GEMINI_API_KEY)


def get_text_embedding(text: str) -> List[float]:
    """
    Returns a single embedding vector for a piece of text.
    """
    model = settings.GEMINI_EMBEDDING_MODEL
    # gemini embedding API
    res = genai.embed_content(
        model=model,
        content=text,
    )
    return res["embedding"]


def get_batch_embeddings(texts: List[str]) -> List[List[float]]:
    """
    Returns embeddings for a list of texts.
    """
    model = settings.GEMINI_EMBEDDING_MODEL
    res = genai.embed_content(
        model=model,
        content=texts,
    )
    # Depending on SDK version, adjust; if this throws, fall back to per-text loop
    if isinstance(res, list):
        return [r["embedding"] for r in res]
    return [res["embedding"]]
