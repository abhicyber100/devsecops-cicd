import pytest

from app.rag.documents import load_documents, chunk_documents
from app.rag.retriever import retrieve, tokenize


def test_load_documents(tmp_path):
    (tmp_path / "security.txt").write_text(
        "DevSecOps protects applications.",
        encoding="utf-8",
    )

    documents = load_documents(str(tmp_path))

    assert len(documents) == 1
    assert documents[0]["source"] == "security.txt"


def test_ignore_non_text_files(tmp_path):
    (tmp_path / "notes.md").write_text("Ignore this file.")
    (tmp_path / "security.txt").write_text("Security testing.")

    documents = load_documents(str(tmp_path))

    assert len(documents) == 1


def test_reject_oversized_document(tmp_path):
    (tmp_path / "large.txt").write_text(
        "A" * 100_001,
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="too large"):
        load_documents(str(tmp_path))


def test_reject_invalid_chunk_size():
    with pytest.raises(ValueError):
        chunk_documents([], chunk_size=0)


def test_chunk_documents_preserve_words():
    documents = [{
        "source": "test.txt",
        "content": "alpha beta gamma delta epsilon",
    }]

    chunks = chunk_documents(documents, chunk_size=12)

    assert len(chunks) > 1
    assert all(chunk["content"].strip() for chunk in chunks)

    original_words = "alpha beta gamma delta epsilon".split()

    for chunk in chunks:
        assert all(
            word in original_words
            for word in chunk["content"].split()
        )


def test_tokenize_removes_stop_words():
    terms = tokenize("How should Kubernetes workloads be secured?")

    assert terms == {"kubernetes", "workloads", "secured"}


def test_retrieve_relevant_document(tmp_path):
    (tmp_path / "security.txt").write_text(
        "Kubernetes workloads should follow least privilege.",
        encoding="utf-8",
    )

    results = retrieve(
        "Kubernetes workloads",
        knowledge_dir=str(tmp_path),
    )

    assert results
    assert results[0]["source"] == "security.txt"
    assert "kubernetes" in results[0]["matched_terms"]


def test_reject_empty_query():
    with pytest.raises(ValueError):
        retrieve("   ")


def test_reject_invalid_top_k():
    with pytest.raises(ValueError):
        retrieve("Kubernetes", top_k=0)
