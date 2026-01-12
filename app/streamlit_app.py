import json
import os
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.conversation_memory import ConversationMemory
from app.rate_limiter import RateLimiter
from core.models import ApiKeys, DocumentChunk, RetrievalSettings, UiPayload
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

Para situaciones legales importantes, busca asesoría profesional. Ver más en [LEGAL.md](https://github.com/complexluise/chatea-con-tus-derechos-laborales/blob/main/LEGAL.md)
"""
)


# Initialize session state
def init_session_state():
    """Initialize session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages: list[dict[str, Any]] = []
    if "rag_graph" not in st.session_state:
        st.session_state.rag_graph = None
    if "retriever_initialized" not in st.session_state:
        st.session_state.retriever_initialized = False
    if "rate_limiter" not in st.session_state:
        st.session_state.rate_limiter = RateLimiter(max_queries=5)
    if "conversation_memory" not in st.session_state:
        st.session_state.conversation_memory = ConversationMemory(max_turns=3)
        st.session_state.conversation_memory.add_message(
            "system",
            "Eres un asistente experto en el Código Sustantivo del Trabajo de Colombia. "
            "Responde basándote únicamente en la evidencia provista. Cita siempre los artículos relevantes.",
        )

init_session_state()

# Sidebar for configuration
with st.sidebar:
    st.header("⚙️ Configuración")
    st.subheader("🔑 API Keys")
    if DEBUG:
        st.info("🔧 **Modo DEBUG activo**: API Keys cargadas desde .env")

    default_google_key = os.getenv("GOOGLE_API_KEY", "") if DEBUG else ""
    default_jina_key = os.getenv("JINA_API_KEY", "") if DEBUG else ""
    default_cohere_key = os.getenv("COHERE_API_KEY", "") if DEBUG else ""

    google_api_key = st.text_input("Google API Key (Gemini)", value=default_google_key, type="password", help="Requerida para generar respuestas")
    jina_api_key = st.text_input("Jina API Key", value=default_jina_key, type="password", help="Requerida para búsqueda semántica")
    cohere_api_key = st.text_input("Cohere API Key (Opcional)", value=default_cohere_key, type="password", help="Opcional: para reranking de resultados")

    st.caption(f"✅ Google Key: {'Configurada' if google_api_key else '❌ No configurada'}")
    st.caption(f"✅ Jina Key: {'Configurada' if jina_api_key else '❌ No configurada'}")
    st.caption(f"✅ Cohere Key: {'Configurada' if cohere_api_key else '❌ No configurada (opcional)'}")

    st.divider()

    st.subheader("🔍 Parámetros de Búsqueda")
    alpha = st.slider("Alpha (Vector vs Lexical)", 0.0, 1.0, 0.6, 0.1, help="0 = Solo BM25 (lexical), 1 = Solo Vector (semántico)")
    k_final = st.slider("Documentos Finales (k_final)", 3, 15, 8, 1, help="Número de documentos a usar como contexto")
    use_rerank = st.checkbox("Usar Reranking (Cohere)", value=False, help="Requiere Cohere API Key", disabled=not cohere_api_key)
    strict_mode = st.checkbox("Modo Estricto", value=False, help="No responder sin evidencia suficiente")

    st.divider()
    st.subheader("📊 Estado del Sistema")
    st.success("✅ Sistema Inicializado") if st.session_state.retriever_initialized else st.warning("⚠️ Sistema No Inicializado")


@st.cache_resource
def load_corpus() -> list[DocumentChunk]:
    """Load the CST corpus from JSONL file."""
    jsonl_path = Path("data/cst.jsonl")
    if not jsonl_path.exists():
        st.error(f"❌ No se encontró el archivo {jsonl_path}. Por favor ejecuta el pipeline de datos primero.")
        st.stop()
    with open(jsonl_path, encoding="utf-8") as f:
        return [DocumentChunk(**json.loads(line)) for line in f]


@st.cache_resource
def initialize_rag_system(_jina_api_key: str, _google_api_key: str) -> RagGraph:
    """Initialize the RAG system with retrievers and graph. Cached."""
    corpus = load_corpus()
    bm25_retriever = BM25Retriever(corpus=corpus)
    vector_retriever = VectorRetriever(corpus=corpus, jina_api_key=_jina_api_key, faiss_index_path=Path("faiss_index"))
    hybrid_retriever = HybridRetriever(vector_retriever=vector_retriever, bm25_retriever=bm25_retriever, corpus=corpus)
    llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", google_api_key=_google_api_key, temperature=0.0)
    rag_graph_builder = RagGraph(retriever=hybrid_retriever)
    return rag_graph_builder.build(llm=llm)


def format_response(result: dict) -> tuple[str, str, list, list]:
    """Format the graph result for display."""
    ui_payload = result.get("ui_payload")
    if isinstance(ui_payload, UiPayload):
        short_answer = result.get("short_answer", ui_payload.answer_markdown)
        detailed_explanation = result.get("detailed_explanation", "")
        return short_answer, detailed_explanation, ui_payload.citations, ui_payload.sources

    short_answer = result.get("short_answer") or result.get("answer", "No se generó respuesta")
    detailed_explanation = result.get("detailed_explanation", "")
    citations = result.get("citations", [])
    documents = result.get("documents", [])
    return short_answer, detailed_explanation, citations, documents


# --- Main App Flow ---
st.divider()

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant" and message.get("detailed_explanation"):
            with st.expander("📖 Explicación detallada"):
                st.markdown(message["detailed_explanation"])
        if message["role"] == "assistant" and message.get("sources"):
            with st.expander("📚 Ver Fuentes Citadas"):
                for doc in message["sources"]:
                    st.markdown(f"**Artículo {doc['articulo']}**")
                    st.caption(f"*{doc['quote']}*")
                    with st.expander(f"Ver texto completo del Artículo {doc['articulo']}"):
                        st.text(doc["texto"])
                    st.divider()

# Regular chat input
if prompt := st.chat_input("Pregunta sobre tus derechos laborales..."):
    if not google_api_key or not jina_api_key:
        st.error("❌ Por favor configura las API Keys requeridas en la barra lateral (Google y Jina)")
        st.stop()

    api_keys = ApiKeys(google_api_key=google_api_key, jina_api_key=jina_api_key, cohere_api_key=cohere_api_key)
    
    if not st.session_state.rate_limiter.can_make_query(api_keys):
        st.error(
            "⚠️ **Límite de Consultas Alcanzado**\n\n"
            "Has usado tu límite de 5 preguntas con las API keys por defecto.\n\n"
            "💡 **Para uso ilimitado:** Configura tus propias API keys en la sidebar."
        )
        st.stop()

    if not st.session_state.retriever_initialized:
        with st.spinner("🔄 Inicializando sistema RAG... (la primera vez puede tardar)"):
            try:
                st.session_state.rag_graph = initialize_rag_system(jina_api_key, google_api_key)
                st.session_state.retriever_initialized = True
            except Exception as e:
                st.error(f"❌ Error al inicializar el sistema: {e}")
                st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"), st.spinner("🤔 'Pensando' ..."):
        try:
            settings = RetrievalSettings(alpha=alpha, k_final=k_final, use_rerank=use_rerank, strict_mode=strict_mode)
            initial_state = {"question": prompt}
            result = st.session_state.rag_graph.invoke(initial_state, {"recursion_limit": 10})
            
            st.session_state.rate_limiter.increment()

            short_answer, detailed_explanation, citations, documents = format_response(result)

            st.markdown("### 💬 Respuesta")
            st.info(short_answer)

            if citations:
                st.markdown("**📖 Artículos citados:**")
                cols = st.columns(len(citations[:5]))
                for idx, citation in enumerate(citations[:5]):
                    cols[idx].button(f"Art. {citation.articulo}", key=f"chip_{idx}_{citation.articulo}", disabled=True, use_container_width=True)

            if detailed_explanation:
                with st.expander("📖 Explicación detallada"):
                    st.markdown(detailed_explanation)

            if citations:
                with st.expander("📚 Ver Fuentes Completas"):
                    doc_map = {doc_hit.chunk.id: doc_hit for doc_hit in documents}
                    for citation in citations:
                        if doc_hit := doc_map.get(citation.chunk_id):
                            st.markdown(f"**Artículo {citation.articulo}**")
                            st.caption(f"*{citation.quote}*")
                            with st.expander(f"Ver texto completo del Artículo {citation.articulo}"):
                                st.text(doc_hit.chunk.texto)
                            st.divider()

            sources_data = []
            if citations:
                doc_map = {doc_hit.chunk.id: doc_hit for doc_hit in documents}
                for citation in citations:
                    if doc_hit := doc_map.get(citation.chunk_id):
                        sources_data.append({"articulo": doc_hit.chunk.articulo, "texto": doc_hit.chunk.texto, "quote": citation.quote})
            
            st.session_state.messages.append({"role": "assistant", "content": short_answer, "detailed_explanation": detailed_explanation, "sources": sources_data})

        except Exception as e:
            st.error(f"❌ Error al procesar la pregunta: {e}")
            import traceback
            st.code(traceback.format_exc())