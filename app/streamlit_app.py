import json
import os
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.conversation_memory import ConversationMemory
from app.rate_limiter import RateLimiter
from core.models import ApiKeys, DocumentChunk, RetrievalSettings
from graph.rag_graph import RagGraph
from retrieval.bm25 import BM25Retriever
from retrieval.fusion import HybridRetriever
from retrieval.vector_store import VectorRetriever

# Debug mode - Set to True to auto-load API keys from .env
DEBUG = True

# Load environment variables if in debug mode
if DEBUG:
    load_dotenv()

# Page config
st.set_page_config(
    page_title="Chatea con tus Derechos Laborales",
    page_icon="⚖️",
    layout="wide",
)

# Title
st.title("⚖️ Chatea con tus Derechos Laborales")
st.caption("Consulta el Código Sustantivo del Trabajo de Colombia")

# Disclaimer
st.warning(
    """
⚠️ **IMPORTANTE: Esta NO es asesoría legal profesional.**

Esta aplicación es una herramienta educativa basada en el Código Sustantivo del Trabajo de Colombia.
Las respuestas pueden contener errores y no sustituyen la consulta con un abogado laboralista.

Para situaciones legales importantes, busca asesoría profesional. Ver más en [LEGAL.md](https://github.com/tu-usuario/chatea-con-tus-derechos-laborales/blob/main/LEGAL.md)
"""
)


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "rag_graph" not in st.session_state:
    st.session_state.rag_graph = None

if "retriever_initialized" not in st.session_state:
    st.session_state.retriever_initialized = False

if "rate_limiter" not in st.session_state:
    st.session_state.rate_limiter = RateLimiter(max_queries=5)

if "conversation_memory" not in st.session_state:
    st.session_state.conversation_memory = ConversationMemory(max_turns=3)
    # Add system message
    st.session_state.conversation_memory.add_message(
        "system",
        "Eres un asistente experto en el Código Sustantivo del Trabajo de Colombia. "
        "Responde basándote únicamente en la evidencia provista. Cita siempre los artículos relevantes.",
    )


# Sidebar for configuration
with st.sidebar:
    st.header("⚙️ Configuración")

    # API Keys section
    st.subheader("🔑 API Keys")

    # Show debug mode indicator
    if DEBUG:
        st.info("🔧 **Modo DEBUG activo**: API Keys cargadas desde .env")

    # In debug mode, pre-load from environment
    default_google_key = os.getenv("GOOGLE_API_KEY", "") if DEBUG else ""
    default_jina_key = os.getenv("JINA_API_KEY", "") if DEBUG else ""
    default_cohere_key = os.getenv("COHERE_API_KEY", "") if DEBUG else ""

    google_api_key = st.text_input(
        "Google API Key (Gemini)",
        value=default_google_key,
        type="password",
        help="Requerida para generar respuestas",
    )

    jina_api_key = st.text_input(
        "Jina API Key",
        value=default_jina_key,
        type="password",
        help="Requerida para búsqueda semántica",
    )

    cohere_api_key = st.text_input(
        "Cohere API Key (Opcional)",
        value=default_cohere_key,
        type="password",
        help="Opcional: para reranking de resultados",
    )

    # Show API key status
    st.caption(f"✅ Google Key: {'Configurada' if google_api_key else '❌ No configurada'}")
    st.caption(f"✅ Jina Key: {'Configurada' if jina_api_key else '❌ No configurada'}")
    st.caption(
        f"✅ Cohere Key: {'Configurada' if cohere_api_key else '❌ No configurada (opcional)'}"
    )

    st.divider()

    # Retrieval settings
    st.subheader("🔍 Parámetros de Búsqueda")

    alpha = st.slider(
        "Alpha (Vector vs Lexical)",
        min_value=0.0,
        max_value=1.0,
        value=0.6,
        step=0.1,
        help="0 = Solo BM25 (lexical), 1 = Solo Vector (semántico)",
    )

    k_final = st.slider(
        "Documentos Finales (k_final)",
        min_value=3,
        max_value=15,
        value=8,
        step=1,
        help="Número de documentos a usar como contexto",
    )

    use_rerank = st.checkbox(
        "Usar Reranking (Cohere)",
        value=False,
        help="Requiere Cohere API Key",
        disabled=not cohere_api_key,
    )

    strict_mode = st.checkbox(
        "Modo Estricto", value=False, help="No responder sin evidencia suficiente"
    )

    st.divider()

    # Index info
    st.subheader("📊 Estado del Sistema")
    if st.session_state.retriever_initialized:
        st.success("✅ Sistema Inicializado")
    else:
        st.warning("⚠️ Sistema No Inicializado")


