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
- [x] **Test:** Escribir un test para `Reranker`. Usar un mock de la API de Cohere. Verificar que el nodo recibe una lista de hits, los procesa y devuelve una lista reordenada y truncada. Probar el fallback: si el mock de la API falla, el test debe verificar que se devuelven los hits originales sin cambios.
- [x] **Implementación:** Implementar el nodo `CohereRerank` en `graph/nodes/rerank.py`. Añadir la lógica condicional en `RagGraph` para activar este nodo solo si `use_rerank` está activo y la `cohere_api_key` existe.
- [x] **Refactor:** El manejo de clientes de API está centralizado en los modelos ApiKeys y RetrievalSettings.
- [x] **Integration:** Añadir el nodo rerank al flujo del grafo después de la recuperación y antes de la verificación de suficiencia.
- [x] **Testing:** Agregar tests de integración para verificar el reranking con y sin Cohere API key.

**Resultados de Implementación:**
- ✅ Nodo `rerank_documents` implementado en `graph/nodes/rerank.py`
- ✅ 7 tests unitarios pasando para el nodo de reranking
- ✅ Integración completa en RagGraph con soporte para ApiKeys y RetrievalSettings
- ✅ Fallback graceful cuando Cohere API key no está disponible o falla
- ✅ Soporte para modelo `rerank-multilingual-v3.0` (soporta español)
- ✅ Todos los tests (67) pasando correctamente
- ✅ Dependencia `cohere>=5.20.1` agregada al proyecto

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

### **Fase 6: Documentación para Usuarios y Desarrolladores**

**Objetivo:** Crear documentación completa que haga el proyecto accesible tanto para usuarios finales como para desarrolladores que quieran contribuir.

**User Story 6.1: README.md Completo y Accesible**
> **Como** usuario o desarrollador colombiano que encuentra este proyecto,
> **quiero** entender rápidamente qué hace, por qué existe y cómo usarlo,
> **para que** pueda beneficiarme del proyecto o contribuir a él.

**Tareas:**
- [x] **Contexto del Problema:** Explicar el CST y por qué es difícil acceder a esta información.
- [x] **Solución Propuesta:** Describir cómo este chatbot ayuda con lenguaje claro.
- [x] **Demo Visual:** Agregar screenshots o GIF de la aplicación en uso.
- [x] **Instalación Paso a Paso:** Guía detallada desde cero (Python, uv, API keys).
- [x] **Uso Básico:** Ejemplos de preguntas que se pueden hacer.
- [x] **Arquitectura Overview:** Diagrama simple del flujo RAG.
- [x] **Stack Tecnológico:** Lista de tecnologías usadas con enlaces.
- [x] **Badges:** Agregar badges de tests, cobertura, licencia.

**User Story 6.2: Variables de Entorno Documentadas**
> **Como** nuevo desarrollador,
> **quiero** saber qué API keys necesito y cómo configurarlas,
> **para que** pueda correr el proyecto localmente sin adivinar.

**Tareas:**
- [x] **Crear .env.example:** Template con todas las variables necesarias.
- [x] **Documentar cada variable:** Explicar para qué sirve cada API key y dónde obtenerla.
- [x] **Configuración Opcional:** Distinguir entre obligatorias y opcionales.

---

### **Fase 7: Contribución y Comunidad Open Source**

**Objetivo:** Establecer las bases para una comunidad open source saludable, especialmente en el contexto colombiano donde la cultura de contribución está en desarrollo.

**User Story 7.1: Guías de Contribución**
> **Como** desarrollador que quiere contribuir,
> **quiero** saber cómo hacerlo correctamente,
> **para que** mis contribuciones sean aceptadas y útiles.

**Tareas:**
- [x] **CONTRIBUTING.md:** Crear guía de contribución que incluya:
  - Cómo hacer fork y clonar el repo
  - Cómo crear un branch
  - Estándares de código (TDD, commits semánticos en español)
  - Proceso de Pull Request
  - Cómo correr los tests
  - Áreas donde se necesita ayuda
