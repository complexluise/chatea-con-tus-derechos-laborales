import re
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate

from core.models import Citation, RetrievalHit
from graph.context_suggestions import get_suggestions
from graph.prompts import HUMAN_PROMPT_TEMPLATE, SYSTEM_PROMPT_TEMPLATE
from graph.state import RagState


def _format_context(documents: list[RetrievalHit]) -> str:
    """
    Formats the retrieved documents into a string for the prompt.
    Each document is a RetrievalHit object.
    """
    context_str = ""
    for doc_hit in documents:
        chunk = doc_hit.chunk
        context_str += f"ARTICULO {chunk.articulo}:\n"
        context_str += f"{chunk.texto}\n\n"
    return context_str.strip()


def _parse_citations(response_content: str, documents: list[RetrievalHit]) -> list[dict[str, Any]]:
    """
    Parses citations from the LLM's response and maps them to the retrieved documents.
    """
    citations = []
    # Find all citation markers, e.g., [Cita: ARTICULO 64]
    citation_matches = re.findall(r"\[Cita: ARTICULO\s*(\w+)\]", response_content, re.IGNORECASE)

    # Create a map from article number to DocumentChunk for easy lookup
    doc_chunk_map = {doc_hit.chunk.articulo: doc_hit.chunk for doc_hit in documents}

    for article_num in citation_matches:
        if article_num in doc_chunk_map:
            doc_chunk = doc_chunk_map[article_num]
            citation = Citation(
                chunk_id=doc_chunk.id,
                articulo=doc_chunk.articulo,
                quote=f"Referencia al artículo {article_num}",  # Placeholder quote
                source_url=doc_chunk.source.get(
                    "url"
                ),  # source is Dict[str,str], so .get() is fine here
            )
            citations.append(citation)

    return citations


def _extract_sections(response_text: str) -> tuple[str, str]:
    """
    Extracts the short answer and detailed explanation sections from the LLM response.

    Returns:
        tuple[str, str]: (short_answer, detailed_explanation)
    """
    # Try to split by the section headers
    short_pattern = r"###\s*RESPUESTA CORTA\s*\n(.*?)\n###\s*EXPLICACIÓN DETALLADA"
    detailed_pattern = r"###\s*EXPLICACIÓN DETALLADA\s*\n(.*)"

    short_match = re.search(short_pattern, response_text, re.DOTALL | re.IGNORECASE)
    detailed_match = re.search(detailed_pattern, response_text, re.DOTALL | re.IGNORECASE)

    if short_match and detailed_match:
        short_answer = short_match.group(1).strip()
        detailed_explanation = detailed_match.group(1).strip()
    else:
        # Fallback: if sections not found, use the full response as short answer
        short_answer = response_text
        detailed_explanation = ""

    return short_answer, detailed_explanation


def generate_answer(state: RagState, llm: BaseChatModel) -> RagState:
    """
    Generates an answer using the LLM based on the retrieved documents.
    Extracts both short answer and detailed explanation sections.
    """
    print("--- generating answer ---")
    question = state["normalized_question"]
    documents = state["documents"]

    # Format the context from the documents
    context = _format_context(documents)  # documents is List[RetrievalHit]

    # Create the prompt
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT_TEMPLATE),
            ("human", HUMAN_PROMPT_TEMPLATE),
        ]
    )

    # Chain the prompt and LLM
    rag_chain = prompt | llm

    # Invoke the chain
    response = rag_chain.invoke({"context": context, "question": question})

    # Extract text from response
    if isinstance(response.content, str):
        response_text = response.content
    elif isinstance(response.content, list) and len(response.content) > 0:
        # Handle Gemini response format
        if isinstance(response.content[0], dict) and "text" in response.content[0]:
            response_text = response.content[0]["text"]
        else:
            response_text = str(response.content[0])
    else:
        response_text = str(response.content)

    # Extract sections
    short_answer, detailed_explanation = _extract_sections(response_text)

    # Parse citations from the full response
    citations = _parse_citations(response_text, documents)

    # Get context suggestions based on the question
    context_suggestions = get_suggestions(question)

    return {
        **state,
        "answer": response_text,
        "short_answer": short_answer,
        "detailed_explanation": detailed_explanation,
        "context_suggestions": context_suggestions,
        "citations": citations,
    }
