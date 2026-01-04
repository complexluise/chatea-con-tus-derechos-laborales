"""
Script de evaluación del sistema RAG usando RAGAS.

Este script evalúa el sistema RAG con métricas de:
- Context Precision: Relevancia del contexto recuperado
- Context Recall: Completitud de la recuperación
- Faithfulness: Fidelidad de la respuesta al contexto
- Answer Relevancy: Relevancia de la respuesta a la pregunta
"""

import os
import json
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

# Configurar variables de entorno
from dotenv import load_dotenv
load_dotenv()

# Imports del sistema RAG
from core.models import ApiKeys, RetrievalSettings, DocumentChunk
from retrieval.bm25 import BM25Retriever
from retrieval.vector_store import VectorRetriever
from retrieval.fusion import HybridRetriever
from graph.rag_graph import RagGraph
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.embeddings import JinaEmbeddings

# Imports de RAGAS
from ragas import evaluate
from ragas.metrics import (
    context_precision,
    context_recall,
    faithfulness,
    answer_relevancy,
)
from datasets import Dataset as HFDataset


def load_corpus() -> List[DocumentChunk]:
    """Cargar corpus del CST desde JSONL."""
    jsonl_path = Path("data/cst.jsonl")
    corpus = []
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            data = json.loads(line)
            corpus.append(DocumentChunk(**data))
    return corpus


def initialize_rag_system():
    """Inicializar el sistema RAG completo."""
    print("Cargando corpus...")
    corpus = load_corpus()
    print(f"Cargados {len(corpus)} documentos")

    # Obtener API keys
    api_keys = ApiKeys()

    print("Inicializando retrievers...")
    bm25_retriever = BM25Retriever(corpus=corpus)

    faiss_index_path = Path("faiss_index")
    vector_retriever = VectorRetriever(
        corpus=corpus,
        jina_api_key=api_keys.jina_api_key,
        faiss_index_path=faiss_index_path
    )

    hybrid_retriever = HybridRetriever(
        vector_retriever=vector_retriever,
        bm25_retriever=bm25_retriever,
        corpus=corpus
    )

    print("Inicializando LLM...")
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash-exp",
        google_api_key=api_keys.google_api_key,
        temperature=0.0
    )

    print("Construyendo grafo RAG...")
    rag_graph = RagGraph(retriever=hybrid_retriever)
    compiled_graph = rag_graph.build(llm=llm)

    # Crear embeddings para RAGAS
    embeddings = JinaEmbeddings(
        jina_api_key=api_keys.jina_api_key,
        model_name="jina-embeddings-v3"
    )

    print("Sistema RAG inicializado\n")
    return compiled_graph, llm, embeddings


def run_rag_queries(compiled_graph, questions: List[str]) -> List[Dict[str, Any]]:
    """
    Ejecutar queries en el sistema RAG y recolectar resultados.

    Returns:
        Lista de diccionarios con question, answer, contexts
    """
    results = []

    for i, question in enumerate(questions, 1):
        print(f"[{i}/{len(questions)}] Procesando: {question[:60]}...")

        initial_state = {
            "question": question,
            "normalized_question": "",
            "documents": [],
            "sufficiency_result": None,
            "answer": None,
            "citations": None,
            "ui_payload": None
        }

        try:
            result = compiled_graph.invoke(initial_state)

            # Extraer answer
            ui_payload = result.get("ui_payload")
            if ui_payload:
                answer = ui_payload.answer_markdown
            else:
                answer = result.get("answer", "")
                if isinstance(answer, list) and answer:
                    if isinstance(answer[0], dict) and "text" in answer[0]:
                        answer = answer[0]["text"]
                    else:
                        answer = str(answer[0])

            # Extraer contexts
            documents = result.get("documents", [])
            contexts = [doc.chunk.texto for doc in documents[:8]]  # Top 8 contexts

            results.append({
                "question": question,
                "answer": answer,
                "contexts": contexts
            })

        except Exception as e:
            print(f"  ERROR: {e}")
            results.append({
                "question": question,
                "answer": f"Error: {str(e)}",
                "contexts": []
            })

    return results


def evaluate_with_ragas(results: List[Dict], ground_truths: List[str], llm, embeddings):
    """
    Evaluar resultados usando RAGAS.

    Args:
        results: Lista con question, answer, contexts
        ground_truths: Lista de respuestas correctas esperadas
        llm: LLM de Langchain para evaluación
        embeddings: Embeddings de Langchain para evaluación
    """
    print("\n" + "="*60)
    print("EVALUACION CON RAGAS")
    print("="*60 + "\n")

    # Preparar dataset para RAGAS
    data = {
        "question": [r["question"] for r in results],
        "answer": [r["answer"] for r in results],
        "contexts": [r["contexts"] for r in results],
        "ground_truth": ground_truths
    }

    # Crear dataset de HuggingFace
    dataset = HFDataset.from_dict(data)

    print("Ejecutando evaluacion RAGAS...")
    print("   Metricas: Context Precision, Context Recall, Faithfulness, Answer Relevancy\n")

    # Evaluar con RAGAS usando nuestro LLM de Gemini y embeddings de Jina
    evaluation_results = evaluate(
        dataset,
        metrics=[
            context_precision,
            context_recall,
            faithfulness,
            answer_relevancy,
        ],
        llm=llm,
        embeddings=embeddings,
    )

    return evaluation_results


def main():
    """Función principal de evaluación."""
    print("\n" + "="*60)
    print("EVALUACION DEL SISTEMA RAG - CST COLOMBIA")
    print("="*60 + "\n")

    # 1. Cargar dataset de evaluación
    print("Cargando dataset de evaluacion...")
    eval_df = pd.read_csv("evals/datasets/cst_evaluation_dataset.csv")
    questions = eval_df["question"].tolist()
    ground_truths = eval_df["ground_truth"].tolist()
    print(f"Cargadas {len(questions)} preguntas de evaluacion\n")

    # 2. Inicializar sistema RAG
    compiled_graph, llm, embeddings = initialize_rag_system()

    # 3. Ejecutar queries
    print("Ejecutando queries en el sistema RAG...")
    results = run_rag_queries(compiled_graph, questions)
    print(f"Completadas {len(results)} queries\n")

    # 4. Evaluar con RAGAS
    evaluation_results = evaluate_with_ragas(results, ground_truths, llm, embeddings)

    # 5. Mostrar resultados
    print("\n" + "="*60)
    print("RESULTADOS DE LA EVALUACION")
    print("="*60 + "\n")

    results_df = evaluation_results.to_pandas()
    print(results_df)

    # Calcular promedios
    print("\n" + "-"*60)
    print("METRICAS PROMEDIO")
    print("-"*60)
    for metric in ["context_precision", "context_recall", "faithfulness", "answer_relevancy"]:
        if metric in results_df.columns:
            avg = results_df[metric].mean()
            print(f"{metric:25s}: {avg:.4f}")

    # 6. Guardar resultados
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"evals/experiments/evaluation_{timestamp}.csv"
    results_df.to_csv(output_path, index=False)
    print(f"\nResultados guardados en: {output_path}")

    print("\n" + "="*60)
    print("EVALUACION COMPLETADA")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