- [x] **CODE_OF_CONDUCT.md:** Código de conducta inclusivo y respetuoso.
- [x] **Issue Templates:** Crear templates para:
  - [x] Bug report
  - [x] Feature request
  - [x] Pregunta sobre el CST (mejora de dataset)
  - [ ] Respuesta incorrecta (feedback de calidad)
- [ ] **Pull Request Template:** Template con checklist.

**User Story 7.2: Roadmap y Visión del Proyecto**
> **Como** potencial colaborador,
> **quiero** entender hacia dónde va el proyecto,
> **para que** pueda alinear mis contribuciones con la visión.

**Tareas:**
- [ ] **ROADMAP -> PLAN.md:** Crear roadmap público con:
  - [x] Historias de usuario realizadas
  - [ ] Visión a largo plazo (democratizar acceso a info legal en Colombia)
  - [ ] Próximas features planeadas
  - [ ] Ideas para explorar (voz, WhatsApp bot, etc.)
  - [ ] Cómo votar o proponer nuevas ideas

---

### **Fase 8: Legal, Licenciamiento y Disclaimers**

**Objetivo:** Establecer claramente los términos legales del proyecto y proteger tanto a usuarios como a mantenedores.

**User Story 8.1: Licencia Open Source**
> **Como** usuario o desarrollador,
> **quiero** saber bajo qué términos puedo usar y modificar este código,
> **para que** sepa mis derechos y obligaciones.

**Tareas:**
- [x] **Elegir Licencia:** Decidir entre MIT, Apache 2.0, o GPLv3.
  - Recomendación: MIT (más permisiva, fomenta adopción)
- [x] **Agregar LICENSE:** Archivo de licencia en la raíz.
- [x] **Headers de Licencia:** Considerar agregar headers a archivos clave.

**User Story 8.2: Disclaimers Legales**
> **Como** mantenedor del proyecto,
> **quiero** dejar claro que esto no es asesoría legal,
> **para que** los usuarios entiendan las limitaciones y yo esté protegido.

**Tareas:**
- [x] **Disclaimer en README:** Sección clara sobre limitaciones.
- [x] **Disclaimer en UI:** Mensaje visible en la aplicación (ya existe, verificar).
- [x] **LEGAL.md:** Documento detallado con:
  - Fuente de los datos (CST oficial)
  - Actualización de datos (cuándo se actualizó)
  - Limitaciones del sistema (puede tener errores)
  - No sustituye asesoría legal profesional
  - Contacto para correcciones

---

### **Fase 9: Calidad de Código y Tooling**

**Objetivo:** Establecer herramientas automáticas que mantengan la calidad del código y faciliten la contribución.

**User Story 9.1: Linting y Formateo Automático**
> **Como** contribuidor,
> **quiero** que el código se formatee automáticamente,
> **para que** no pierda tiempo en detalles de estilo.

**Tareas:**
- [x] **Configurar Ruff:** Linter moderno y rápido para Python.
- [x] **Configurar Black/Ruff Format:** Formateo automático.
- [x] **Configurar mypy:** Type checking estático.
- [x] **pyproject.toml:** Centralizar configuración de herramientas.
- [x] **Pre-commit hooks:** Instalar hooks que corran antes de commit:
  - Formateo automático
  - Linting
  - Type checking
  - Tests rápidos

**User Story 9.2: Integración Continua (CI/CD)**
> **Como** mantenedor,
> **quiero** que los tests corran automáticamente en cada PR,
> **para que** detecte problemas antes de mergear.

**Tareas:**
- [ ] **GitHub Actions:** Crear workflow de CI que:
  - Corra tests en cada push/PR
  - Verifique linting
  - Calcule cobertura de tests
  - Publique resultados en PR
- [ ] **Coverage Badge:** Agregar badge de cobertura a README.
- [ ] **Test en Múltiples Versiones:** Python 3.11, 3.12, 3.13.

---

