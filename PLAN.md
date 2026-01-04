# **Plan de Implementación: PoC RAG "Derechos Laborales (CST Colombia)"**

---

#### **Filosofía Guía:**
*   **Test-Driven Development (TDD):** Para cada funcionalidad, primero se escribirá un test que falle, luego el código para que pase, y finalmente se refactorizará.
*   **Historias de Usuario (User Stories):** Cada bloque de trabajo se enmarca en una necesidad del usuario o del desarrollador para guiar el propósito de la implementación.
*   **Fases (Sprints):** El desarrollo se divide en fases lógicas, donde cada una entrega un incremento funcional y probado del producto.

---

### **Fase 0: Fundación y Configuración del Proyecto (Sprint 0)**

**Objetivo:** Establecer la estructura del proyecto, dependencias y los modelos de datos base que se usarán en toda la aplicación.

**User Story 0.1: Configuración del Entorno**
> **Como** desarrollador,
> **quiero** una estructura de repositorio organizada y las dependencias del proyecto definidas,
> **para que** pueda empezar a desarrollar de manera ordenada y reproducible.

**Tareas (Ciclo TDD):**
- [x] **Estructura:** Crear la estructura de directorios recomendada en `ARCHITECTURE.md` (`app/`, `graph/`, `retrieval/`, `data_pipeline/`, etc.)
- [x] **Configuración proyecto:** usa uv init para crear el proyecto.
- [x] **Dependencias:** Añadir las librerías iniciales: `pydantic`, `langchain`, `streamlit`, `pytest`, `rank-bm25`, etc.
- [x] **Configuración de Tests:** Configurar `pytest` para que descubra y ejecute tests en el proyecto.

**User Story 0.2: Definición de Modelos de Datos (Pydantic)**
> **Como** desarrollador,
> **quiero** implementar los contratos de datos (data contracts) usando Pydantic,
> **para que** asegure la validación, consistencia y tipado estático en toda la aplicación.

**Tareas (Ciclo TDD):**
- [x] **Test:** Escribir tests para cada modelo de Pydantic (`ApiKeys`, `RetrievalSettings`, `DocumentChunk`, `RetrievalHit`, etc.) que verifiquen la correcta creación, validación de tipos y valores por defecto.
- [x] **Implementación:** Crear un módulo (ej. `core/models.py`) y traducir las especificaciones de `ARCHITECTURE.md` a modelos `pydantic.BaseModel`.
- [x] **Refactor:** Asegurar que los modelos sean inmutables (`frozen=True`) donde sea aplicable, siguiendo la especificación.

---

### **Fase 1: El Corazón del Retrieval (Backend Core)**

**Objetivo:** Implementar el pipeline de ingestión de datos y el sistema de recuperación híbrida (BM25 + Vectorial) funcional y probado.

**User Story 1.1: Procesamiento del Markdown Fuente a JSONL**
> **Como** desarrollador,
> **quiero** un script que convierta el Código Sustantivo del Trabajo de un archivo Markdown a un `cst.jsonl` estructurado,
> **para que** el pipeline de ingestión tenga una fuente de datos canónica y reproducible.

**Tareas (Ciclo TDD):**
- [x] **Test:** Escribir un test que procese un fragmento de Markdown y verifique la correcta extracción de artículos, estructura y texto.
- [x] **Implementación:** Crear un script en `data_pipeline/markdown_to_jsonl.py` que parsee el archivo Markdown y genere el `cst.jsonl`.
- [x] **Refactor:** Asegurar que el parsing sea robusto y el script sea fácil de mantener.

**User Story 1.2: Ingestión y Chunking de Datos desde JSONL**
> **Como** desarrollador,
> **quiero** un script que procese el archivo `cst.jsonl` y lo transforme en una colección de `DocumentChunk`,
> **para que** los datos estén listos para ser indexados.

**Tareas (Ciclo TDD):**
- [x] **Test:** Escribir un test que lea una línea de un `jsonl` de prueba y verifique que se instancia un objeto `DocumentChunk` válido.
- [x] **Implementación:** Crear el script en `data_pipeline/ingest_cst.py` que cargue el archivo y valide cada línea con el modelo Pydantic.
- [x] **Refactor:** Organizar el código para que sea modular y reutilizable.

**User Story 1.3: Implementación del Retriever Lexical (BM25)**
> **Como** usuario,
> **quiero** que el sistema recupere artículos relevantes basados en palabras clave exactas (ej. "indemnización"),
> **para que** pueda encontrar información precisa sobre términos específicos.

