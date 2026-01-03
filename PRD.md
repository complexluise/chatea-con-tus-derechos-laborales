## PRD — PoC RAG “Derechos Laborales (CST Colombia)” con Streamlit + LangGraph + Índice Híbrido

### 1. Resumen ejecutivo

Se construirá una aplicación web en **Streamlit** que permita a usuarios consultar el **Código Sustantivo del Trabajo (CST) de Colombia** mediante preguntas en lenguaje natural. La aplicación implementará un enfoque **RAG (Retrieval-Augmented Generation)** con **índice híbrido** (vectorial + lexical/BM25) y orquestación mediante **LangGraph** para garantizar respuestas fundamentadas, citadas y con control de suficiencia de evidencia.
Los **embeddings** se generarán con **Jina**. El **reranking** se realizará con **Cohere Rerank** y será **opcional**, condicionado a que el usuario provea una **API Key** en la UI.

---

### 2. Objetivos

**Objetivo principal**

* Permitir a usuarios entender sus derechos laborales consultando el CST, obteniendo respuestas claras con **citas a artículos** y **fragmentos de evidencia**.

**Objetivos secundarios**

* Minimizar alucinaciones mediante un flujo “grounded”: si no hay evidencia suficiente, declarar limitación y pedir contexto.
* Diseñar una base extensible para incluir más normas y fuentes en el futuro.

---

### 3. No-objetivos (fuera de alcance en PoC)

* Asesoría legal personalizada o dictámenes jurídicos.
* Cobertura normativa completa más allá del CST (se planifica para fases futuras).
* Extracción automática de documentos del usuario (archivos, contratos, etc.).
* Autenticación multiusuario y gestión de cuentas (PoC puede ser single-user local o con sesión básica).

---

### 4. Usuarios y casos de uso

**Usuarios objetivo**

* Trabajadores y empleadores sin formación jurídica.
* Estudiantes de derecho / RR.HH. (caso adicional).

**Casos de uso prioritarios**

1. Preguntar sobre un tema (p. ej., jornada laboral, terminación, vacaciones).
2. Preguntar por un artículo específico (“¿Qué dice el Artículo 64?”).
3. Solicitar explicación simple + pasos orientativos (no asesoría).
4. Revisar evidencia: ver fragmentos y artículos citados.
5. Cuando no hay suficiente evidencia: recibir “no encontrado” con sugerencia de reformulación/clarificación.

---

### 5. Supuestos y dependencias

* Se dispone de una versión consolidada y confiable del CST (texto estructurado o parseable).
* La PoC operará con acceso a:

  * **Jina Embeddings** vía API Key (requerida para generar embeddings en runtime o en el proceso de indexado).
  * **Cohere Rerank** vía API Key (opcional).
* El usuario ingresará sus API Keys en la UI (sin almacenamiento persistente por defecto).
* Para el índice híbrido se requiere un componente lexical: BM25 (implementación local o motor).

---

### 6. Alcance funcional (requisitos funcionales)

#### RF-1 Interfaz de consulta (Streamlit)

* Chat UI para preguntas y respuestas.
* Entrada de texto del usuario.
* Controles laterales:

  * Campo para **Jina API Key** (requerida para ciertas operaciones; ver RF-9).
  * Campo para **Cohere API Key** (opcional).
  * Toggle: “Usar rerank (si hay API Key)”.
  * Parámetros: `top_k`, peso híbrido (`alpha`), “modo estricto” (solo responde si hay evidencia suficiente).
* Sección “Fuentes” por respuesta:

  * Lista de artículos citados con snippet.
  * Botón/expansor para ver texto completo del chunk.
  * Metadatos: artículo, sección (Libro/Título/Capítulo), fuente.

#### RF-2 Procesamiento de consulta (LangGraph)

* Cada pregunta dispara un flujo LangGraph con nodos:

  1. Normalización de consulta.
  2. Enrutamiento a “CST” (en PoC siempre CST, pero se conserva nodo para extensibilidad).
  3. Retrieval híbrido.
  4. (Opcional) Reranking con Cohere.
  5. Chequeo de suficiencia.
  6. Generación de respuesta con citas.
  7. Formateo para UI.

#### RF-3 Retrieval híbrido (vector + lexical)

* Ejecutar:

  * **Vector search** sobre embeddings Jina en un vector store.
  * **Lexical search (BM25)** sobre el texto del CST.
* Combinar resultados con un **fusionador** (p. ej., Weighted Reciprocal Rank Fusion o suma normalizada) controlado por `alpha`:

  * `alpha` cercano a 1 favorece vector; cercano a 0 favorece BM25.

#### RF-4 Reranking opcional (Cohere)

* Si el usuario activó rerank y proporcionó Cohere API Key:

  * Ejecutar Cohere Rerank sobre el conjunto candidato (p. ej., top 20 híbrido) y obtener top N final.
