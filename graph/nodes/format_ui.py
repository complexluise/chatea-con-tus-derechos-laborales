from typing import Dict, Any
from graph.state import RagState
from core.models import UiPayload, Citation, RetrievalHit


def format_for_ui(state: RagState) -> RagState:
    """
    Formats the final answer, citations, and sources into a UiPayload for Streamlit.
    Handles out-of-scope questions, insufficient evidence, and successful answers.
    """
    print("--- formatting for ui ---")

    answer = state.get("answer", "")
    citations = state.get("citations", [])
    documents = state.get("documents", [])
    sufficiency_result = state.get("sufficiency_result")
    is_in_scope = state.get("is_in_scope", True)
    scope_message = state.get("scope_message")

    # Priority 1: Check if question is out of scope
    if not is_in_scope and scope_message:
        answer_markdown = scope_message
        citations = []
        documents = []

    # Priority 2: Check if evidence was insufficient
    elif sufficiency_result and not sufficiency_result.ok:
        answer_markdown = (
            f"⚠️ **Evidencia Insuficiente**\n\n"
            f"{sufficiency_result.reason}\n\n"
            f"💡 **Sugerencia:** Intenta reformular tu pregunta o proporciona más contexto."
        )

    # Priority 3: Format successful answer
    else:
        # Format answer based on type
        if isinstance(answer, list):
            # Handle Gemini response format
            if answer and isinstance(answer[0], dict) and "text" in answer[0]:
                answer_markdown = answer[0]["text"]
            else:
                answer_markdown = str(answer)
        else:
            answer_markdown = answer

    # Create UiPayload
    ui_payload = UiPayload(
        answer_markdown=answer_markdown,
        citations=citations or [],
        sources=documents
    )

    return {
        **state,
        "ui_payload": ui_payload
    }
