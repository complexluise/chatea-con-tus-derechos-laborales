from langgraph.graph import StateGraph, END, START
from graph.state import RagState
from graph.nodes.normalization import normalize_query
from graph.nodes.scope_check import check_scope
from graph.nodes.retrieval import retrieve_documents
from graph.nodes.sufficiency import sufficiency_checker
from graph.nodes.generate import generate_answer
from graph.nodes.format_ui import format_for_ui
from retrieval.fusion import HybridRetriever
from core.models import RetrievalSettings, SufficiencyResult
from langchain_core.language_models.chat_models import BaseChatModel
from enum import Enum


# Define the possible paths
class RagGraphDecision(Enum):
    IN_SCOPE = "in_scope"
    OUT_OF_SCOPE = "out_of_scope"
    SUFFICIENT_DOCUMENTS = "sufficient_documents"
    INSUFFICIENT_DOCUMENTS = "insufficient_documents"


def route_scope(state: RagState) -> str:
    """
    Determines the next step based on the scope check result.
    """
    if state["is_in_scope"]:
        return RagGraphDecision.IN_SCOPE.value
    else:
        return RagGraphDecision.OUT_OF_SCOPE.value


def route_sufficiency(state: RagState) -> str:
    """
    Determines the next step based on the sufficiency check result.
    """
    sufficiency_result = state["sufficiency_result"]
    if sufficiency_result.ok:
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
        workflow.add_node("check_scope", check_scope)
        workflow.add_node(
            "retrieve_documents",
            lambda state: retrieve_documents(state, self.retriever),
        )
        workflow.add_node(
            "check_sufficiency",
            lambda state: sufficiency_checker(state, RetrievalSettings()),
        )
        workflow.add_node("generate_answer", lambda state: generate_answer(state, llm))
        workflow.add_node("format_ui", format_for_ui)

        # Build graph
        workflow.set_entry_point("normalize_query")
        workflow.add_edge("normalize_query", "check_scope")

        # Conditional edge based on scope check
        workflow.add_conditional_edges(
            "check_scope",
            route_scope,
            {
                RagGraphDecision.IN_SCOPE.value: "retrieve_documents",
                RagGraphDecision.OUT_OF_SCOPE.value: "format_ui",  # Skip retrieval if out of scope
            },
        )

        workflow.add_edge("retrieve_documents", "check_sufficiency")

        # Conditional edge based on sufficiency check
        workflow.add_conditional_edges(
            "check_sufficiency",
            route_sufficiency,
            {
                RagGraphDecision.SUFFICIENT_DOCUMENTS.value: "generate_answer",
                RagGraphDecision.INSUFFICIENT_DOCUMENTS.value: "format_ui",  # Format even if insufficient
            },
        )
        workflow.add_edge("generate_answer", "format_ui")  # Format after generation
        workflow.add_edge("format_ui", END)  # End after formatting

        return workflow.compile()