### **Fase 10: Deployment y Producción**

**Objetivo:** Facilitar el despliegue del proyecto en diferentes plataformas y ambientes.

**User Story 10.1: Containerización**
> **Como** usuario o DevOps,
> **quiero** poder desplegar la aplicación con Docker,
> **para que** sea fácil de distribuir y mantener.

**Tareas:**
- [x] **Dockerfile:** Crear Dockerfile optimizado multi-stage.
- [x] **docker-compose.yml:** Para desarrollo local fácil.
- [x] **.dockerignore:** Excluir archivos innecesarios.
- [x] **Health check:** Endpoint para verificar estado del servicio.

**User Story 10.2: Guías de Deployment**
> **Como** usuario que quiere hostear la app,
> **quiero** guías para diferentes plataformas,
> **para que** pueda elegir la que me convenga.

**Tareas:**
- [ ] **DEPLOYMENT.md:** Crear guía con instrucciones para:
  - Railway
  - Render
  - Fly.io
  - Google Cloud Run
  - Self-hosting con Docker
- [ ] **Costos Estimados:** Tabla comparativa de costos.
- [ ] **Configuración de Secretos:** Cómo manejar API keys en producción.
- [x] **Soporte .env:** Asegurar que el sistema cargue variables desde `.env` cuando no estén en el entorno del sistema (útil para desarrollo local y algunos servicios de deployment).

---

### **Fase 11: Sistema de Feedback y Mejora Continua**

**Objetivo:** Crear un loop de retroalimentación que permita mejorar continuamente la calidad de las respuestas basándose en uso real.

**User Story 11.1: Feedback en la Aplicación**
> **Como** usuario,
> **quiero** poder reportar si una respuesta fue útil o incorrecta,
> **para que** el sistema mejore con el tiempo.

**Tareas:**
- [ ] **UI de Feedback:** Agregar botones "👍 Útil" / "👎 No útil" después de cada respuesta.
- [ ] **Formulario de Reporte:** Si marca "No útil", permitir:
  - Explicar qué estuvo mal
  - Sugerir respuesta correcta
  - Indicar artículos relevantes omitidos
- [ ] **Almacenamiento de Feedback:** Decidir dónde guardar:
  - Opción simple: GitHub Issues automáticos
  - Opción avanzada: Base de datos
- [ ] **Privacy:** Asegurar que no se guarde info personal.

**User Story 11.2: Proceso de Mejora Basado en Feedback**
> **Como** mantenedor,
> **quiero** un proceso claro para incorporar feedback,
> **para que** las mejoras sean sistemáticas.

**Tareas:**
- [ ] **Documentar Proceso:** En CONTRIBUTING.md, explicar:
  - Cómo revisar feedback acumulado
  - Cómo mejorar el dataset basado en errores
  - Cómo ajustar prompts basado en patrones
  - Cómo re-evaluar con RAGAS después de cambios
- [ ] **Métricas de Feedback:** Dashboard simple con:
  - % de respuestas positivas vs negativas
  - Categorías de problemas comunes
  - Preguntas sin respuesta satisfactoria
- [ ] **Changelog:** Mantener CHANGELOG.md con mejoras basadas en feedback.

**User Story 11.3: Monitoreo de Calidad**
> **Como** mantenedor,
> **quiero** monitorear la calidad de respuestas en producción,
> **para que** detecte degradación o problemas.

**Tareas:**
- [ ] **Logging Estructurado:** Implementar logs que capturen:
  - Pregunta (anonimizada)
  - Artículos recuperados
  - Score de suficiencia
  - Latencia
  - Errores
- [ ] **Métricas Básicas:** Opcional, usar servicio gratuito para trackear:
  - Queries por día
  - Latencia promedio
  - Tasa de error
  - Distribución de temas consultados
- [ ] **Alertas:** Notificación si algo falla críticamente.

---

### **Fase 12: Contexto y Accesibilidad Colombiana**

