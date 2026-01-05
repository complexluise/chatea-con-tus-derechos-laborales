import dotenv

dotenv.load_dotenv()

import os
from pathlib import Path

import pytest
from langchain_google_genai import ChatGoogleGenerativeAI

from core.models import (
    ApiKeys,
    RetrievalSettings,
)
from data_pipeline.ingest_cst import load_cst_chunks
from graph.rag_graph import RagGraph
from retrieval.bm25 import BM25Retriever
from retrieval.fusion import HybridRetriever
from retrieval.vector_store import VectorRetriever

# NOTE: For this test to run successfully, the following environment variables must be set:
# - GOOGLE_API_KEY (for ChatGoogleGenerativeAI)
# - JINA_API_KEY (for JinaEmbeddings in VectorRetriever, if used)


@pytest.fixture(scope="module")
def api_keys():
    # Load API keys from environment variables via Pydantic settings
    loaded_keys = ApiKeys()
    return loaded_keys


@pytest.fixture(scope="module")
def retrieval_settings():
    return RetrievalSettings()


@pytest.fixture(scope="module")
def cst_chunks(tmp_path_factory):
    # Re-run the markdown to JSONL conversion and loading for the integration test
    # This ensures we have fresh data for the retriever setup
    md_path = Path("data/codigo_sustantivo_del_trabajo.md")
    jsonl_path = tmp_path_factory.mktemp("data") / "cst.jsonl"
    # Use the pipeline to generate the JSONL from markdown, then load chunks
    from data_pipeline.markdown_to_jsonl import markdown_to_jsonl

    markdown_to_jsonl(md_path, jsonl_path)
    # Limit the number of chunks for integration testing to avoid API limits
    all_chunks = load_cst_chunks(jsonl_path)
    return all_chunks[:10]  # Use only the first 10 chunks for the test


@pytest.fixture(scope="module")
def bm25_retriever(cst_chunks):
    return BM25Retriever(corpus=cst_chunks)


@pytest.fixture(scope="module")
def vector_retriever(cst_chunks, api_keys, tmp_path_factory):
    # Create a temporary directory for FAISS index for isolation and cleanup
    faiss_index_path = tmp_path_factory.mktemp("faiss_index")
    # VectorRetriever now handles its own embeddings and vector store creation internally
    return VectorRetriever(
        corpus=cst_chunks,
        jina_api_key=api_keys.jina_api_key,
        faiss_index_path=faiss_index_path,
    )


@pytest.fixture(scope="module")
def hybrid_retriever(bm25_retriever, vector_retriever, cst_chunks):
    return HybridRetriever(
        bm25_retriever=bm25_retriever,
        vector_retriever=vector_retriever,
        corpus=cst_chunks,
    )


@pytest.fixture(scope="module")
def llm(api_keys):
    return ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_keys.google_api_key)


@pytest.mark.skipif(
    not os.getenv("GOOGLE_API_KEY") or not os.getenv("JINA_API_KEY"),
    reason="GOOGLE_API_KEY and/or JINA_API_KEY not set in environment variables.",
)
def test_end_to_end_rag_flow(hybrid_retriever, llm, retrieval_settings, api_keys):
    """
    Tests the full RAG pipeline from query to answer generation with real components.
    """
    # 1. Setup
    rag_graph = RagGraph(retriever=hybrid_retriever, api_keys=api_keys, settings=retrieval_settings)
    app = rag_graph.build(llm=llm)  # Pass the real LLM

    # 2. Input
    question = "¿Cuál es la finalidad primordial del Código Sustantivo del Trabajo y dónde rige?"
    inputs = {
        "question": question,
        "normalized_question": "",
        "is_in_scope": True,
        "scope_message": None,
        "documents": [],
        "sufficiency_result": None,
        "answer": None,
        "citations": None,
        "ui_payload": None,
    }

    # 3. Execution
    final_state = app.invoke(inputs)

    # 4. Assertions
    assert final_state["question"] == question
    assert final_state["normalized_question"] == question  # Expect simple normalization here
    assert final_state["is_in_scope"] is True  # Should be in scope
    assert final_state["documents"] is not None
    assert len(final_state["documents"]) > 0
    assert final_state["sufficiency_result"].ok is True
    assert final_state["answer"] is not None
    assert "finalidad primordial" in final_state["answer"].lower()
    assert "rige en todo el territorio" in final_state["answer"].lower()
    assert final_state["citations"] is not None
    assert len(final_state["citations"]) > 0
    citation_articles = {c.articulo for c in final_state["citations"]}
    assert "1o" in citation_articles  # Article 1: Object
    assert "2o" in citation_articles  # Article 2: Territorial Application


