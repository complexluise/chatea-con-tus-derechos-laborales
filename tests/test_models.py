from pydantic import BaseModel
import pytest
from core.models import (
    ApiKeys,
    RetrievalSettings,
    DocumentChunk,
    RetrievalHit,
    Citation,
    SufficiencyResult,
)


def test_api_keys(monkeypatch):
    # Unset environment variables to ensure a clean test
    monkeypatch.setenv("JINA_API_KEY", "")
    monkeypatch.setenv("GOOGLE_API_KEY", "")
    monkeypatch.setenv("COHERE_API_KEY", "")

    # Test with no keys
    keys = ApiKeys()
    assert keys.jina_api_key is None
    assert keys.google_api_key is None
    assert keys.cohere_api_key is None

    # Test with Jina key
    keys = ApiKeys(jina_api_key="jina-key")
    assert keys.jina_api_key == "jina-key"
    assert keys.cohere_api_key is None

    # Test with Cohere key
    keys = ApiKeys(cohere_api_key="cohere-key")
    assert keys.jina_api_key is None
    assert keys.cohere_api_key == "cohere-key"

    # Test with both keys
    keys = ApiKeys(jina_api_key="jina-key", cohere_api_key="cohere-key")
    assert keys.jina_api_key == "jina-key"
    assert keys.cohere_api_key == "cohere-key"


def test_retrieval_settings():
    # Test with default settings
    settings = RetrievalSettings()
    assert settings.alpha == 0.6
    assert settings.k_vector == 20
    assert settings.k_bm25 == 20
    assert settings.k_fused == 30
    assert settings.k_final == 8
    assert settings.rrf_k == 60
    assert settings.strict_mode is False
    assert settings.use_rerank is True
    assert settings.min_docs == 2

    # Test with custom settings
    settings = RetrievalSettings(alpha=0.5, k_vector=10, strict_mode=True)
    assert settings.alpha == 0.5
    assert settings.k_vector == 10
    assert settings.strict_mode is True


def test_document_chunk():
    chunk = DocumentChunk(
        id="CST-ART-64",
        norma="CST",
        articulo="64",
        estructura={"libro": "primero", "titulo": "I"},
        texto="Contenido del articulo 64",
        source={"nombre": "CST", "version": "1.0"},
    )
    assert chunk.id == "CST-ART-64"
    assert chunk.norma == "CST"
    assert chunk.articulo == "64"


def test_retrieval_hit():
    chunk = DocumentChunk(
        id="CST-ART-64",
        norma="CST",
        articulo="64",
        estructura={"libro": "primero", "titulo": "I"},
        texto="Contenido del articulo 64",
        source={"nombre": "CST", "version": "1.0"},
    )
    hit = RetrievalHit(chunk=chunk, score=0.9, rank=1, method="vector")
    assert hit.chunk == chunk
    assert hit.score == 0.9
    assert hit.rank == 1
    assert hit.method == "vector"


def test_citation():
    citation = Citation(
        chunk_id="CST-ART-64", articulo="64", quote="Contenido del articulo 64"
    )
    assert citation.chunk_id == "CST-ART-64"
    assert citation.articulo == "64"
    assert citation.quote == "Contenido del articulo 64"


def test_sufficiency_result():
    result = SufficiencyResult(ok=True, reason="Sufficient", signals={"score": 0.9})
    assert result.ok is True
    assert result.reason == "Sufficient"
    assert result.signals == {"score": 0.9}