**Tareas (Ciclo TDD):**
- [x] **Test:** Escribir un test para la clase `BM25Retriever`. Debe indexar un corpus de prueba (2-3 `DocumentChunk`s) y afirmar que el método `search` devuelve los `RetrievalHit`s esperados y ordenados.
- [x] **Implementación:** Implementar la clase `BM25Retriever` en `retrieval/bm25.py` usando `rank-bm25`, cumpliendo con la interfaz definida.
- [x] **Refactor:** Aislar la lógica de indexación y búsqueda.

**User Story 1.4: Implementación del Retriever Vectorial**
> **Como** usuario,
> **quiero** que el sistema recupere artículos relevantes basados en el significado semántico de mi pregunta,
> **para que** encuentre respuestas aunque no use las palabras exactas del texto legal.

**Tareas (Ciclo TDD):**
- [x] **Test:** Escribir un test para `VectorRetriever`. Usar un mock de la API de Jina y un vector store en memoria (ej. `FAISS` o `Chroma` efímero) para verificar que el método `search` retorna los `RetrievalHit`s correctos.
- [x] **Implementación:** Implementar la clase `VectorRetriever` en `retrieval/vector_store.py` usando `JinaEmbeddings` y `FAISS`.
- [x] **Refactor:** Abstraer el cliente de embeddings y el vector store para facilitar futuros cambios.

**User Story 1.5: Fusión Híbrida**
> **Como** usuario,
> **quiero** que los resultados de búsqueda combinen la relevancia lexical y semántica,
> **para que** la lista de documentos recuperados sea la más completa y precisa posible.

**Tareas (Ciclo TDD):**
- [x] **Test:** Escribir un test para `HybridRetriever`. Usar mocks de `BM25Retriever` y `VectorRetriever`. Verificar que el método `retrieve` llama a ambos, y que la lógica de fusión RRF se aplica correctamente según el `alpha` provisto.
- [x] **Implementación:** Implementar la clase `HybridRetriever` en `retrieval/fusion.py`.
- [x] **Refactor:** Parametrizar las constantes de la fusión (como `rrf_k`) a través de `RetrievalSettings`.

---

### **Fase 2: Orquestación y Generación (LangGraph & LLM)**

**Objetivo:** Construir el grafo de LangGraph que orqueste el flujo de recuperación, verifique la suficiencia de evidencia y genere una respuesta fundamentada.

**User Story 2.1: Implementación del Grafo y Nodos Base**
> **Como** desarrollador,
> **quiero** un esqueleto del grafo LangGraph con su estado y nodos principales,
> **para que** pueda orquestar el flujo completo de la consulta.

**Tareas (Ciclo TDD):**
- [x] **Test:** Escribir un test que compile el grafo y ejecute una pasada con datos mock, verificando que el estado (`State`) se actualiza correctamente en cada nodo (ej. de `NormalizeQuery` a `HybridRetrieve`).
- [x] **Implementación:** Crear el `RagGraph` en `graph/rag_graph.py` y los archivos de nodos en `graph/nodes/`, implementando inicialmente `NormalizeQuery` y conectándolo con el `HybridRetriever` de la Fase 1.
- [x] **Refactor:** Definir el `State` como un modelo Pydantic para consistencia.

**User Story 2.2: Implementación del "Sufficiency Gate"**
> **Como** usuario,
> **quiero** que el sistema evite darme respuestas si no tiene suficiente información,
> **para que** no confíe en información mal fundamentada o "alucinada".

**Tareas (Ciclo TDD):**
- [x] **Test:** Escribir tests para `SufficiencyChecker`. Probar diferentes escenarios: sin hits, con hits de bajo score, con suficientes hits de buen score. Verificar que el `SufficiencyResult` (`ok=True/False`) es el esperado.
- [x] **Implementación:** Implementar la lógica en `graph/nodes/sufficiency.py` y añadir el nodo y el borde condicional (`conditional edge`) en el `RagGraph`.
- [x] **Refactor:** Hacer que los umbrales (ej. `min_docs`) sean configurables a través de `RetrievalSettings`.

**User Story 2.3: Generación de Respuesta Grounded**
> **Como** usuario,
> **quiero** una respuesta en lenguaje natural que esté basada en la evidencia y cite los artículos del CST,
> **para que** pueda entender la respuesta y verificar su fuente.

