import pytest
from typing import List, Dict, Any
from graph.state import RagState
from core.models import RetrievalHit, DocumentChunk, RetrievalSettings
from graph.nodes.sufficiency import sufficiency_checker

@pytest.fixture
def default_retrieval_settings():
    return RetrievalSettings(min_docs=2)

@pytest.fixture
def create_rag_state():
    def _create_rag_state(documents: List[RetrievalHit]) -> RagState:
        return RagState(
            question="test question",
            normalized_question="test question",
            documents=documents,
        )
    return _create_rag_state

@pytest.fixture
def mock_document_chunk():
    return DocumentChunk(
        id="test-id",
        norma="CST",
        articulo="1",
        estructura={
            "TITULO PRELIMINAR.": "PRINCIPIOS GENERALES."
        },
        texto="Este es un texto de prueba.",
        source={
            "type": "test",
            "path": "test_path",
            "filename": "test_file.md"
        }
    )

def test_sufficiency_ok(create_rag_state, mock_document_chunk, default_retrieval_settings):
    """
    Test case where there are enough documents, so sufficiency is OK.
    """
    documents = [
        RetrievalHit(chunk=mock_document_chunk, score=0.9, rank=1, method="vector"),
        RetrievalHit(chunk=mock_document_chunk, score=0.8, rank=2, method="bm25"),
    ]
    state = create_rag_state(documents)
    
    result_state = sufficiency_checker(state, default_retrieval_settings)
    
    assert result_state["sufficiency_result"]["ok"] is True
    assert "sufficient" in result_state["sufficiency_result"]["reason"].lower()
    assert result_state["sufficiency_result"]["signals"]["num_documents"] == 2

def test_sufficiency_not_ok_not_enough_docs(create_rag_state, mock_document_chunk, default_retrieval_settings):
    """
    Test case where there are not enough documents, so sufficiency is NOT OK.
    """
    documents = [
        RetrievalHit(chunk=mock_document_chunk, score=0.9, rank=1, method="vector"),
    ]
    state = create_rag_state(documents)
    
    result_state = sufficiency_checker(state, default_retrieval_settings)
    
    assert result_state["sufficiency_result"]["ok"] is False
    assert "not enough documents" in result_state["sufficiency_result"]["reason"].lower()
    assert result_state["sufficiency_result"]["signals"]["num_documents"] == 1

def test_sufficiency_not_ok_no_docs(create_rag_state, default_retrieval_settings):
    """
    Test case where there are no documents, so sufficiency is NOT OK.
    """
    documents = []
    state = create_rag_state(documents)
    
    result_state = sufficiency_checker(state, default_retrieval_settings)
    
    assert result_state["sufficiency_result"]["ok"] is False
    assert "no documents" in result_state["sufficiency_result"]["reason"].lower()
    assert result_state["sufficiency_result"]["signals"]["num_documents"] == 0
