from pathlib import Path

from core.models import (
    ApiKeys,
    Citation,
    DocumentChunk,
    RetrievalHit,
    RetrievalSettings,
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
    citation = Citation(chunk_id="CST-ART-64", articulo="64", quote="Contenido del articulo 64")
    assert citation.chunk_id == "CST-ART-64"
    assert citation.articulo == "64"
    assert citation.quote == "Contenido del articulo 64"


def test_sufficiency_result():
    result = SufficiencyResult(ok=True, reason="Sufficient", signals={"score": 0.9})
    assert result.ok is True
    assert result.reason == "Sufficient"
    assert result.signals == {"score": 0.9}


def test_api_keys_loads_from_dotenv(tmp_path, monkeypatch):
    """Test that ApiKeys loads variables from .env file when not in environment."""
    # Unset all environment variables to ensure clean test
    monkeypatch.delenv("JINA_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("COHERE_API_KEY", raising=False)

    # Create a temporary .env file
    env_file = tmp_path / ".env"
    env_file.write_text(
        "GOOGLE_API_KEY=test-google-key-from-env\n"
        "JINA_API_KEY=test-jina-key-from-env\n"
        "COHERE_API_KEY=test-cohere-key-from-env\n"
    )

    # Change to temp directory to use the .env file
    monkeypatch.chdir(tmp_path)

    # ApiKeys should load from .env file
    keys = ApiKeys()
    assert keys.google_api_key == "test-google-key-from-env"
    assert keys.jina_api_key == "test-jina-key-from-env"
    assert keys.cohere_api_key == "test-cohere-key-from-env"


def test_api_keys_env_vars_override_dotenv(tmp_path, monkeypatch):
    """Test that environment variables take precedence over .env file."""
    # Create a temporary .env file with some values
    env_file = tmp_path / ".env"
    env_file.write_text(
        "GOOGLE_API_KEY=env-file-google-key\n"
        "JINA_API_KEY=env-file-jina-key\n"
        "COHERE_API_KEY=env-file-cohere-key\n"
    )

    # Change to temp directory
    monkeypatch.chdir(tmp_path)

    # Set environment variables (these should take precedence)
    monkeypatch.setenv("GOOGLE_API_KEY", "system-env-google-key")
    monkeypatch.setenv("JINA_API_KEY", "system-env-jina-key")

    # ApiKeys should prefer system environment variables
    keys = ApiKeys()
    assert keys.google_api_key == "system-env-google-key"
    assert keys.jina_api_key == "system-env-jina-key"
    # COHERE should come from .env since not in system env
    assert keys.cohere_api_key == "env-file-cohere-key"


def test_api_keys_empty_strings_in_dotenv(tmp_path, monkeypatch):
    """Test that empty strings in .env are converted to None."""
    # Unset environment variables
    monkeypatch.delenv("JINA_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("COHERE_API_KEY", raising=False)

    # Create .env with empty strings
    env_file = tmp_path / ".env"
    env_file.write_text(
        "GOOGLE_API_KEY=\n" "JINA_API_KEY=test-jina-key\n" "COHERE_API_KEY=\n"
    )

    # Change to temp directory
    monkeypatch.chdir(tmp_path)

    # Empty strings should be converted to None
    keys = ApiKeys()
    assert keys.google_api_key is None
    assert keys.jina_api_key == "test-jina-key"
    assert keys.cohere_api_key is None
