# Project Overview

This project is a Proof of Concept (PoC) for a Retrieval-Augmented Generation (RAG) application that answers questions about the Colombian Labor Code (Código Sustantivo del Trabajo - CST). The application will be built using Python, with Streamlit for the user interface and LangGraph for orchestrating the RAG pipeline.

The core of the application is a hybrid retrieval system that combines vector search (using Jina embeddings) and lexical search (using BM25). This approach aims to provide accurate and well-supported answers by leveraging both semantic and keyword-based search. The project also includes an optional reranking step using Cohere Rerank to improve the relevance of the retrieved documents.

The application is designed to be user-friendly, with a simple chat interface where users can ask questions in natural language. The backend will process these questions, retrieve relevant articles from the CST, and generate a clear and concise answer with citations.

# Building and Running

This project uses `uv` for package management.

## Installation

To install the required dependencies, run the following command:

```bash
uv sync
```

## Running the Application

To run the Streamlit application, use the following command:

```bash
uv run streamlit run app/streamlit_app.py
```

*TODO: Create the `app/streamlit_app.py` file.*

## Running Tests

To run the test suite, use the following command:

```bash
uv run pytest
```

# Development Conventions

This project follows a Test-Driven Development (TDD) approach. The development process is divided into several phases, each with its own set of user stories and tasks. The `PLAN.md` file provides a detailed breakdown of these phases and tasks.

Always update `PLAN.md` after make developments.

The project uses Pydantic for data validation and settings management. All data models are defined in `core/models.py`.

The codebase is organized into the following directories:

-   `app/`: Contains the Streamlit application code.
-   `core/`: Contains the Pydantic data models.
-   `data/`: Contains the raw data files (e.g., `cst.jsonl`).
-   `data_pipeline/`: Contains scripts for data ingestion and processing.
-   `graph/`: Contains the LangGraph implementation.
-   `retrieval/`: Contains the code for the hybrid retrieval system.
-   `tests/`: Contains the test suite.

*TODO: Create the directories listed above.*

---
# Aprendizajes del Desarrollo (Registro Metacognitivo)

Este registro documenta las lecciones aprendidas durante el desarrollo para mejorar la eficiencia y la calidad en futuras interacciones.

### **Entorno y Herramientas**

-   **Ejecución de Scripts:** Es mandatorio usar `uv run` para ejecutar cualquier script de Python (`uv run python mi_script.py`). Esto asegura que se resuelvan las dependencias del proyecto y evita `ModuleNotFoundError`.
-   **Comandos de Shell:** Los comandos de shell pueden variar entre SO. `mkdir` en Windows/PowerShell no maneja la creación de múltiples directorios en una sola línea de la misma forma que en Linux. Se debe verificar la sintaxis o proceder de forma individual y segura.

### **Flujo de Trabajo (TDD)**

-   **Verificación > Existencia:** No se debe marcar una tarea como completa solo por la existencia de un archivo. Es crucial verificar que el contenido y la funcionalidad del archivo cumplen con los requisitos de la prueba y la User Story. (Lección de la User Story 1.2).
-   **Integración Funcional:** La integración de un script (ej. `preprocess.py`) en el pipeline no significa solo ejecutarlo, sino refactorizar su lógica en funciones reutilizables que puedan ser llamadas y probadas dentro del proyecto.

### **Implementación y Depuración**

-   **Procesamiento de Jerarquías:** Para procesar datos con estructura jerárquica (como los títulos y capítulos en Markdown), un enfoque basado en una pila (stack) es más robusto y fiable que expresiones regulares simples o iteraciones lineales.
-   **Uso de la Herramienta `replace`:** Esta herramienta requiere una coincidencia exacta. Para modificaciones complejas o cuando hay múltiples ocurrencias ambiguas, el patrón `read_file -> modificar en memoria -> write_file` es una alternativa más segura y efectiva.