def load_corpus() -> list[DocumentChunk]:
    """Load the CST corpus from JSONL file."""
    jsonl_path = Path("data/cst.jsonl")

    if not jsonl_path.exists():
        st.error(
            f"❌ No se encontró el archivo {jsonl_path}. Por favor ejecuta el pipeline de datos primero."
        )
        st.stop()

    corpus = []
    with open(jsonl_path, encoding="utf-8") as f:
        for line in f:
            data = json.loads(line)
            corpus.append(DocumentChunk(**data))

    return corpus


def initialize_rag_system(jina_api_key: str, google_api_key: str) -> RagGraph | None:
    """Initialize the RAG system with retrievers and graph."""
    try:
        with st.spinner("🔄 Inicializando sistema RAG..."):
            # Load corpus
            corpus = load_corpus()
            st.success(f"✅ Cargados {len(corpus)} documentos del CST")

            # Initialize retrievers
            bm25_retriever = BM25Retriever(corpus=corpus)

            faiss_index_path = Path("faiss_index")
            vector_retriever = VectorRetriever(
                corpus=corpus,
                jina_api_key=jina_api_key,
                faiss_index_path=faiss_index_path,
            )

            hybrid_retriever = HybridRetriever(
                vector_retriever=vector_retriever,
                bm25_retriever=bm25_retriever,
                corpus=corpus,
            )

            # Initialize LLM
            llm = ChatGoogleGenerativeAI(
                model="gemini-2.0-flash-exp",
                google_api_key=google_api_key,
                temperature=0.0,
            )

            # Build RAG graph
            rag_graph_builder = RagGraph(retriever=hybrid_retriever)
            compiled_graph = rag_graph_builder.build(llm=llm)

            st.success("✅ Sistema RAG inicializado correctamente")
            return compiled_graph

    except Exception as e:
        st.error(f"❌ Error al inicializar el sistema: {str(e)}")
        return None


def format_response(result: dict[str, Any]) -> tuple[str, str, list[Any], list[Any]]:
    """
    Format the graph result for display.

    Returns:
        tuple: (short_answer, detailed_explanation, citations, sources)
    """
    # Use ui_payload if available (it's a UiPayload Pydantic object)
    ui_payload = result.get("ui_payload")

    if ui_payload:
        # ui_payload is a UiPayload object, access attributes directly
        answer_text = ui_payload.answer_markdown
        citations = ui_payload.citations  # List of Citation objects
        sources = ui_payload.sources  # List of RetrievalHit objects

        # Try to extract sections from answer_text
        short_answer = result.get("short_answer", answer_text)
        detailed_explanation = result.get("detailed_explanation", "")

        return short_answer, detailed_explanation, citations, sources

    # Fallback: use direct state fields
    short_answer = result.get("short_answer")
    detailed_explanation = result.get("detailed_explanation")
    citations = result.get("citations", [])
    documents = result.get("documents", [])

    # If no short_answer, fall back to full answer
    if not short_answer:
        answer = result.get("answer", "No se generó respuesta")
        if isinstance(answer, list):
            # Handle Gemini response format
            if answer and isinstance(answer[0], dict) and "text" in answer[0]:
                short_answer = answer[0]["text"]
            else:
                short_answer = str(answer)
        else:
            short_answer = answer

    return short_answer, detailed_explanation or "", citations, documents


# Main chat interface
st.divider()

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        # Display main content (short answer for assistant)
        st.markdown(message["content"])

        # Show detailed explanation if available (new format)
        if (
            message["role"] == "assistant"
            and "detailed_explanation" in message
            and message["detailed_explanation"]
        ):
            with st.expander("📖 Explicación detallada", expanded=False):
                st.markdown(message["detailed_explanation"])

        # Show cited sources if available
        if message["role"] == "assistant" and "sources" in message:
            with st.expander("📚 Ver Fuentes Citadas"):
                for doc in message["sources"]:
                    st.markdown(f"**Artículo {doc['articulo']}**")
                    if "quote" in doc:
                        st.caption(f"*{doc['quote']}*")
                    with st.expander(f"Ver texto completo del Artículo {doc['articulo']}"):
                        st.text(doc["texto"])
                    st.divider()