**Tareas (Ciclo TDD):**
- [x] **Actualizar Estado:** Extender `RagState` en `graph/state.py` para que pueda almacenar la respuesta generada y la lista de citas.
- [x] **Crear Prueba Unitaria:** Escribir un test para `AnswerGenerator`. Usar un LLM mock. Verificar que el prompt enviado al LLM contiene el contexto y las instrucciones correctas ("responde solo con esta evidencia", "cita los artículos"). Probar que la función extrae correctamente las citas de una respuesta simulada del LLM.
- [x] **Implementación de Nodo:** Implementar `AnswerGenerator` en `graph/nodes/generate.py` y el módulo `graph/prompts.py` para mantener los prompts organizados y separarlos de la lógica.
- [x] **Integración en Grafo:** Conectar `AnswerGenerator` en el grafo. El camino de "documentos suficientes" del `sufficiency_checker` debe apuntar al nuevo nodo `AnswerGenerator`.
- [x] **Actualizar Prueba de Grafo:** Modificar el test principal del grafo (`test_rag_graph.py`) para reflejar el nuevo flujo y el estado final esperado.

----------

### **Fase 2.5: Pruebas de Integración de Backend (E2E)**

**Objetivo:** Validar que todos los componentes del backend (pipeline de datos, retrievers, grafo LangGraph, y LLM real) funcionan en conjunto de forma correcta.

**User Story 2.5.1: Ejecución del Flujo RAG de Extremo a Extremo**
> **Como** desarrollador,
> **quiero** una prueba de integración que ejecute el grafo RAG completo con componentes reales (LLM, Embeddings),
> **para que** pueda asegurar que todas las partes del backend funcionan juntas como se espera.

**Tareas:**
- [x] **Configuración de API Keys:** Asegurar que las API Keys (GOOGLE_API_KEY, JINA_API_KEY) se cargan correctamente desde el entorno (via Pydantic BaseSettings).
- [x] **Implementación del Test:** Crear el archivo `tests/test_integration.py` con las fixtures para inicializar los retrievers (BM25, Vector, Híbrido) con un corpus limitado, un LLM real (Gemini), y construir e invocar el `RagGraph`.
- [x] **Aserciones:** Verificar que la pregunta de prueba es respondida, se citan los artículos correctos y el flujo del grafo es el esperado (incluyendo el "sufficiency gate").
- [x] **Ejecución y Depuración:** Ejecutar el test de integración y depurar cualquier problema de configuración, importación o lógica que surja.

---

### **Fase 2.6: Persistencia del Vector Store**

**Objetivo:** Optimizar el proceso de recuperación vectorial persistiendo el índice FAISS a disco, permitiendo una inicialización más rápida.

**User Story 2.6.1: Persistencia y Carga del Vector Store FAISS**
> **Como** desarrollador,
> **quiero** que el `VectorRetriever` guarde el índice FAISS a disco después de su creación y lo cargue si ya existe,
> **para que** la inicialización del sistema sea más rápida y no se recalculen los embeddings innecesariamente.

**Tareas (Ciclo TDD):**
- [x] **Verificar modelo Jina:** Investigar cuál es el nombre de modelo de Jina Embeddings v3 para `langchain_community.embeddings.JinaEmbeddings` (se determinó `jina-embeddings-v3`).
- [x] **Modificar `VectorRetriever`:** Implementar la lógica de persistencia/carga de FAISS y actualizar el `model_name` de Jina Embeddings a `jina-embeddings-v3`.
- [x] **Actualizar `tests/test_integration.py`:** Modificar la fixture `vector_retriever` para pasar un `faiss_index_path` temporal y asegurar la limpieza.
- [x] **Ejecutar la prueba de integración:** Verificar que todo el flujo funcione con la nueva lógica de persistencia y el modelo Jina v3.

---

### **Fase 3: Interfaz de Usuario y Conexión (Streamlit)**

**Objetivo:** Desarrollar la interfaz de usuario en Streamlit y conectarla al backend de LangGraph.

**User Story 3.1: UI de Chat y Visualización de Respuestas**
> **Como** usuario,
> **quiero** una interfaz de chat para hacer preguntas y ver las respuestas y sus fuentes de forma clara,
> **para que** la interacción con el sistema sea sencilla e intuitiva.

**Tareas (TDD/Integration-driven):**
- [x] **Test (Integración):** Tests existentes verifican que el `UiPayload` se genera correctamente en el grafo.
- [x] **Implementación:**
    - [x] Crear `app/streamlit_app.py` con la estructura básica: área de chat y sidebar.
    - [x] Implementar el nodo `FormatForUI` que prepara el payload final.
    - [x] Conectar la entrada del usuario de Streamlit para que invoque al grafo compilado.
    - [x] Renderizar la respuesta (`answer_markdown`) y las fuentes (`sources`) en la UI.
- [ ] **Refactor:** Modularizar los componentes de la UI en `app/ui_components.py` (opcional).

