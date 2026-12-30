from pathlib import Path


MAX_DOCUMENT_SIZE = 100_000
MAX_DOCUMENTS = 50
CHUNK_SIZE = 800


def load_documents(knowledge_dir: str = "knowledge") -> list[dict]:
    base_dir = Path(knowledge_dir).resolve()

    if not base_dir.exists() or not base_dir.is_dir():
        raise ValueError("Knowledge directory does not exist")

    documents = []

    for path in sorted(base_dir.iterdir()):
        if path.is_symlink() or not path.is_file():
            continue

        if path.suffix.lower() != ".txt":
            continue

        if len(documents) >= MAX_DOCUMENTS:
            raise ValueError("Maximum document count exceeded")

        if path.stat().st_size > MAX_DOCUMENT_SIZE:
            raise ValueError(f"Document too large: {path.name}")

        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(f"Invalid UTF-8 document: {path.name}") from exc

        content = content.strip()

        if content:
            documents.append({
                "source": path.name,
                "content": content,
            })

    return documents


def chunk_documents(
    documents: list[dict],
    chunk_size: int = CHUNK_SIZE,
) -> list[dict]:
    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    chunks = []

    for document in documents:
        paragraphs = [
            paragraph.strip()
            for paragraph in document["content"].split("\n\n")
            if paragraph.strip()
        ]

        current_paragraphs = []
        current_length = 0

        for paragraph in paragraphs:
            if len(paragraph) > chunk_size:
                if current_paragraphs:
                    chunks.append({
                        "source": document["source"],
                        "content": "\n\n".join(current_paragraphs),
                    })
                    current_paragraphs = []
                    current_length = 0

                words = paragraph.split()
                current_words = []
                current_word_length = 0

                for word in words:
                    added_length = len(word) + (
                        1 if current_words else 0
                    )

                    if current_word_length + added_length > chunk_size:
                        chunks.append({
                            "source": document["source"],
                            "content": " ".join(current_words),
                        })
                        current_words = []
                        current_word_length = 0

                    current_words.append(word)
                    current_word_length += len(word) + (
                        1 if len(current_words) > 1 else 0
                    )

                if current_words:
                    chunks.append({
                        "source": document["source"],
                        "content": " ".join(current_words),
                    })

                continue

            added_length = len(paragraph) + (
                2 if current_paragraphs else 0
            )

            if current_length + added_length > chunk_size:
                chunks.append({
                    "source": document["source"],
                    "content": "\n\n".join(current_paragraphs),
                })
                current_paragraphs = []
                current_length = 0

            current_paragraphs.append(paragraph)
            current_length += len(paragraph) + (
                2 if len(current_paragraphs) > 1 else 0
            )

        if current_paragraphs:
            chunks.append({
                "source": document["source"],
                "content": "\n\n".join(current_paragraphs),
            })

    return chunks