# Chat input
if prompt := st.chat_input("Pregunta sobre tus derechos laborales..."):
    # Check if API keys are provided
    if not google_api_key or not jina_api_key:
        st.error(
            "❌ Por favor configura las API Keys requeridas en la barra lateral (Google y Jina)"
        )
        st.stop()

    # Create API keys object for rate limiting check
    api_keys = ApiKeys(
        google_api_key=google_api_key if google_api_key else None,
        jina_api_key=jina_api_key if jina_api_key else None,
        cohere_api_key=cohere_api_key if cohere_api_key else None,
    )

    # Check rate limit BEFORE processing query
    if not st.session_state.rate_limiter.can_make_query(api_keys):
        remaining = st.session_state.rate_limiter.get_remaining_queries(api_keys)
        st.error(
            "⚠️ **Límite de Consultas Alcanzado**\n\n"
            "Has usado tu límite de 5 preguntas con las API keys por defecto.\n\n"
            "💡 **Para uso ilimitado:** Configura tus propias API keys en la sidebar:\n"
            "- [Google API Key](https://makersuite.google.com/app/apikey) (Gemini - gratis)\n"
            "- [Jina API Key](https://jina.ai/) (Embeddings - gratis hasta 1M tokens/mes)"
        )
        st.stop()

    # Show remaining queries if using default keys
    remaining = st.session_state.rate_limiter.get_remaining_queries(api_keys)
    if remaining is not None and remaining < 5:
        st.info(f"ℹ️ Consultas restantes con credenciales por defecto: {remaining}/5")

    # Initialize RAG system if not already done
    if not st.session_state.retriever_initialized:
        compiled_graph = initialize_rag_system(jina_api_key, google_api_key)
        if compiled_graph:
            st.session_state.rag_graph = compiled_graph
            st.session_state.retriever_initialized = True
        else:
            st.stop()

    # Add user message to chat
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate response
    with st.chat_message("assistant"), st.spinner("🤔 Pensando..."):
        try:
            # Create retrieval settings
            settings = RetrievalSettings(
                alpha=alpha,
                k_final=k_final,
                use_rerank=use_rerank and bool(cohere_api_key),
                strict_mode=strict_mode,
            )

            # Run the graph
            initial_state = {
                "question": prompt,
                "normalized_question": "",
                "is_in_scope": True,  # Will be checked by scope_check node
                "scope_message": None,
                "documents": [],
                "sufficiency_result": None,
                "answer": None,
                "short_answer": None,
                "detailed_explanation": None,
                "context_suggestions": None,
                "citations": None,
                "ui_payload": None,
            }

            result = st.session_state.rag_graph.invoke(initial_state)

            # Increment query counter AFTER successful execution
            st.session_state.rate_limiter.increment()

            # Format and display response
            short_answer, detailed_explanation, citations, documents = format_response(result)

            # === Answer Card UI ===
            # Display short answer prominently
            st.markdown("### 💬 Respuesta")
            st.info(short_answer)

            # Show article chips (cited articles as buttons/tags)
            if citations:
                st.markdown("**📖 Artículos citados:**")
                cols = st.columns(len(citations[:5]))  # Max 5 chips per row
                for idx, citation in enumerate(citations[:5]):
                    with cols[idx]:
                        st.button(
                            f"Art. {citation.articulo}",
                            key=f"chip_{idx}_{citation.articulo}",
                            type="secondary",
                            disabled=True,  # Just for display
                            use_container_width=True,
                        )

            # Show context suggestions if available
            context_suggestions = result.get("context_suggestions")
            if context_suggestions:
                st.markdown("**💡 Para una respuesta más precisa, considera especificar:**")
                suggestion_cols = st.columns(min(3, len(context_suggestions)))
                for idx, suggestion in enumerate(context_suggestions[:3]):
                    col_idx = idx % 3
                    with suggestion_cols[col_idx]:
                        if st.button(
                            suggestion,
                            key=f"suggestion_{idx}_{hash(suggestion)}",
                            help="Haz clic para agregar esta información a tu pregunta",
                            use_container_width=True,
                        ):
                            # Pre-fill the chat input with enriched question
                            st.info(f"💡 Tip: Reformula tu pregunta incluyendo: {suggestion}")

            # Show detailed explanation if available
            if detailed_explanation:
                with st.expander("📖 Explicación detallada", expanded=False):
                    st.markdown(detailed_explanation)

            # Show cited sources (only articles that were actually cited)
            if citations:
                with st.expander("📚 Ver Fuentes Completas"):
                    # Create a map of chunk_id to document for quick lookup
                    doc_map = {doc_hit.chunk.id: doc_hit for doc_hit in documents}

                    for citation in citations:
                        # Get the full document from the retrieved documents
                        doc_hit = doc_map.get(citation.chunk_id)
                        if doc_hit:
                            doc = doc_hit.chunk
                            st.markdown(f"**Artículo {citation.articulo}**")
                            st.caption(f"*{citation.quote}*")
                            with st.expander(
                                f"Ver texto completo del Artículo {citation.articulo}"
                            ):
                                st.text(doc.texto)
                            st.divider()

            # Save to session state (only cited sources)
            sources_data: list = []
            if citations:
                doc_map = {doc_hit.chunk.id: doc_hit for doc_hit in documents}
                for citation in citations:
                    doc_hit = doc_map.get(citation.chunk_id)
                    if doc_hit:
                        doc = doc_hit.chunk
                        sources_data.append(
                            {
                                "articulo": doc.articulo,
                                "texto": doc.texto,
                                "quote": citation.quote,
                            }
                        )

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": short_answer,
                    "detailed_explanation": detailed_explanation,
                    "sources": sources_data,
                }
            )

        except Exception as e:
            st.error(f"❌ Error al procesar la pregunta: {str(e)}")
            import traceback

            st.code(traceback.format_exc())
