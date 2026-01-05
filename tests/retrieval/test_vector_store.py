import pytest
from unittest.mock import MagicMock, patch
from core.models import DocumentChunk, RetrievalHit
from retrieval.vector_store import VectorRetriever
from langchain_core.documents import Document as LCDocument
from langchain_community.embeddings import JinaEmbeddings
from langchain_community.vectorstores import FAISS


@pytest.fixture
def sample_vector_corpus():
    chunk1 = DocumentChunk(
        id="CST-ART-10",
        norma="CST",
        articulo="10",
        estructura={},
        texto="Trabajadores. Son trabajadores los individuos que prestan servicios personales a otra persona natural o jurídica, bajo continuada dependencia o subordinación.",
        source={"nombre": "CST", "version": "1.0", "url": ""},
    )
    chunk2 = DocumentChunk(
        id="CST-ART-11",
        norma="CST",
        articulo="11",
        estructura={},
        texto="Contrato de trabajo. Es contrato de trabajo aquel por el cual una persona natural se obliga a prestar un servicio personal a otra persona natural o jurídica, bajo continuada dependencia o subordinación.",
        source={"nombre": "CST", "version": "1.0", "url": ""},
    )
    chunk3 = DocumentChunk(
        id="CST-ART-12",
        norma="CST",
        articulo="12",
        estructura={},
        texto="Representantes del empleador. Quienes ejercen funciones de dirección o administración en nombre del empleador, o lo representan, se reputan sus delegados.",
        source={"nombre": "CST", "version": "1.0", "url": ""},
    )
    return [chunk1, chunk2, chunk3]


def test_vector_retriever_search(sample_vector_corpus):
    # Mock JinaEmbeddings and FAISS to avoid actual API calls and file operations
    with patch("retrieval.vector_store.JinaEmbeddings") as MockJinaEmbeddings, patch(
        "retrieval.vector_store.FAISS"
    ) as MockFAISS:
        mock_embedding_model = MagicMock(spec=JinaEmbeddings)
        MockJinaEmbeddings.return_value = mock_embedding_model

        mock_vector_store_instance = MagicMock(spec=FAISS)
        MockFAISS.from_documents.return_value = mock_vector_store_instance

        # Configure the mocked similarity_search_with_score to return expected results
        def mock_similarity_search_with_score(query, k):
            all_mock_results = [
                (
                    LCDocument(
                        page_content=sample_vector_corpus[0].texto,
                        metadata=sample_vector_corpus[0].model_dump(),
                    ),
                    0.95,
                ),
                (
                    LCDocument(
                        page_content=sample_vector_corpus[1].texto,
                        metadata=sample_vector_corpus[1].model_dump(),
                    ),
                    0.90,
                ),
                (
                    LCDocument(
                        page_content=sample_vector_corpus[2].texto,
                        metadata=sample_vector_corpus[2].model_dump(),
                    ),
                    0.70,
                ),
            ]
            # Adjust metadata structure to match what VectorRetriever expects for reconstruction
            for doc, _ in all_mock_results:
                doc.metadata = {
                    "id": doc.metadata["id"],
                    "norma": doc.metadata["norma"],
                    "articulo": doc.metadata["articulo"],
                    "estructura": doc.metadata["estructura"],
                    "source_name": doc.metadata["source"]["nombre"],
                    "source_version": doc.metadata["source"]["version"],
                    "source_url": doc.metadata["source"]["url"],
                }
            return all_mock_results[:k]

        mock_vector_store_instance.similarity_search_with_score.side_effect = (
            mock_similarity_search_with_score
        )

        # Instantiate VectorRetriever with a dummy API key, as JinaEmbeddings is mocked
        retriever = VectorRetriever(
            corpus=sample_vector_corpus, jina_api_key="dummy_jina_key"
        )

        query = "¿Quiénes son considerados trabajadores?"
        k = 2
        hits = retriever.search(query, k)

        # Assertions
        assert len(hits) == k
        assert hits[0].chunk.id == "CST-ART-10"
        assert hits[0].score == 0.95
        assert hits[0].rank == 1
        assert hits[0].method == "vector"

        assert hits[1].chunk.id == "CST-ART-11"
        assert hits[1].score == 0.90
        assert hits[1].rank == 2
        assert hits[1].method == "vector"

        # Verify mocks were called appropriately
        MockJinaEmbeddings.assert_called_once_with(
            jina_api_key="dummy_jina_key", model_name="jina-embeddings-v3"
        )
        MockFAISS.from_documents.assert_called_once()
        mock_vector_store_instance.similarity_search_with_score.assert_called_once_with(
            query, k=k
        )
