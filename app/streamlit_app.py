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


def get_server_keys():
    """
    Prioriza st.secrets (ideal en Streamlit Cloud) y luego variables de entorno.
    """
    google = st.secrets.get("GOOGLE_API_KEY", os.getenv("GOOGLE_API_KEY", ""))
    jina = st.secrets.get("JINA_API_KEY", os.getenv("JINA_API_KEY", ""))
    cohere = st.secrets.get("COHERE_API_KEY", os.getenv("COHERE_API_KEY", ""))
    return google, jina, cohere


with st.sidebar:
    # --- CTA Donación (simple y corto) ---
    st.markdown(
        """
        ❤️ **¿Te sirve este proyecto?**
        Si te gusta y quieres apoyar su desarrollo, puedes donar aquí:

        <a href='https://ko-fi.com/luhig' target='_blank'>
            <img height='36' style='border:0px;height:36px;'
            src='https://storage.ko-fi.com/cdn/kofi5.png?v=3'
            border='0' alt='Donar en Ko-fi' />
        </a>
        """,
        unsafe_allow_html=True,
    )
    st.divider()

    st.header("⚙️ Ajustes")

    # --- Modo Automático (default) ---
    mode = st.radio(
        "Modo",
        ["Automático (recomendado)", "Avanzado"],
        help="Automático te da buenos resultados sin configurar nada. Avanzado permite afinar la búsqueda.",
    )

    # --- Keys: siempre desde servidor por defecto ---
    server_google, server_jina, server_cohere = get_server_keys()

    # Indicador simple (sin mostrar valores)
    using_server = bool(server_google and server_jina)

    if mode == "Automático (recomendado)":
        st.caption("Usa una configuración estable por defecto para que empieces rápido.")

        # Parámetros automáticos (fijos)
        alpha = 0.6
        k_final = 8
        use_rerank = bool(server_cohere)  # si hay cohere en servidor, lo usa
        strict_mode = False

        # Estado de servicio (sin exponer keys)
        if using_server:
            google_api_key, jina_api_key, cohere_api_key = server_google, server_jina, server_cohere
            st.success("¡Todo esta listo!")
        else:
            st.warning(
                "Falta configuración del servidor (API keys). "
                "Activa el modo Avanzado si quieres usar tus propias claves."
            )

    else:
        st.caption("Opciones para usuarios que quieren controlar el comportamiento del buscador.")

        # --- Control de API keys en Avanzado ---
        key_mode = st.selectbox(
            "Claves de API",
            ["Usar claves del servidor (recomendado)", "Usar mis claves (BYOK)"],
            help=(
                "En producción es más seguro usar claves del servidor. "
                "BYOK permite que cada usuario use sus propias claves."
            ),
        )

        if key_mode == "Usar claves del servidor (recomendado)":
            google_api_key, jina_api_key, cohere_api_key = server_google, server_jina, server_cohere
            st.info(
                "Se usarán claves configuradas en el servidor. No se muestran ni se solicitan al usuario."
            )
        else:
            st.warning(
                "Tus claves se usarán solo durante tu sesión. "
                # TODO: "No se recomiendan para una app pública si quieres controlar el uso."
            )
            google_api_key = st.text_input("Google API Key (Gemini)", type="password")
            jina_api_key = st.text_input("Jina API Key", type="password")
            cohere_api_key = st.text_input("Cohere API Key (opcional)", type="password")

        st.divider()

        # --- Parámetros visibles pero con lenguaje simple ---
        alpha = st.slider(
            "Tipo de búsqueda (0 = literal, 1 = semántica)",
            0.0,
            1.0,
            0.6,
            0.1,
            help="Literal busca coincidencias de palabras. Semántica entiende el significado.",
        )

        k_final = st.slider(
            "Cantidad de fuentes usadas",
            3,
            15,
            8,
            1,
            help="Más fuentes puede mejorar calidad, pero también puede ser más lento.",
        )

        use_rerank = st.checkbox(
            "Mejorar el orden de resultados",
            value=False,
            disabled=not bool(cohere_api_key),
            help="Requiere Cohere. Ordena mejor las fuentes antes de responder.",
        )

        strict_mode = st.checkbox(
            "Solo responder si hay evidencia",
            value=False,
            help="Evita respuestas cuando no hay suficiente soporte en las fuentes.",
        )


@st.cache_resource
def load_corpus() -> list[DocumentChunk]:
    """Load the CST corpus from JSONL file."""
    jsonl_path = Path("data/cst.jsonl")
    if not jsonl_path.exists():
        st.error(
            f"❌ No se encontró el archivo {jsonl_path}. Por favor ejecuta el pipeline de datos primero."
        )
        st.stop()
    with open(jsonl_path, encoding="utf-8") as f:
        return [DocumentChunk(**json.loads(line)) for line in f]


@st.cache_resource
def initialize_rag_system(_jina_api_key: str, _google_api_key: str) -> RagGraph:
    """Initialize the RAG system with retrievers and graph. Cached."""
    corpus = load_corpus()
    bm25_retriever = BM25Retriever(corpus=corpus)
    vector_retriever = VectorRetriever(
        corpus=corpus, jina_api_key=_jina_api_key, faiss_index_path=Path("faiss_index")
    )
    hybrid_retriever = HybridRetriever(
        vector_retriever=vector_retriever, bm25_retriever=bm25_retriever, corpus=corpus
    )
    llm = ChatGoogleGenerativeAI(
        model="gemini-3-flash-preview", google_api_key=_google_api_key, temperature=0.0
    )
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
        st.error(
            "❌ Por favor configura las API Keys requeridas en la barra lateral (Google y Jina)"
        )
        st.stop()

    api_keys = ApiKeys(
        google_api_key=google_api_key, jina_api_key=jina_api_key, cohere_api_key=cohere_api_key
    )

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
            settings = RetrievalSettings(
                alpha=alpha, k_final=k_final, use_rerank=use_rerank, strict_mode=strict_mode
            )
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
                    cols[idx].button(
                        f"Art. {citation.articulo}",
                        key=f"chip_{idx}_{citation.articulo}",
                        disabled=True,
                        use_container_width=True,
                    )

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
                            with st.expander(
                                f"Ver texto completo del Artículo {citation.articulo}"
                            ):
                                st.text(doc_hit.chunk.texto)
                            st.divider()

            sources_data = []
            if citations:
                doc_map = {doc_hit.chunk.id: doc_hit for doc_hit in documents}
                for citation in citations:
                    if doc_hit := doc_map.get(citation.chunk_id):
                        sources_data.append(
                            {
                                "articulo": doc_hit.chunk.articulo,
                                "texto": doc_hit.chunk.texto,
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
            st.error(f"❌ Error al procesar la pregunta: {e}")
            import traceback

            st.code(traceback.format_exc())
