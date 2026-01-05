import pytest
from unittest.mock import MagicMock
from langchain_core.language_models.chat_models import BaseChatModel

from graph.state import RagState
from core.models import RetrievalHit, DocumentChunk, Citation
from graph.nodes.generate import generate_answer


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


@pytest.fixture
def sample_rag_state_with_documents():
    # Create a sample state that would be passed to the generate_answer node
    doc_chunk_1 = DocumentChunk(
        id="cst-47",
        norma="CST",
        articulo="47",
        estructura={},
        texto="Texto del artículo 47 sobre preaviso.",
        source={},
    )
    doc_chunk_2 = DocumentChunk(
        id="cst-64",
        norma="CST",
        articulo="64",
        estructura={},
        texto="Texto del artículo 64 sobre indemnización.",
        source={},
    )

    documents = [
        RetrievalHit(chunk=doc_chunk_1, score=0.9, rank=1, method="fused"),
        RetrievalHit(chunk=doc_chunk_2, score=0.85, rank=2, method="fused"),
    ]

    return RagState(
        question="¿Cómo se calcula la indemnización por despido?",
        normalized_question="¿Cómo se calcula la indemnización por despido?",
        documents=documents,
        sufficiency_result={"ok": True, "reason": "Sufficient", "signals": {}},
        answer=None,
        citations=None,
    )


def test_generate_answer_formats_prompt_and_parses_response(
    mock_llm, sample_rag_state_with_documents
):
    """
    Tests that the generate_answer node correctly:
    1. Formats the prompt with the context from retrieved documents.
    2. Calls the LLM with the formatted prompt.
    3. Parses the LLM's response to extract the answer and citations.
    """
    # 1. Execute the node
    result_state = generate_answer(sample_rag_state_with_documents, mock_llm)

    # 2. Assert LLM call
    # Check that the LLM was called and the prompt contains the document texts
    mock_llm.invoke.assert_called_once()
    call_args, _ = mock_llm.invoke.call_args
    prompt_messages = call_args[0].to_messages()
    system_prompt = prompt_messages[0].content
    human_prompt = prompt_messages[1].content

    assert "Texto del artículo 47" in system_prompt
    assert "Texto del artículo 64" in system_prompt
    assert "¿Cómo se calcula la indemnización por despido?" in human_prompt

    # 3. Assert final state
    assert result_state["answer"] is not None
    assert "La indemnización por despido sin justa causa" in result_state["answer"]

    assert result_state["citations"] is not None
    assert len(result_state["citations"]) == 2

    # Check that the citations were parsed correctly
    citation_articles = {c.articulo for c in result_state["citations"]}
    assert "47" in citation_articles
    assert "64" in citation_articles
