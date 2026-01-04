from langgraph.graph import StateGraph, END, START
from graph.state import RagState
from graph.nodes.normalization import normalize_query
from graph.nodes.retrieval import retrieve_documents
from graph.nodes.sufficiency import sufficiency_checker
from graph.nodes.generate import generate_answer # New import
from retrieval.fusion import HybridRetriever
from core.models import RetrievalSettings, SufficiencyResult
from langchain_core.language_models.chat_models import BaseChatModel # New import
from enum import Enum # Existing import for Enum

# Define the possible paths after sufficiency check
class RagGraphDecision(Enum):
    SUFFICIENT_DOCUMENTS = "sufficient_documents"
    INSUFFICIENT_DOCUMENTS = "insufficient_documents"

def route_sufficiency(state: RagState) -> str:
    """
    Determines the next step based on the sufficiency check result.
    """
    if state["sufficiency_result"]["ok"]:
        return RagGraphDecision.SUFFICIENT_DOCUMENTS.value
    else:
        return RagGraphDecision.INSUFFICIENT_DOCUMENTS.value

class RagGraph:
    def __init__(self, retriever: HybridRetriever):
        self.retriever = retriever

    def build(self, llm: BaseChatModel):
        workflow = StateGraph(RagState)

        # Add nodes
        workflow.add_node("normalize_query", normalize_query)
        workflow.add_node("retrieve_documents", lambda state: retrieve_documents(state, self.retriever))
        workflow.add_node("check_sufficiency", lambda state: sufficiency_checker(state, RetrievalSettings())) 
        workflow.add_node("generate_answer", lambda state: generate_answer(state, llm)) # New node

        # Build graph
        workflow.set_entry_point("normalize_query")
        workflow.add_edge("normalize_query", "retrieve_documents")
        workflow.add_edge("retrieve_documents", "check_sufficiency")
        
        # Conditional edge based on sufficiency check
        workflow.add_conditional_edges(
            "check_sufficiency",
            route_sufficiency,
            {
                RagGraphDecision.SUFFICIENT_DOCUMENTS.value: "generate_answer", # Direct to generation if sufficient
                RagGraphDecision.INSUFFICIENT_DOCUMENTS.value: END, # End if insufficient
            }
        )
        workflow.add_edge("generate_answer", END) # Generation always leads to END

        return workflow.compile()
