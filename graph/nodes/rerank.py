"""
Rerank node that uses Cohere to reorder retrieved documents by relevance.
"""

from typing import Any

from core.models import ApiKeys, RetrievalHit, RetrievalSettings
from graph.state import RagState

try:
    import cohere
except ImportError:
    cohere = None


def rerank_documents(
    state: RagState, api_keys: ApiKeys, settings: RetrievalSettings
) -> dict[str, Any]:
    """
    Rerank retrieved documents using Cohere's rerank API.

    This node takes the documents from the state and reorders them based on
    semantic relevance to the normalized question using Cohere's reranking model.

    Args:
        state: The current RAG state containing documents to rerank
        api_keys: API keys including Cohere key
        settings: Retrieval settings including use_rerank flag and k_final

    Returns:
        Dictionary with updated "documents" key containing reranked hits

    Behavior:
        - If use_rerank is False, returns documents unchanged
        - If cohere_api_key is None, returns documents unchanged (fallback)
        - If Cohere API fails, returns documents unchanged (graceful fallback)
        - If reranking succeeds, returns top k_final documents with method="reranked"
        - Empty document list is handled gracefully
    """
    documents = state["documents"]
    normalized_question = state["normalized_question"]

    # Skip reranking if disabled
    if not settings.use_rerank:
        return {"documents": documents}

    # Skip reranking if no Cohere API key
    if not api_keys.cohere_api_key:
        return {"documents": documents}

    # Skip reranking if no documents
    if not documents:
        return {"documents": []}

    # Skip if cohere library not installed
    if cohere is None:
        return {"documents": documents}

    try:
        # Initialize Cohere client
        client = cohere.Client(api_keys.cohere_api_key)

        # Prepare documents for reranking
        docs_to_rerank = [hit.chunk.texto for hit in documents]

        # Call Cohere rerank API
        rerank_results = client.rerank(
            query=normalized_question,
            documents=docs_to_rerank,
            top_n=min(settings.k_final, len(documents)),
            model="rerank-multilingual-v3.0",  # Supports Spanish
        )

        # Build reranked hits
        reranked_hits = []
        for rank, result in enumerate(rerank_results.results, start=1):
            original_hit = documents[result.index]
            reranked_hit = RetrievalHit(
                chunk=original_hit.chunk,
                score=result.relevance_score,
                rank=rank,
                method="reranked",
            )
            reranked_hits.append(reranked_hit)

        return {"documents": reranked_hits}

    except Exception as e:
        # Graceful fallback: return original documents if reranking fails
        print(f"Reranking failed: {e}. Returning original documents.")
        return {"documents": documents}
