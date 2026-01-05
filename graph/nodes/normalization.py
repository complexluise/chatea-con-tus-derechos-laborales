from graph.state import RagState


def normalize_query(state: RagState) -> RagState:
    """
    Normalizes the user's question by stripping leading/trailing whitespace.
    """
    print("--- normalizing query ---")
    question = state["question"].strip()
    return {
        **state,
        "normalized_question": question,
    }
