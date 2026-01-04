from graph.state import RagState
from core.models import SufficiencyResult, RetrievalSettings

def sufficiency_checker(state: RagState, settings: RetrievalSettings) -> RagState:
    """
    Checks if the retrieved documents are sufficient for answering the question.
    """
    print("--- checking sufficiency ---")
    documents = state["documents"]
    num_documents = len(documents)
    
    # Default values for sufficiency result
    is_sufficient = False
    reason = ""
    
    if num_documents == 0:
        reason = "No documents found."
    elif num_documents < settings.min_docs:
        reason = f"Not enough documents found ({num_documents} < {settings.min_docs})."
    else:
        is_sufficient = True
        reason = f"Sufficient documents found ({num_documents} >= {settings.min_docs})."

    sufficiency_result = SufficiencyResult(  # TODO: Esta suficiencia es muy blanda, deberia usarse un llm para decidir si los documentos recuperados permiten responder la pregunta.
        ok=is_sufficient,
        reason=reason,
        signals={
            "num_documents": num_documents,
            "min_docs_threshold": settings.min_docs,
        },
    )
    
    return {
        **state,
        "sufficiency_result": sufficiency_result.model_dump() # Convert to dict for TypedDict
    }