* Si no hay API Key o falla la llamada:

  * Continuar sin reranking (fallback silencioso con aviso discreto en UI/log).

#### RF-5 Respuesta grounded con citas

* El modelo debe:

  * Responder usando únicamente el contexto recuperado.
  * Incluir citas explícitas: “(CST, Art. X)”.
  * Evitar inventar artículos o numeraciones.
  * Presentar una estructura recomendada:

    * Respuesta breve
    * Artículos relevantes (citas)
    * Explicación en lenguaje simple
    * Preguntas de aclaración (si aplica)

#### RF-6 Chequeo de suficiencia de evidencia

* Antes de generar, evaluar:

  * Relevancia de top docs (scores o rerank score).
  * Cobertura: mínimo 1–2 artículos con alta relevancia.
* Si insuficiente:

  * Responder: “No encuentro soporte suficiente en el CST indexado para afirmar eso” + sugerir cómo reformular o pedir datos (tipo de contrato, antigüedad, causal, etc.).
* En “modo estricto”: no generar respuestas especulativas.

#### RF-7 Manejo de preguntas fuera de alcance

* Si la pregunta requiere información no contenida en el CST (p. ej., jurisprudencia, decretos, leyes adicionales):

  * Indicar limitación y proponer qué norma/fuente faltaría (sin inventar).
  * Sugerir incluir otras fuentes en versiones futuras.

#### RF-8 Historial y contexto conversacional

* Mantener historial en `st.session_state`.
* La recuperación puede:

  * Usar solo la pregunta actual (por defecto).
  * Opcional: construir una “consulta condensada” con historial (configurable).

#### RF-9 Gestión de API Keys (usuario debe ingresar)

* La UI debe permitir al usuario ingresar:

  * Jina API Key (requerida si el sistema necesita generar embeddings o ejecutar reescrituras dependientes de esa API).
  * Cohere API Key (opcional).
* Por defecto:

  * No persistir keys en disco.
  * Guardarlas solo en memoria de sesión (session_state) mientras dura la sesión.
* Mostrar estado claro:

  * “Jina Key: configurada/no configurada”
  * “Cohere Key: configurada/no configurada; rerank activo/inactivo”

> Nota: Para evitar fricción, se recomienda que el **indexado** (embeddings) se haga offline por el desarrollador. Aun así, el PRD mantiene el requisito de “usuario coloca API Key” como condición del alcance actual.

---

### 7. Requisitos no funcionales (NFR)

#### NFR-1 Calidad y trazabilidad

* Cada respuesta debe incluir al menos 1 cita cuando haya evidencia.
* El panel de fuentes debe permitir verificar el contenido citado.

#### NFR-2 Rendimiento (PoC)

* Tiempo objetivo por consulta:

  * Sin rerank: < 5–8 s (dependiendo del LLM).
  * Con rerank: < 8–12 s.
* El retrieval híbrido y reranking deben ejecutarse de forma determinista (sin reintentos agresivos).

#### NFR-3 Seguridad y privacidad

* No almacenar API Keys en logs.
* No enviar el historial completo a servicios externos si no es necesario (minimizar exposición).
* Disclaimers legales visibles.

#### NFR-4 Observabilidad (PoC)

* Logging estructurado por request:

  * Query normalizada
  * Top docs (ids/artículos) recuperados
  * Indicador rerank aplicado (sí/no)
  * Decisión de suficiencia (sí/no)

#### NFR-5 Extensibilidad

* Separar pipeline de ingestión/indexado del runtime de la app.
* Metadata consistente para soportar nuevas fuentes.

---

### 8. Datos y pipeline de indexado

#### 8.1 Formato canonical (JSONL)

Cada línea representa un chunk (ideal: 1 artículo, o artículo+inciso):

* `id`: `CST-ART-64` o `CST-ART-64-INC-1`
* `norma`: `"CST"`
* `articulo`: `"64"`
* `estructura`: `{ "libro": "...", "titulo": "...", "capitulo": "..." }`
* `texto`: `"..."` (chunk)
* `source`: `{ "nombre": "...", "version": "...", "url": "..." }`

#### 8.2 Chunking

* Primario: por artículo.
* Si es muy largo: por inciso/parágrafo sin perder metadata del artículo.

#### 8.3 Índices

* Vector store:

  * Contiene embeddings Jina por chunk, con metadata.
* Lexical:

  * BM25 index sobre `texto` + campos de encabezado/estructura.

#### 8.4 Versionado

* Guardar `source.version` y fecha de construcción del índice.
* Mostrar versión en UI (footer o sidebar).

---

### 9. Arquitectura de la solución

#### 9.1 Componentes

