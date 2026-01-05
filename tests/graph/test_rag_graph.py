from unittest.mock import MagicMock

import pytest
from langchain_core.language_models.chat_models import BaseChatModel

from core.models import DocumentChunk, RetrievalHit, RetrievalSettings
from graph.rag_graph import RagGraph


# Custom mock class to simulate LLM response with a direct content attribute
class MockLLMResponse:
    def __init__(self, content: str):
        self.content = content


@pytest.fixture
def mock_llm():
    llm = MagicMock(spec=BaseChatModel)
    llm.invoke.return_value = MockLLMResponse(
        content=(
            "La indemnización por despido sin justa causa se calcula con base en el salario y el tiempo de servicio. [Cita: ARTICULO 64]\n\n"
            "Además, el preaviso es un factor importante. [Cita: ARTICULO 47]"
        )
    )
    return llm


# Mock data for testing
mock_retriever_hits = [
    RetrievalHit(
        chunk=DocumentChunk(
            id="1",
            norma="CST",
            articulo="64",
            estructura={},
            texto="doc1 content",
            source={"type": "test", "path": "test_path", "filename": "test_file.md"},
        ),
        score=0.9,
        rank=1,
        method="fused",
    ),
    RetrievalHit(
        chunk=DocumentChunk(
            id="2",
            norma="CST",
            articulo="47",
            estructura={},
            texto="doc2 content",
            source={"type": "test", "path": "test_path", "filename": "test_file.md"},
        ),
        score=0.8,
        rank=2,
        method="fused",
    ),
]


@pytest.fixture
def mock_hybrid_retriever():
    retriever = MagicMock()
    # Ensure retrieve returns a mutable list copy for tests that modify it
    retriever.retrieve.return_value = list(mock_retriever_hits)
    return retriever


def test_rag_graph_execution_flow_sufficient_documents(mock_hybrid_retriever, mock_llm):
    """
    Tests the basic execution flow of the RagGraph when documents are sufficient.
    It should normalize the question, retrieve documents, check sufficiency,
    and then generate an answer.
    """
    # 1. Setup
    graph_builder = RagGraph(retriever=mock_hybrid_retriever)
    app = graph_builder.build(llm=mock_llm)

    # 2. Input
    inputs = {"question": "   ¿Cuál es la indemnización por despido?   "}

    # 3. Execution
    final_state = app.invoke(inputs)

    # 4. Assertions
    mock_hybrid_retriever.retrieve.assert_called_once_with(
        "¿Cuál es la indemnización por despido?",
        RetrievalSettings(),  # Default settings
    )

    assert final_state["question"] == inputs["question"]
    assert final_state["normalized_question"] == "¿Cuál es la indemnización por despido?"
    assert len(final_state["documents"]) == 2
    assert final_state["documents"][0].chunk.id == "1"

    # Assert sufficiency check result (it's a SufficiencyResult Pydantic object)
    assert final_state["sufficiency_result"].ok is True

    # Assert generated answer and citations
    assert final_state["answer"] is not None
    assert "La indemnización por despido sin justa causa" in final_state["answer"]
    assert final_state["citations"] is not None
    assert len(final_state["citations"]) == 2
    # Citations are Citation objects now, access attributes directly
    citation_articles = {c.articulo for c in final_state["citations"]}
    assert "64" in citation_articles
    assert "47" in citation_articles


def test_rag_graph_insufficient_documents(mock_hybrid_retriever, mock_llm):
    """
    Tests the execution flow when documents are insufficient.
    The graph should terminate after the sufficiency check and not generate an answer.
    """
    # 1. Setup
    # Configure the retriever to return fewer documents than min_docs (default is 2)
    mock_hybrid_retriever.retrieve.return_value = [
        RetrievalHit(
            chunk=DocumentChunk(
                id="3",
                norma="CST",
                articulo="100",
                estructura={},
                texto="single doc",
                source={
                    "type": "test",
                    "path": "test_path",
                    "filename": "test_file.md",
                },
            ),
            score=0.7,
            rank=1,
            method="fused",
        )
    ]
    graph_builder = RagGraph(retriever=mock_hybrid_retriever)
    app = graph_builder.build(llm=mock_llm)

    # 2. Input - Use a clearly CST-related question to ensure it passes scope check
    inputs = {"question": "¿Qué dice el CST sobre la indemnización por despido?"}

    # 3. Execution
    final_state = app.invoke(inputs)

    # 4. Assertions
    assert final_state["question"] == inputs["question"]
    # The normalized question may be the same or slightly different
    assert final_state["normalized_question"] is not None
    # After rerank node, documents should still be present
    assert "documents" in final_state
    assert len(final_state["documents"]) == 1

    # Assert sufficiency check result (it's a SufficiencyResult Pydantic object)
    assert final_state["sufficiency_result"].ok is False

    # Assert that no answer or citations were generated
    assert final_state.get("answer") is None
    assert final_state.get("citations") is None