**Objetivo:** Adaptar el proyecto específicamente para el contexto colombiano, haciéndolo más accesible y relevante culturalmente.

**User Story 12.1: Explicación del CST para Público General**
> **Como** usuario colombiano sin conocimiento legal,
> **quiero** entender qué es el CST y por qué es importante,
> **para que** valore la herramienta y la use correctamente.

**Tareas:**
- [ ] **Sección en README:** "¿Qué es el Código Sustantivo del Trabajo?"
  - Historia breve del CST en Colombia
  - Qué derechos cubre
  - Por qué es importante conocerlo
  - Estadísticas de informalidad laboral en Colombia
- [ ] **Landing Page (Opcional):** Crear página estática simple con:
  - Explicación accesible del problema
  - Demo interactivo
  - Casos de uso comunes (liquidación, horas extras, etc.)

**User Story 12.2: Enlaces a Recursos Oficiales**
> **Como** usuario,
> **quiero** acceso a fuentes oficiales del gobierno colombiano,
> **para que** pueda verificar información o buscar ayuda profesional.

**Tareas:**
- [ ] **Recursos en README/UI:** Agregar enlaces a:
  - MinTrabajo (Ministerio del Trabajo)
  - Texto oficial del CST actualizado
  - Inspecciones de trabajo regionales
  - Líneas de denuncia de violaciones laborales
  - Organizaciones de apoyo legal gratuito
- [ ] **Cuándo buscar ayuda profesional:** Guía de cuándo contactar un abogado.

**User Story 12.3: Casos de Uso Colombianos**
> **Como** usuario colombiano,
> **quiero** ver ejemplos relevantes a mi contexto,
> **para que** entienda cómo usar la herramienta para mis necesidades.

**Tareas:**
- [ ] **Ejemplos en README:** Agregar casos de uso concretos:
  - "Me despidieron sin justa causa, ¿a qué tengo derecho?"
  - "¿Cuánto deben pagarme de prima este mes?"
  - "Mi empleador no me ha pagado cesantías, ¿qué hago?"
  - "Trabajo más de 8 horas diarias, ¿me deben pagar horas extras?"
- [ ] **FAQs:** Sección de preguntas frecuentes con respuestas directas.

---

### **Fase 13: Pruebas End-to-End y Validación Final**

**Objetivo:** Realizar pruebas exhaustivas del sistema completo y validar con usuarios reales antes del lanzamiento.

**User Story 13.1: Suite de Pruebas Manuales**
> **Como** tester,
> **quiero** una lista de pruebas manuales para verificar la aplicación,
> **para que** asegure que todo funciona antes de lanzar.

**Tareas:**
- [ ] **Documento de Test Cases:** Crear `evals/MANUAL_TESTS.md` con:
  - Instalación desde cero
  - Configuración de API keys
  - UI responsive (mobile/desktop)
  - Flujo completo de pregunta-respuesta
  - Manejo de errores (sin API keys, sin conexión)
  - Casos edge (preguntas ambiguas, off-topic)
- [ ] **Ejecutar Test Cases:** Correr cada caso y documentar resultados.

**User Story 13.2: Beta Testing con Usuarios Reales**
> **Como** creador del proyecto,
> **quiero** que usuarios reales prueben la aplicación,
> **para que** detecte problemas de usabilidad y calidad de respuestas.

**Tareas:**
- [ ] **Reclutar Beta Testers:** 5-10 personas (estudiantes, trabajadores, RH).
- [ ] **Guía de Beta Testing:** Documento con:
  - Qué probar
  - Cómo reportar problemas
  - Preguntas de feedback
- [ ] **Sesiones de Testing:** Observar uso y tomar notas.
- [ ] **Incorporar Feedback:** Iterar basado en resultados.

**User Story 13.3: Validación Legal (Opcional pero Recomendado)**
> **Como** creador responsable,
> **quiero** que un abogado laboralista revise algunas respuestas,
> **para que** valide la precisión del sistema.

