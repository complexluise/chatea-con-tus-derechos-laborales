from graph.state import RagState
from retrieval.fusion import HybridRetriever
from core.models import RetrievalSettings

def retrieve_documents(state: RagState, retriever: HybridRetriever) -> RagState:
    """
    Retrieves documents using the hybrid retriever.
    """
    print("--- retrieving documents ---")
    normalized_question = state["normalized_question"]
    
    # TODO: For now, we use default retrieval settings.
    # This can be expanded to take settings from the state.
    settings = RetrievalSettings()
    
    documents = retriever.retrieve(normalized_question, settings)
    
    return {
        **state,
        "documents": documents,
    }