* **Streamlit App**
* **LangGraph Orchestrator**
* **Hybrid Retriever**

  * Vector retriever (Jina embeddings + vector store)
  * BM25 retriever (lexical)
  * Fusion module
* **Optional Reranker**

  * Cohere Rerank
* **LLM Generator**

  * Modelo generativo (configurable)

#### 9.2 Flujo LangGraph (estado mínimo)

Estado:

* `user_query`, `normalized_query`
* `use_rerank`, `has_cohere_key`
* `vector_hits`, `bm25_hits`, `fused_hits`
* `final_hits`
* `sufficiency`
* `answer`, `citations`

Nodos:

1. NormalizeQuery
2. HybridRetrieve
3. ConditionalRerank (si `use_rerank && has_cohere_key`)
4. SufficiencyCheck
5. GenerateAnswer
6. FormatResponse

---

### 10. UX/UI: especificación

**Pantalla principal**

* Chat en el centro.
* Respuesta con:

  * Texto principal
  * Sección “Artículos citados”
  * “Fuentes” en acordeón con snippets

**Sidebar**

* Campo Jina API Key (password input)
* Campo Cohere API Key (password input)
* Toggle “Usar reranking (Cohere)”
* Slider top_k (por defecto 8)
* Slider alpha híbrido (por defecto 0.6)
* Toggle “Modo estricto”
* Indicador de estado del índice (versión y fecha)

**Mensajes de error UX**

* Falta Jina Key (si se requiere para operar en ese modo): mensaje claro y acción sugerida.
* Cohere Key ausente: “Reranking desactivado. Puede continuar sin rerank.”

---

### 11. Reglas de respuesta (política de contenido)

* Siempre incluir un disclaimer: “Información general, no asesoría legal”.
* No inventar artículos, numeraciones, ni citas.
* Si no hay evidencia suficiente, decirlo explícitamente y pedir contexto.
* Evitar recomendaciones peligrosas (p. ej., “renuncie ya”); en su lugar: “considere consultar …”.

---

### 12. Criterios de aceptación (Definition of Done)

#### Funcionalidad

* [ ] El usuario puede preguntar y recibir respuesta con citas cuando hay soporte.
* [ ] Se muestran fuentes: snippets y artículos.
* [ ] Retrieval híbrido activo y configurable (alpha).
* [ ] Reranking funciona cuando hay Cohere API Key; si no, se omite sin romper el flujo.
* [ ] Modo estricto impide respuestas sin evidencia suficiente.
* [ ] El sistema maneja “no encontrado” de forma útil (sugerencias y clarificación).

#### Calidad

* [ ] En un set de 20 preguntas internas, al menos 80% de respuestas incluyen citas correctas cuando corresponde.
* [ ] 0 casos de artículos inventados en el set de prueba.
* [ ] Latencia promedio sin rerank dentro del objetivo PoC (según entorno).

#### Seguridad/privacidad

* [ ] No se registran API Keys en logs.
* [ ] API Keys se mantienen solo en sesión (por defecto).

---

### 13. Métricas PoC

* Tasa de respuestas con cita (%).
* Tasa de “insuficiente evidencia” (%).
* Precisión manual de citas (muestreo).
* Latencia p50/p90 por modo (con/sin rerank).
* Feedback del usuario (thumbs up/down + comentario opcional).

---

### 14. Riesgos y mitigaciones

1. **Fuente CST desactualizada o mal parseada**

   * Mitigación: versionado explícito, validación de estructura por artículos.
2. **Reranking dependiente de API Key**

   * Mitigación: fallback robusto + UI clara.
3. **Alucinaciones del LLM**

   * Mitigación: sufficiency gate + modo estricto + prompt con “no inventar”.
4. **Recall bajo en consultas lexicales**

   * Mitigación: híbrido + query rewrite opcional (futuro).

---

### 15. Roadmap (post-PoC)

* Agregar leyes complementarias y jurisprudencia (multi-corpus + router).
* Evaluación automática (RAGAS u otro) y conjunto de test versionado.
* Mejorar “consulta condensada” multi-turn.
* Persistencia segura de keys (opcional) y despliegue multiusuario.

---

## Anexos técnicos (decisiones recomendadas)

* **Vector store PoC:** Chroma (local) o Qdrant (si quieres servicio).
* **BM25 PoC:** implementación local (rank-bm25) o Elastic/OpenSearch si ya existe.
* **Fusión híbrida:** Weighted RRF (robusta y simple para PoC).
* **Candidatos para rerank:** top 20–30 del híbrido, rerank a top 8–12.

---

Si quieres, como siguiente entrega inmediata puedo producir:

1. la **especificación de contratos de interfaces** (clases/funciones: retriever híbrido, reranker, nodos LangGraph), y
2. un **backlog en formato épicas/historias** con estimación relativa y prioridades para ejecutar el PoC en sprints cortos.