**Tareas:**
- [ ] **Seleccionar Preguntas:** 20 preguntas clave del dataset.
- [ ] **Generar Respuestas:** Correr el sistema y guardar respuestas.
- [ ] **Revisión Legal:** Conseguir abogado laboralista que revise.
- [ ] **Documentar Resultados:** Crear reporte de validación legal.
- [ ] **Agregar Disclaimer:** Si hay limitaciones identificadas, documentarlas.

---

### **Fase 14: Mejoras Post-Feedback y Rediseño UX (Sprint de Refinamiento)**

**Objetivo:** Implementar las mejoras críticas identificadas en la retroalimentación de usuarios reales, enfocándose en protección de costos, guardrails de calidad y una experiencia de usuario diferenciadora que facilite la comprensión del CST.

**Contexto:** Esta fase surge después de pruebas con usuarios reales. Ver análisis completo en `feedback.md` y propuesta de diseño en `ai_docs/propuesta_ux_ui.md`.

**Filosofía de Diseño:**
> "Chat primero. Respuesta corta siempre. Profundidad bajo demanda. Y una navegación no lineal que convierta el CST en un 'mapa de rutas' más que en un libro."

---

#### **Sprint 14.1: Protección y Guardrails (Backend Crítico)** ✅ COMPLETADO

**User Story 14.1.1: Rate Limiting para Protección de Costos**
> **Como** creador del proyecto que paga por tokens,
> **quiero** limitar el uso cuando se usan credenciales por defecto,
> **para que** no haya abuso que genere costos insostenibles.

**Tareas (Ciclo TDD):**
- [x] **Test:** Escribir test en `tests/app/test_rate_limiter.py` que verifique:
  - Contador de preguntas se incrementa correctamente
  - Se bloquea después de 5 preguntas con API keys por defecto
  - Se permite uso ilimitado con API keys propias del usuario
- [x] **Implementación:** Crear `app/rate_limiter.py` con:
  - Clase `RateLimiter` que maneja contador en session_state
  - Método `is_default_keys()` para detectar si son keys por defecto
  - Método `can_make_query()` que retorna True/False
  - Método `increment_and_check()`
- [x] **Integración:** Modificar `app/streamlit_app.py` para:
  - Inicializar rate limiter en session_state
  - Verificar límite antes de procesar pregunta
  - Mostrar mensaje claro: "Has usado X/5 preguntas de tu sesión gratuita. Configura tus propias API keys en la sidebar para uso ilimitado."
- [x] **Refactor:** Agregar reset de contador cuando usuario cambia API keys.

**Prioridad:** 🔴 CRÍTICA (protección de costos)
**Estado:** ✅ 14 tests pasando

---

**User Story 14.1.2: Scope Check - Guardrails de Dominio** ✅ COMPLETADO
> **Como** usuario,
> **quiero** que el sistema me indique cuando hago preguntas fuera del CST,
> **para que** no pierda tiempo esperando respuestas sobre temas no cubiertos.

**Tareas (Ciclo TDD):**
- [x] **Test:** Escribir tests en `tests/graph/nodes/test_scope_check.py`:
  - Pregunta dentro de scope (laboral) → `is_in_scope=True`
  - Pregunta fuera de scope (ej. "¿Cómo cocinar arroz?") → `is_in_scope=False`
  - Pregunta ambigua → manejo apropiado
- [x] **Implementación:** Crear `graph/nodes/scope_check.py`:
  - Nodo `check_scope` que usa LLM para clasificar pregunta
  - Prompt específico: "¿Esta pregunta está relacionada con el Código Sustantivo del Trabajo de Colombia?"
  - Retorna booleano y razón
- [x] **Integración en Grafo:** Modificar `graph/rag_graph.py`:
  - Añadir nodo `scope_check` después de `normalize_query`
  - Agregar conditional edge: si out of scope → `end_out_of_scope`, si in scope → `retrieval`
