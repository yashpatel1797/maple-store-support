from google import genai
from google.genai import types
from math import sqrt
from config import GEMINI_TIMEOUT_MS
from config import (
    EMBEDDING_DIMENSIONS,
    EMBEDDING_MODEL,
    gemini_api_key,
)
import logging

def _embed_text(text: str, task_type: str) -> list[float]:
    with genai.Client(api_key=gemini_api_key, 
            http_options=types.HttpOptions(timeout=GEMINI_TIMEOUT_MS)
        ) as client:
        logging.getLogger("uvicorn.error").info(
            "Starting Gemini embedding: model=%s",
            EMBEDDING_MODEL,
        )
        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=text,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=EMBEDDING_DIMENSIONS,
            ),
        )
    values = response.embeddings[0].values
    magnitude = sqrt(sum(value * value for value in values))
    if magnitude == 0:
        raise ValueError("Embedding magnitude is zero, cannot normalize.")
    return [value / magnitude for value in values]

def embed_document(text: str) -> list[float]:
    return _embed_text(text, task_type="RETRIEVAL_DOCUMENT")

def embed_query(text: str) -> list[float]:
    return _embed_text(text, task_type="RETRIEVAL_QUERY")

if __name__ == "__main__":
    embedding = embed_query(
        "Can I return a gift card?"
    )
    print(f"Embedding dimensions: {len(embedding)}")
    print(f"Vector magnitude: {sqrt(sum(x * x for x in embedding)):.6f}")