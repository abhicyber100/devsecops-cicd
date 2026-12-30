import re

from app.rag.documents import load_documents, chunk_documents
from app.rag.security import validate_retrieved_content


STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "what", "which", "who", "where", "when", "why",
    "how", "do", "does", "did", "can", "could",
    "should", "would", "will", "shall",
    "to", "of", "in", "on", "at", "for", "from",
    "with", "by", "and", "or", "but", "as",
    "be", "been", "being", "it", "its",
    "i", "you", "we", "they", "he", "she",
    "me", "my", "your", "our", "their",
}


def tokenize(text: str) -> set[str]:
    words = set(re.findall(r"\b[a-zA-Z0-9_-]+\b", text.lower()))
    return words - STOP_WORDS


def retrieve(
    query: str,
    knowledge_dir: str = "knowledge",
    top_k: int = 3,
) -> list[dict]:
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be positive")

    query_terms = tokenize(query)

    if not query_terms:
        return []

    documents = load_documents(knowledge_dir)
    chunks = chunk_documents(documents)

    results = []

    for index, chunk in enumerate(chunks):
        # Reject suspicious retrieved content before returning it.
        validate_retrieved_content(chunk["content"])

        chunk_terms = tokenize(chunk["content"])
        matched_terms = query_terms.intersection(chunk_terms)

        if matched_terms:
            results.append({
                **chunk,
                "score": len(matched_terms),
                "matched_terms": sorted(matched_terms),
                "chunk_index": index,
            })

    results.sort(
        key=lambda item: (
            -item["score"],
            item["chunk_index"],
        )
    )

    return results[:top_k]