**User Story 3.2: Controles y Configuración en la UI**
> **Como** usuario,
> **quiero** poder configurar las API Keys y los parámetros de búsqueda en la UI,
> **para que** pueda ajustar el comportamiento del sistema a mis necesidades.

**Tareas:**
- [x] **Implementación:** Añadir los widgets de Streamlit en la sidebar: `st.text_input(type="password")` para las keys, sliders para `alpha` y `k_final`, y un toggle para el "modo estricto".
- [x] **Conexión:** Vincular los valores de estos widgets al `st.session_state` y pasarlos al grafo a través de los objetos `ApiKeys` y `RetrievalSettings`.
- [x] **Verificación:** Probar manualmente en la UI que los cambios en los controles afectan la respuesta (ej. mover `alpha` a 0 debería dar resultados puramente lexicales).

---

### **Fase 4: Funcionalidades Avanzadas y Refinamiento**

**Objetivo:** Implementar las características opcionales pero de alto impacto como el reranking y mejorar la robustez.

**User Story 4.1: Reranking Opcional con Cohere**
> **Como** usuario,
> **quiero** que los documentos recuperados sean reordenados por un modelo especializado,
> **para que** los fragmentos más relevantes aparezcan primero y la respuesta sea de mayor calidad.

**Tareas (Ciclo TDD):**
- [ ] **Test:** Escribir un test para `Reranker`. Usar un mock de la API de Cohere. Verificar que el nodo recibe una lista de hits, los procesa y devuelve una lista reordenada y truncada. Probar el fallback: si el mock de la API falla, el test debe verificar que se devuelven los hits originales sin cambios.
- [ ] **Implementación:** Implementar el nodo `CohereRerank` en `graph/nodes/rerank.py`. Añadir la lógica condicional en `RagGraph` para activar este nodo solo si `use_rerank` está activo y la `cohere_api_key` existe.
- [ ] **Refactor:** Centralizar el manejo de clientes de API (Jina, Cohere) en un solo lugar.

---

### **Fase 5: Evaluación Rigurosa con RAGAS**

**Objetivo:** Implementar evaluación automatizada del sistema RAG usando métricas estándar de RAGAS para medir objetivamente la calidad del sistema.

**User Story 5.1: Evaluación Automatizada con RAGAS**
> **Como** desarrollador,
> **quiero** evaluar el sistema RAG con métricas objetivas (context precision, context recall, faithfulness, answer relevancy),
> **para que** pueda medir la calidad del sistema y detectar áreas de mejora.

**Tareas:**
- [x] **Instalación de Dependencias:** Agregar `ragas>=0.4.2` y `datasets>=4.4.2` al proyecto.
- [x] **Crear Dataset de Evaluación:** Elaborar `cst_evaluation_dataset.csv` con 20 preguntas representativas del CST, incluyendo ground truth y artículos esperados.
- [x] **Implementar Script de Evaluación:** Crear `evals/evaluate_rag.py` que:
  - Inicialice el sistema RAG completo (retrievers + grafo + LLM)
  - Ejecute queries sobre el dataset de evaluación
  - Evalúe con métricas RAGAS usando Gemini como LLM evaluador
  - Guarde resultados con timestamp en `evals/experiments/`
- [x] **Ejecutar Evaluación Completa:** Correr evaluación con las 20 preguntas y analizar resultados.
- [x] **Documentar Hallazgos:** Crear `EVALUATION_REPORT.md` con:
  - Análisis detallado de cada métrica
  - Identificación de fortalezas y debilidades
  - Recomendaciones priorizadas de mejora

**Resultados Obtenidos:**
- Context Recall: **1.0000** ✅ (Excelente recuperación)
- Faithfulness: **0.9635** ✅ (Alta fidelidad, pocas alucinaciones)
- Answer Relevancy: **0.8155** ⚠️ (Aceptable, mejorable)
- Context Precision: **NaN** ❌ (Requiere corrección técnica)

**Próximos Pasos Identificados:**
1. Corregir fallo de Context Precision
2. Investigar pregunta con Answer Relevancy = 0.0
3. Optimizar prompts para mayor consistencia
4. Ampliar dataset de evaluación

---

### **Fase 6: Pruebas End-to-End y Preparación para Despliegue**

**Objetivo:** Realizar pruebas completas, asegurar la calidad y preparar la PoC para ser compartida.

**Tareas:**
- [ ] **Documentación:** Escribir un `README.md` claro con instrucciones de instalación y ejecución.
- [ ] **Limpieza de código:** Revisar el código, añadir docstrings y asegurar que los logs no expongan información sensible.
