import pytest
from unittest.mock import MagicMock
from core.models import DocumentChunk, RetrievalHit, RetrievalSettings
from retrieval.fusion import HybridRetriever
from retrieval.bm25 import BM25Retriever
from retrieval.vector_store import VectorRetriever


@pytest.fixture
def sample_chunks():
    chunk1 = DocumentChunk(
        id="CST-ART-1",
        norma="CST",
        articulo="1",
        estructura={},
        texto="texto uno",
        source={},
    )
    chunk2 = DocumentChunk(
        id="CST-ART-2",
        norma="CST",
        articulo="2",
        estructura={},
        texto="texto dos",
        source={},
    )
    chunk3 = DocumentChunk(
        id="CST-ART-3",
        norma="CST",
        articulo="3",
        estructura={},
        texto="texto tres",
        source={},
    )
    chunk4 = DocumentChunk(
        id="CST-ART-4",
        norma="CST",
        articulo="4",
        estructura={},
        texto="texto cuatro",
        source={},
    )
    return [chunk1, chunk2, chunk3, chunk4]


def test_hybrid_retriever_retrieve(sample_chunks):
    mock_bm25_retriever = MagicMock(spec=BM25Retriever)
    mock_vector_retriever = MagicMock(spec=VectorRetriever)

    # Mock results for BM25 (higher rank means lower relevance, but higher score is better)
    bm25_hits = [
        RetrievalHit(chunk=sample_chunks[0], score=0.8, rank=1, method="bm25"),
        RetrievalHit(chunk=sample_chunks[2], score=0.6, rank=2, method="bm25"),
        RetrievalHit(chunk=sample_chunks[1], score=0.5, rank=3, method="bm25"),
    ]

    # Mock results for Vector (higher rank means lower relevance, but higher score is better)
    vector_hits = [
        RetrievalHit(chunk=sample_chunks[1], score=0.9, rank=1, method="vector"),
        RetrievalHit(chunk=sample_chunks[0], score=0.7, rank=2, method="vector"),
        RetrievalHit(chunk=sample_chunks[3], score=0.5, rank=3, method="vector"),
    ]

    mock_bm25_retriever.search.return_value = bm25_hits
    mock_vector_retriever.search.return_value = vector_hits

    settings = RetrievalSettings(alpha=0.5, k_vector=3, k_bm25=3, k_fused=3, rrf_k=60)
    hybrid_retriever = HybridRetriever(
        bm25_retriever=mock_bm25_retriever,
        vector_retriever=mock_vector_retriever,
        corpus=sample_chunks,  # Corpus is needed for BM25Retriever init but not directly for HybridRetriever logic here with mocks
    )

    query = "some query"
    fused_hits = hybrid_retriever.retrieve(query, settings)

    # Assertions
    assert len(fused_hits) == settings.k_fused
    assert fused_hits[0].chunk.id == "CST-ART-1"  # Expect chunk1 to be highest ranked
    assert fused_hits[0].method == "fused"
    assert fused_hits[0].rank == 1

    assert fused_hits[1].chunk.id == "CST-ART-2"  # Expect chunk2 to be second highest
    assert fused_hits[1].method == "fused"
    assert fused_hits[1].rank == 2

    # Verify that the search methods of the underlying retrievers were called
    mock_bm25_retriever.search.assert_called_once_with(query, k=settings.k_bm25)
    mock_vector_retriever.search.assert_called_once_with(query, k=settings.k_vector)

    # Test with alpha = 1 (favoring vector retriever)
    settings_vector_favored = RetrievalSettings(
        alpha=1.0, k_vector=3, k_bm25=3, k_fused=3, rrf_k=60
    )
    fused_hits_vector_favored = hybrid_retriever.retrieve(
        query, settings_vector_favored
    )
    assert (
        fused_hits_vector_favored[0].chunk.id == "CST-ART-2"
    )  # chunk2 should be ranked higher due to vector preference

    # Test with alpha = 0 (favoring bm25 retriever)
    settings_bm25_favored = RetrievalSettings(
        alpha=0.0, k_vector=3, k_bm25=3, k_fused=3, rrf_k=60
    )
    fused_hits_bm25_favored = hybrid_retriever.retrieve(query, settings_bm25_favored)
    assert (
        fused_hits_bm25_favored[0].chunk.id == "CST-ART-1"
    )  # chunk1 should be ranked higher due to bm25 preference
