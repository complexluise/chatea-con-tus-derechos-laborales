from typing import List, TypedDict, Optional, Dict, Any
from core.models import RetrievalHit, Citation

class RagState(TypedDict):
    """
    Represents the state of the RAG graph.

    Attributes:
        question: The initial user question.
        normalized_question: The question after normalization (e.g., reformulation).
        documents: A list of relevant document chunks retrieved from the vector store.
        sufficiency_result: Optional: The result of the sufficiency check.
        answer: Optional: The generated answer from the LLM.
        citations: Optional: A list of citations extracted from the answer.
        ui_payload: Optional: The formatted payload for UI display.
    """
    question: str
    normalized_question: str
    documents: List[RetrievalHit]
    sufficiency_result: Optional[Dict[str, Any]]
    answer: Optional[str]
    citations: Optional[List[Dict[str, Any]]]
    ui_payload: Optional[Dict[str, Any]]