- [x] **Actualizar Estado:** Agregar campo `is_in_scope: bool` y `scope_message: str` a `RagState`
- [x] **UI:** Modificar `format_for_ui` para mostrar mensaje amigable cuando está out of scope:
  - "Esta pregunta está fuera del alcance del CST. Te puedo ayudar con temas como: contratos, despidos, liquidaciones, jornadas, etc."
- [x] **Refactor:** Hacer el prompt de clasificación configurable.

**Prioridad:** 🔴 ALTA (calidad + costos)
**Estado:** ✅ 10 tests pasando, integrado en el grafo

---

**User Story 14.1.3: Memoria Conversacional Limitada** ✅ COMPLETADO
> **Como** sistema,
> **quiero** mantener solo los últimos 3 turnos de conversación,
> **para que** el contexto del LLM sea manejable y relevante.

**Tareas:**
- [x] **Test:** Escribir test en `tests/app/test_conversation_memory.py`:
  - Simular 10 mensajes (5 pares usuario-asistente)
  - Verificar que solo se mantienen últimos 6 mensajes (3 pares)
  - Verificar que mensaje de sistema se preserva
- [x] **Implementación:** Crear función `manage_conversation_memory()` en `app/streamlit_app.py`:
  - Mantener 1 mensaje sistema + últimos 6 mensajes
  - Implementar lógica de ventana deslizante
- [x] **Integración:** Llamar a esta función antes de renderizar chat y antes de enviar al grafo
- [x] **Refactor:** Hacer el tamaño de la ventana configurable (default: 3)

**Prioridad:** 🟡 MEDIA (optimización de contexto)
**Estado:** ✅ 16 tests pasando, ConversationMemory implementada

---

#### **Sprint 14.2: Answer Card y Explicación (UX Core)** ✅ COMPLETADO

**User Story 14.2.1: Answer Card con Respuesta Corta** ✅ COMPLETADO
> **Como** usuario colombiano acostumbrado a WhatsApp,
> **quiero** respuestas cortas y directas primero,
> **para que** pueda entender rápidamente sin leer mucho texto legal.

**Tareas:**
- [x] **Actualizar Prompts:** Modificar `graph/prompts.py`:
  - Prompt de generación debe pedir: "Respuesta corta (3-6 líneas, lenguaje ciudadano)"
  - Separar respuesta corta de explicación detallada
- [x] **Actualizar Estado:** Modificar `RagState` para incluir:
  - `short_answer: str` - Respuesta corta (3-6 líneas)
  - `detailed_explanation: str` - Explicación extendida (opcional)
- [x] **Modificar Nodo Generate:** Actualizar `graph/nodes/generate.py`:
  - Extraer ambas secciones de la respuesta del LLM
  - Poblar ambos campos en el estado
- [x] **Implementación UI:** Modificar `app/streamlit_app.py`:
  - Renderizar respuesta corta en formato destacado con `st.info()`
  - Chips de artículos citados (botones pequeños con íconos)
  - Sección de fuentes completa colapsada por defecto (expander)
- [x] **Refactor:** Componentes reutilizables implementados directamente en streamlit_app

**Prioridad:** 🔴 ALTA (diferenciador clave)
**Estado:** ✅ Implementado, UI actualizada con Answer Card, todos los tests pasando

---

**User Story 14.2.2: Sección "Explicación" Expandible** ✅ COMPLETADO
> **Como** usuario,
> **quiero** poder solicitar más profundidad solo cuando la necesite,
> **para que** pueda controlar la cantidad de información que recibo.

**Tareas:**
- [x] **Actualizar Prompt:** Modificar prompt de generación para incluir sección estructurada:
  - "¿Qué dice el CST?" (1-2 párrafos)
  - "¿Qué significa en la práctica?" (bullets)
  - "Artículos aplicables" (con snippets)
- [x] **Implementación UI:** En `app/streamlit_app.py`:
  - Expander "📖 Explicación detallada" (usando `st.expander`)
  - Mostrar explicación detallada cuando el usuario expande
  - Renderizar en formato estructurado (markdown con headers)
