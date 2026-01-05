"""
Tests for the rerank node that uses Cohere for reranking retrieved documents.
"""

from unittest.mock import MagicMock, Mock, patch

import pytest

from core.models import ApiKeys, DocumentChunk, RetrievalHit, RetrievalSettings
from graph.nodes.rerank import rerank_documents
from graph.state import RagState


@pytest.fixture
def sample_chunks():
    """Create sample document chunks for testing."""
    return [
        DocumentChunk(
            id="chunk-1",
            norma="CST",
            articulo="64",
            estructura={"libro": "1", "titulo": "1", "capitulo": "1"},
            texto="Texto sobre contrato de trabajo.",
            source={"file": "cst.md"},
        ),
        DocumentChunk(
            id="chunk-2",
            norma="CST",
            articulo="127",
            estructura={"libro": "1", "titulo": "2", "capitulo": "1"},
            texto="Texto sobre jornada laboral.",
            source={"file": "cst.md"},
        ),
        DocumentChunk(
            id="chunk-3",
            norma="CST",
            articulo="186",
            estructura={"libro": "1", "titulo": "3", "capitulo": "1"},
            texto="Texto sobre salario mínimo.",
            source={"file": "cst.md"},
        ),
    ]


@pytest.fixture
def sample_hits(sample_chunks):
    """Create sample retrieval hits."""
    return [
        RetrievalHit(chunk=sample_chunks[0], score=0.85, rank=1, method="fused"),
        RetrievalHit(chunk=sample_chunks[1], score=0.72, rank=2, method="fused"),
        RetrievalHit(chunk=sample_chunks[2], score=0.68, rank=3, method="fused"),
    ]


@pytest.fixture
def sample_state(sample_hits):
    """Create a sample RAG state."""
    return RagState(
        question="¿Qué es un contrato de trabajo?",
        normalized_question="¿Qué es un contrato de trabajo?",
        is_in_scope=True,
        scope_message=None,
        documents=sample_hits,
        sufficiency_result=None,
        answer=None,
        citations=None,
        ui_payload=None,
    )


