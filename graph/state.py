from typing import TypedDict

from core.models import Citation, RetrievalHit, SufficiencyResult, UiPayload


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
        answer: Optional: The full generated answer from the LLM.
        short_answer: Optional: The short, concise answer (3-6 lines).
        detailed_explanation: Optional: The detailed explanation section.
        context_suggestions: Optional: List of context questions to help user provide more info.
        citations: Optional: A list of Citation objects extracted from the answer.
        ui_payload: Optional: The formatted payload for UI display (UiPayload).
    """

    question: str
    normalized_question: str
    is_in_scope: bool
    scope_message: str | None
    documents: list[RetrievalHit]
    sufficiency_result: SufficiencyResult | None
    answer: str | None
    short_answer: str | None
    detailed_explanation: str | None
    context_suggestions: list[str] | None
    citations: list[Citation] | None
    ui_payload: UiPayload | None
