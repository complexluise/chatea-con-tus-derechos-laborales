from typing import Dict, Any
from graph.state import RagState
from core.models import UiPayload, Citation, RetrievalHit


def format_for_ui(state: RagState) -> RagState:
    """
    Formats the final answer, citations, and sources into a UiPayload for Streamlit.
    """
    print("--- formatting for ui ---")

    answer = state.get("answer", "")
    citations = state.get("citations", [])
    documents = state.get("documents", [])
    sufficiency_result = state.get("sufficiency_result", {})

    # Format answer based on sufficiency
    if isinstance(answer, list):
        # Handle Gemini response format
        if answer and isinstance(answer[0], dict) and "text" in answer[0]:
            answer_markdown = answer[0]["text"]
        else:
            answer_markdown = str(answer)
    else:
        answer_markdown = answer

    # If evidence was insufficient, override answer
    if not sufficiency_result.get("ok", False):
        answer_markdown = (
            f"⚠️ **Evidencia Insuficiente**\n\n"
            f"{sufficiency_result.get('reason', 'No se encontró suficiente información.')}\n\n"
            f"💡 **Sugerencia:** Intenta reformular tu pregunta o proporciona más contexto."
        )

    # Convert citations to Citation objects
    citation_objects = []
    if citations:
        for cit in citations:
            if isinstance(cit, dict):
                citation_objects.append(Citation(**cit))
            else:
                citation_objects.append(cit)

    # Create UiPayload
    ui_payload = UiPayload(
        answer_markdown=answer_markdown,
        citations=citation_objects,
        sources=documents
    )

    return {
        **state,
        "ui_payload": ui_payload.model_dump()
    }
