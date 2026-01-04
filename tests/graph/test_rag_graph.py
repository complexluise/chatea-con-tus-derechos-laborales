import pytest
from unittest.mock import MagicMock
from graph.rag_graph import RagGraph
from core.models import RetrievalSettings

# Mock data for testing
mock_retriever_hits = [
    {"chunk": {"id": "1", "text": "doc1"}, "score": 0.9, "rank": 1, "method": "hybrid"},
    {"chunk": {"id": "2", "text": "doc2"}, "score": 0.8, "rank": 2, "method": "hybrid"}
]

@pytest.fixture
def mock_hybrid_retriever():
    retriever = MagicMock()
    retriever.retrieve.return_value = mock_retriever_hits
    return retriever

def test_rag_graph_execution_flow(mock_hybrid_retriever):
    """
    Tests the basic execution flow of the RagGraph.
    It should normalize the question and then retrieve documents.
    """
    # 1. Setup
    graph_builder = RagGraph(retriever=mock_hybrid_retriever)
    app = graph_builder.build()
    
    # 2. Input
    inputs = {"question": "   ¿Cuál es la indemnización por despido?   "}
    
    # 3. Execution
    final_state = app.invoke(inputs)
    
    # 4. Assertions
    # Assert that the retriever was called with the normalized question
    mock_hybrid_retriever.retrieve.assert_called_once_with(
        "¿Cuál es la indemnización por despido?",
        RetrievalSettings() # Default settings
    )
    
    # Assert that the final state contains the expected information
    assert final_state["question"] == inputs["question"]
    assert final_state["normalized_question"] == "¿Cuál es la indemnización por despido?"
    assert len(final_state["documents"]) == 2
    assert final_state["documents"][0]["chunk"]["id"] == "1"
