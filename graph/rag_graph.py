from langgraph.graph import StateGraph, END
from graph.state import RagState
from graph.nodes.normalization import normalize_query
from graph.nodes.retrieval import retrieve_documents
from retrieval.fusion import HybridRetriever
from core.models import RetrievalSettings

class RagGraph:
    def __init__(self, retriever: HybridRetriever):
        self.retriever = retriever

    def build(self):
        workflow = StateGraph(RagState)

        # Add nodes
        workflow.add_node("normalize_query", normalize_query)
        workflow.add_node("retrieve_documents", lambda state: retrieve_documents(state, self.retriever))

        # Build graph
        workflow.set_entry_point("normalize_query")
        workflow.add_edge("normalize_query", "retrieve_documents")
        workflow.add_edge("retrieve_documents", END)

        return workflow.compile()