class TestRerankDocuments:
    """Tests for the rerank_documents node."""

    def test_rerank_with_valid_cohere_key(self, sample_state, sample_chunks):
        """Test reranking with a valid Cohere API key."""
        # Mock the Cohere client
        mock_cohere_client = MagicMock()
        mock_result = Mock()

        # Simulate Cohere returning reranked results in different order
        # Cohere returns results with 'index' pointing to original position
        mock_result.results = [
            Mock(index=2, relevance_score=0.95),  # chunk-3 now most relevant
            Mock(index=0, relevance_score=0.88),  # chunk-1 second
            Mock(index=1, relevance_score=0.75),  # chunk-2 third
        ]
        mock_cohere_client.rerank.return_value = mock_result

        with patch("graph.nodes.rerank.cohere.Client", return_value=mock_cohere_client):
            api_keys = ApiKeys(cohere_api_key="test-key")
            settings = RetrievalSettings(use_rerank=True, k_final=3)

            result = rerank_documents(sample_state, api_keys, settings)

        # Verify state was updated
        assert "documents" in result
        reranked_hits = result["documents"]

        # Should have same number of documents
        assert len(reranked_hits) == 3

        # Check that order changed based on Cohere scores
        assert reranked_hits[0].chunk.id == "chunk-3"  # Now first
        assert reranked_hits[1].chunk.id == "chunk-1"  # Now second
        assert reranked_hits[2].chunk.id == "chunk-2"  # Now third

        # Check that method was updated to "reranked"
        assert all(hit.method == "reranked" for hit in reranked_hits)

        # Check that scores were updated from Cohere
        assert reranked_hits[0].score == 0.95
        assert reranked_hits[1].score == 0.88
        assert reranked_hits[2].score == 0.75

        # Check that ranks were updated
        assert reranked_hits[0].rank == 1
        assert reranked_hits[1].rank == 2
        assert reranked_hits[2].rank == 3

    def test_rerank_truncates_to_k_final(self, sample_state):
        """Test that reranking truncates results to k_final."""
        mock_cohere_client = MagicMock()
        mock_result = Mock()
        # Cohere API respects top_n parameter, so only return 2 results
        mock_result.results = [
            Mock(index=2, relevance_score=0.95),
            Mock(index=0, relevance_score=0.88),
        ]
        mock_cohere_client.rerank.return_value = mock_result

        with patch("graph.nodes.rerank.cohere.Client", return_value=mock_cohere_client):
            api_keys = ApiKeys(cohere_api_key="test-key")
            settings = RetrievalSettings(use_rerank=True, k_final=2)  # Only keep top 2

            result = rerank_documents(sample_state, api_keys, settings)

        reranked_hits = result["documents"]
        assert len(reranked_hits) == 2  # Truncated to k_final
        assert reranked_hits[0].chunk.id == "chunk-3"
        assert reranked_hits[1].chunk.id == "chunk-1"

    def test_rerank_disabled_returns_original(self, sample_state):
        """Test that when use_rerank=False, original documents are returned."""
        api_keys = ApiKeys(cohere_api_key="test-key")
        settings = RetrievalSettings(use_rerank=False)

        result = rerank_documents(sample_state, api_keys, settings)

        # Should return original documents unchanged
        assert result["documents"] == sample_state["documents"]

        # Original methods should be preserved
        assert result["documents"][0].method == "fused"

    def test_rerank_without_cohere_key_returns_original(self, sample_state):
        """Test fallback when Cohere API key is not provided."""
        api_keys = ApiKeys(cohere_api_key=None)
        settings = RetrievalSettings(use_rerank=True)

        result = rerank_documents(sample_state, api_keys, settings)

        # Should return original documents unchanged (fallback)
        assert result["documents"] == sample_state["documents"]
        assert result["documents"][0].method == "fused"

    def test_rerank_api_error_fallback(self, sample_state):
        """Test fallback behavior when Cohere API raises an error."""
        mock_cohere_client = MagicMock()
        mock_cohere_client.rerank.side_effect = Exception("API Error")

        with patch("graph.nodes.rerank.cohere.Client", return_value=mock_cohere_client):
            api_keys = ApiKeys(cohere_api_key="test-key")
            settings = RetrievalSettings(use_rerank=True)

            result = rerank_documents(sample_state, api_keys, settings)

        # Should return original documents on error (graceful fallback)
        assert result["documents"] == sample_state["documents"]
        assert result["documents"][0].method == "fused"

    def test_rerank_with_empty_documents(self):
        """Test reranking with no documents."""
        state = RagState(
            question="Test question",
            normalized_question="Test question",
            is_in_scope=True,
            scope_message=None,
            documents=[],
            sufficiency_result=None,
            answer=None,
            citations=None,
            ui_payload=None,
        )

        api_keys = ApiKeys(cohere_api_key="test-key")
        settings = RetrievalSettings(use_rerank=True)

        result = rerank_documents(state, api_keys, settings)

        # Should return empty list
        assert result["documents"] == []

    def test_rerank_preserves_chunk_data(self, sample_state):
        """Test that reranking preserves all chunk data."""
        mock_cohere_client = MagicMock()
        mock_result = Mock()
        mock_result.results = [
            Mock(index=0, relevance_score=0.95),
        ]
        mock_cohere_client.rerank.return_value = mock_result

        with patch("graph.nodes.rerank.cohere.Client", return_value=mock_cohere_client):
            api_keys = ApiKeys(cohere_api_key="test-key")
            settings = RetrievalSettings(use_rerank=True, k_final=1)

            result = rerank_documents(sample_state, api_keys, settings)

        reranked_hit = result["documents"][0]
        original_chunk = sample_state["documents"][0].chunk

        # Verify all chunk fields are preserved
        assert reranked_hit.chunk.id == original_chunk.id
        assert reranked_hit.chunk.norma == original_chunk.norma
        assert reranked_hit.chunk.articulo == original_chunk.articulo
        assert reranked_hit.chunk.estructura == original_chunk.estructura
        assert reranked_hit.chunk.texto == original_chunk.texto
        assert reranked_hit.chunk.source == original_chunk.source