- [x] **Estado en Session:** Estado de expansión manejado por Streamlit automáticamente
- [x] **Refactor:** Implementación directa en streamlit_app.py

**Prioridad:** 🔴 ALTA (profundidad bajo demanda)
**Estado:** ✅ Implementado, sección de explicación expandible funcionando

---

**User Story 14.2.3: Preguntas Guiadas para Mejor Contexto** ✅ COMPLETADO
> **Como** usuario,
> **quiero** que el sistema me sugiera información adicional que puedo dar,
> **para que** obtenga respuestas más precisas sin saber qué preguntar.

**Tareas:**
- [x] **Diseño de Sugerencias:** Crear `graph/context_suggestions.py`:
  - Mapeo de temas → preguntas guiadas
  - Ej. tema "despido" → ["Tipo de contrato", "Tiempo trabajado", "Justa causa?"]
  - 11 temas mapeados con sugerencias específicas
- [x] **Actualizar Estado:** Agregar `context_suggestions: List[str]` a `RagState`
- [x] **Implementación UI:** En `app/streamlit_app.py`:
  - Renderizar sugerencias como botones de acción (máx 3 por fila)
  - Al hacer clic: mostrar tip para reformular pregunta
- [x] **Integración con Nodo Generate:** Sistema de detección de temas implementado
- [x] **Refactor:** Sugerencias dinámicas con detección de temas y fallback genérico
- [x] **Testing:** 19 tests unitarios para context_suggestions

**Prioridad:** 🟡 MEDIA (mejora de RAG)
**Estado:** ✅ Implementado con detección de 11 temas, 19 tests pasando

---

#### **Sprint 14.3: Navegación No Lineal "Rutas" (Feature Avanzada)**

**User Story 14.3.1: Cálculo de Relaciones entre Artículos**
> **Como** desarrollador,
> **quiero** precalcular las relaciones entre artículos del CST,
> **para que** pueda ofrecer navegación basada en conexiones reales.

**Tareas:**
- [ ] **Diseño:** Crear `data_pipeline/build_article_graph.py`:
  - Script que procesa `cst.jsonl` y calcula relaciones
  - Tipos de relaciones:
    1. **Estructural:** Mismo libro/título/capítulo (metadata)
    2. **Referencias explícitas:** Regex para detectar "Art. X", "Artículo X"
    3. **Semántica:** Top-K vecinos por similaridad de embeddings
- [ ] **Test:** Escribir test que verifique:
  - Detección correcta de referencias explícitas
  - Relaciones estructurales correctas
  - Formato del grafo de salida (JSON)
- [ ] **Implementación:**
  - Generar archivo `data/article_relations.json`
  - Formato: `{"CST-ART-64": {"structural": [...], "explicit": [...], "semantic": [...]}}`
- [ ] **Integración:** Cargar grafo en memoria al iniciar aplicación
- [ ] **Refactor:** Optimizar con cache

**Prioridad:** 🟡 MEDIA (base para navegación)

---

**User Story 14.3.2: Vista "Navega la Red" en UI**
> **Como** usuario,
> **quiero** explorar artículos relacionados sin leer linealmente,
> **para que** pueda entender el CST como un mapa de conceptos conectados.

**Tareas:**
- [ ] **Implementación UI:** En `app/streamlit_app.py`:
  - Botón "🗺️ Navega la red" en cada respuesta
  - Al hacer clic: mostrar sección con artículos relacionados
  - Tres subsecciones:
    1. "Mismo capítulo" (relaciones estructurales)
    2. "Referencias explícitas" (artículos mencionados)
    3. "Temas similares" (relaciones semánticas)
- [ ] **Funcionalidad:**
  - Cada artículo es clickable → muestra ficha con snippet
  - Botón "Preguntar sobre este artículo" que pre-llena input
- [ ] **Estado:** Guardar en session_state qué "rutas" están abiertas
- [ ] **Refactor:** Componente `ArticleNetworkView` reutilizable

