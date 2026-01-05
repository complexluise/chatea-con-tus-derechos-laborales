from typing import List, TypedDict, Optional, Dict, Any
from core.models import RetrievalHit, Citation, SufficiencyResult, UiPayload


class RagState(TypedDict):
    """
    Represents the state of the RAG graph.

    Attributes:
        question: The initial user question.
        normalized_question: The question after normalization (e.g., reformulation).
        is_in_scope: Whether the question is related to Colombian labor law (CST).
        scope_message: Message to show when question is out of scope.
        documents: A list of relevant document chunks retrieved from the vector store.
        sufficiency_result: Optional: The result of the sufficiency check (SufficiencyResult).
        answer: Optional: The generated answer from the LLM.
        citations: Optional: A list of Citation objects extracted from the answer.
        ui_payload: Optional: The formatted payload for UI display (UiPayload).
    """

    question: str
    normalized_question: str
    is_in_scope: bool
    scope_message: Optional[str]
    documents: List[RetrievalHit]
    sufficiency_result: Optional[SufficiencyResult]
    answer: Optional[str]
    citations: Optional[List[Citation]]
    ui_payload: Optional[UiPayload]
