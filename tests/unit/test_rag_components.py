from datetime import datetime, timezone
from types import SimpleNamespace

import fitz

from app.services import query_service
from service_IA.app.chunking import split_documents
from service_IA.app.pdf_loader import extract_pdf
from service_IA.app.text_cleaner import clean_text
from service_IA.rag import rag_service
from service_IA.rag.retriever import get_retriever
from service_IA.app.embedding_model import get_embedding_model


def test_pdf_extraction_and_metadata(tmp_path):
    pdf_path = tmp_path / "guide.pdf"
    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "Irrigation guide")
    pdf.save(str(pdf_path))
    pdf.close()

    documents = extract_pdf(str(pdf_path))

    assert len(documents) == 1
    assert documents[0]["content"].strip() == "Irrigation guide"
    assert documents[0]["metadata"] == {"source": "guide.pdf", "page": 1}


def test_text_cleaning():
    assert clean_text("  Hello\n\tworld\x00  ") == "Hello world"


def test_chunking_preserves_metadata():
    chunks = split_documents(
        [{"content": "First sentence. " + ("water " * 220), "metadata": {"source": "guide.pdf", "page": 2}}]
    )

    assert len(chunks) >= 2
    assert all(chunk["metadata"]["source"] == "guide.pdf" for chunk in chunks)
    assert all("chunk_id" in chunk["metadata"] for chunk in chunks)


def test_embedding_model_is_configured(monkeypatch):
    captured = {}

    def fake_embeddings(**kwargs):
        captured.update(kwargs)
        return object()

    import service_IA.app.embedding_model as module
    monkeypatch.setattr(module, "HuggingFaceEmbeddings", fake_embeddings)

    get_embedding_model()

    assert captured["model_name"] == "sentence-transformers/all-MiniLM-L6-v2"
    assert captured["model_kwargs"] == {"device": "cpu"}
    assert captured["encode_kwargs"] == {"normalize_embeddings": True}


def test_retriever_requests_top_three(monkeypatch):
    monkeypatch.setattr(
        "service_IA.rag.retriever.get_embedding_model",
        lambda: object(),
    )
    vectorstore = SimpleNamespace(
        as_retriever=lambda **kwargs: kwargs
    )
    monkeypatch.setattr(
        "service_IA.rag.retriever.Chroma",
        lambda **kwargs: vectorstore,
    )

    result = get_retriever()

    assert result["search_type"] == "similarity"
    assert result["search_kwargs"] == {"k": 3}


def test_query_service_persists_answer(monkeypatch):
    monkeypatch.setattr(
        query_service,
        "ask_question",
        lambda question: {
            "answer": "Use drip irrigation.",
            "sources": [{"source": "guide.pdf", "page": 1}],
        },
    )

    class FakeDB:
        def __init__(self):
            self.committed = False

        def add(self, query):
            query.id = 12
            query.created_at = datetime.now(timezone.utc)

        def commit(self):
            self.committed = True

        def refresh(self, query):
            pass

    db = FakeDB()
    result = query_service.process_question(db, 3, "How should I irrigate?")

    assert db.committed
    assert result["id"] == 12
    assert result["answer"] == "Use drip irrigation."
    assert result["sources"][0]["page"] == 1


def test_rag_service_handles_no_documents(monkeypatch):
    monkeypatch.setattr(rag_service, "get_retriever", lambda: SimpleNamespace(invoke=lambda question: []))
    monkeypatch.setattr(rag_service, "get_llm", lambda: object())

    assert rag_service.ask_question("anything") == {
        "answer": "No relevant information found.",
        "sources": [],
    }
