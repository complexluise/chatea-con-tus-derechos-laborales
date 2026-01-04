from typing import List, TypedDict
from core.models import DocumentChunk, RetrievalHit

class RagState(TypedDict):
    """
    Represents the state of the RAG graph.

    Attributes:
        question: The initial user question.
        normalized_question: The question after normalization (e.g., reformulation).
        documents: A list of relevant document chunks retrieved from the vector store.
    """
    question: str
    normalized_question: str
    documents: List[RetrievalHit]