**Prioridad:** 🟡 MEDIA (exploración avanzada)

---

**User Story 14.3.3: Ficha de Artículo Individual**
> **Como** usuario,
> **quiero** ver información completa de un artículo cuando lo selecciono,
> **para que** pueda entender su contenido y hacer preguntas específicas sobre él.

**Tareas:**
- [ ] **Implementación:** Crear función `render_article_card()` en `app/ui_components.py`:
  - Muestra: número de artículo, título, estructura jerárquica, texto completo
  - Botón "Preguntar sobre este artículo"
  - Links a artículos relacionados
- [ ] **Integración:** Usar en vista "Navega la red" y cuando se hace clic en chips
- [ ] **Estado:** Modal o expander para mostrar ficha
- [ ] **Refactor:** Estilizado con CSS personalizado

**Prioridad:** 🟢 BAJA (pulido)

---

#### **Sprint 14.4: Pulido y Detalles de UX**

**User Story 14.4.1: Sidebar Optimizada**
> **Como** usuario,
> **quiero** controles discretos que no distraigan del chat,
> **para que** pueda enfocarme en mi pregunta.

**Tareas:**
- [ ] **Refactor Sidebar:** Reorganizar `app/streamlit_app.py`:
  - Sección colapsada "⚙️ Configuración Avanzada" con expander
  - Estados visibles pero compactos:
    - "Embeddings (Jina): ✅"
    - "Rerank: ⚠️ Desactivado"
  - API keys dentro de expander
- [ ] **Responsive:** Ocultar sidebar por defecto en móvil
- [ ] **Indicadores:** Mostrar estado de inicialización de componentes

**Prioridad:** 🟢 BAJA (pulido)

---

**User Story 14.4.2: Microcopy Colombiano**
> **Como** usuario colombiano,
> **quiero** lenguaje que se sienta familiar y cercano,
> **para que** confíe en la herramienta y la entienda mejor.

**Tareas:**
- [ ] **Auditoría de Textos:** Revisar todos los textos de UI
- [ ] **Reemplazo:** Cambiar a tono conversacional:
  - "Explicación" → "Te lo explico en sencillo"
  - "Fuentes" → "Revisar artículos"
  - "Configuración" → "Ajustes"
- [ ] **Sugerencias:** Frases como:
  - "Si me dices tu tipo de contrato, te respondo mejor"
  - "¿Quieres que profundice?"
- [ ] **Testing:** Validar con usuarios colombianos

**Prioridad:** 🟢 BAJA (accesibilidad cultural)

---

**User Story 14.4.3: Banner de Privacidad Mejorado**
> **Como** usuario,
> **quiero** ser recordado de no compartir información sensible,
> **para que** proteja mi privacidad.

**Tareas:**
- [ ] **Rediseño:** Banner discreto pero persistente
- [ ] **Texto:** "Privacidad: evita compartir cédula, nombres, empresa o datos sensibles."
- [ ] **Ubicación:** Encima del input de chat
- [ ] **Estilo:** Color amarillo suave, no intrusivo

**Prioridad:** 🟢 BAJA (privacidad)

---

### **Resumen de Fase 14**

**Métricas de Éxito:**
- ✅ Rate limiting funcional (0 sobrecostos)
- ✅ Scope check bloquea ≥90% de preguntas irrelevantes
- ✅ Respuestas cortas ≤6 líneas en promedio
- ✅ Usuarios encuentran ≥1 artículo relacionado útil por consulta
- ✅ Feedback positivo de usuarios en pruebas

**Tiempo Estimado:** 2-3 semanas (4 sprints)

**Dependencias Externas:** Ninguna

**Riesgos:**
- Complejidad de cálculo de relaciones entre artículos (mitigación: empezar con relaciones simples)
- Cambio radical de UI puede confundir usuarios actuales (mitigación: testing incremental)

**Siguiente Fase:** Fase 15 - Implementación de Sistema de Feedback (Fase 11 original)