@pytest.mark.skipif(
    not os.getenv("GOOGLE_API_KEY")
    or not os.getenv("JINA_API_KEY")
    or not os.getenv("COHERE_API_KEY"),
    reason="GOOGLE_API_KEY, JINA_API_KEY, and/or COHERE_API_KEY not set in environment variables.",
)
def test_reranking_with_cohere(hybrid_retriever, llm, api_keys):
    """
    Tests that reranking with Cohere works correctly when enabled.
    """
    # 1. Setup with reranking enabled
    settings_with_rerank = RetrievalSettings(use_rerank=True, k_final=5)
    rag_graph = RagGraph(
        retriever=hybrid_retriever, api_keys=api_keys, settings=settings_with_rerank
    )
    app = rag_graph.build(llm=llm)

    # 2. Input
    question = "¿Cuál es la finalidad primordial del Código Sustantivo del Trabajo?"
    inputs = {
        "question": question,
        "normalized_question": "",
        "is_in_scope": True,
        "scope_message": None,
        "documents": [],
        "sufficiency_result": None,
        "answer": None,
        "citations": None,
        "ui_payload": None,
    }

    # 3. Execution
    final_state = app.invoke(inputs)

    # 4. Assertions
    assert final_state["documents"] is not None
    assert len(final_state["documents"]) > 0

    # Check that documents have been reranked (method should be "reranked")
    # If Cohere key is available, at least some documents should be reranked
    if api_keys.cohere_api_key:
        assert any(doc.method == "reranked" for doc in final_state["documents"])

    # Verify answer generation still works
    assert final_state["answer"] is not None
    assert final_state["citations"] is not None


@pytest.mark.skipif(
    not os.getenv("GOOGLE_API_KEY") or not os.getenv("JINA_API_KEY"),
    reason="GOOGLE_API_KEY and/or JINA_API_KEY not set in environment variables.",
)
def test_reranking_disabled_fallback(hybrid_retriever, llm, api_keys):
    """
    Tests that when reranking is disabled, the system falls back gracefully.
    """
    # 1. Setup with reranking disabled
    settings_no_rerank = RetrievalSettings(use_rerank=False)
    rag_graph = RagGraph(retriever=hybrid_retriever, api_keys=api_keys, settings=settings_no_rerank)
    app = rag_graph.build(llm=llm)

    # 2. Input
    question = "¿Cuál es la finalidad primordial del Código Sustantivo del Trabajo?"
    inputs = {
        "question": question,
        "normalized_question": "",
        "is_in_scope": True,
        "scope_message": None,
        "documents": [],
        "sufficiency_result": None,
        "answer": None,
        "citations": None,
        "ui_payload": None,
    }

    # 3. Execution
    final_state = app.invoke(inputs)

    # 4. Assertions
    assert final_state["documents"] is not None
    assert len(final_state["documents"]) > 0

    # Documents should NOT be reranked (method should be "fused", "vector", or "bm25")
    assert all(doc.method != "reranked" for doc in final_state["documents"])

    # Verify answer generation still works
    assert final_state["answer"] is not None
    assert final_state["citations"] is not None
