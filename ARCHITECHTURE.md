# ARCHITECTURE.md — PoC RAG CST Colombia (Streamlit + LangGraph + Índice Híbrido)

## 1. Propósito
Este documento describe la arquitectura técnica de la Prueba de Concepto (PoC) para una aplicación que responde preguntas sobre el **Código Sustantivo del Trabajo (CST) de Colombia** mediante un enfoque **RAG (Retrieval-Augmented Generation)**, con:
- **UI:** Streamlit
- **Orquestación:** LangGraph
- **Recuperación:** índice **híbrido** (Vector + BM25)
- **Embeddings:** Jina (API)
- **Reranking:** Cohere Rerank (API) **opcional** (requiere API Key)
- **Requisito clave:** el usuario ingresa sus **API Keys** en la interfaz (no persistidas por defecto)

---

## 2. Objetivos de arquitectura
1. **Respuestas con trazabilidad**: citar artículos y mostrar evidencia recuperada.
2. **Minimizar alucinaciones**: “no responder sin soporte” mediante un *sufficiency gate* y modo estricto.
3. **Extensibilidad**: permitir adicionar normas y fuentes (futuro) sin reescribir el core.
4. **Operación simple PoC**: componentes locales, configuración mínima, fallback robusto.

---

## 3. Alcance (PoC)
### En alcance
- Corpus: CST estructurado por artículo/inciso.
- Pipeline de indexado reproducible.
- Runtime: flujo LangGraph con retrieval híbrido + reranking opcional.
- UI Streamlit: chat, panel de claves, parámetros y fuentes.

### Fuera de alcance
- Asesoría legal personalizada.
- Multi-tenant/auth robusta.
- Cobertura normativa adicional (leyes, jurisprudencia) — plan futuro.

---

## 4. Diagrama de arquitectura (componentes)

```mermaid
flowchart LR
  subgraph Client["Cliente"]
    UI["Streamlit UI<br/>- Chat<br/>- API Keys (Jina/Cohere)<br/>- Settings (alpha,k,estricto)"]
  end

  subgraph App["Aplicación PoC"]
    ORCH["LangGraph Orchestrator<br/>State + Nodes + Edges"]
    GEN["LLM Generator<br/>(respuesta grounded)"]
    GATE["Sufficiency Gate<br/>(evidencia suficiente?)"]
    FMT["Formatter<br/>(respuesta + citas + fuentes)"]
    RET["Hybrid Retriever<br/>(Vector + BM25 + Fusion)"]
    RR["Cohere Reranker (Opcional)"]
  end

  subgraph Index["Índices"]
    VS["Vector Store<br/>(Chroma/Qdrant)"]
    BM["BM25 Index<br/>(local o motor)"]
    DOCS["CST JSONL<br/>(chunks + metadata)"]
  end

  subgraph External["APIs Externas"]
    JINA["Jina Embeddings API"]
    COHERE["Cohere Rerank API"]
  end

  UI -->|query + keys + settings| ORCH
  ORCH --> RET
  RET --> VS
  RET --> BM
  RET -->|candidatos fusionados| ORCH
  ORCH -->|si habilitado y hay key| RR
  RR --> COHERE
  ORCH --> GATE
  GATE -->|ok| GEN
  GEN --> FMT
  FMT --> UI

  DOCS --> VS
  DOCS --> BM
  JINA -->|embeddings| VS
````

---

## 5. Flujo de ejecución (secuencia)

```mermaid
sequenceDiagram
  participant U as Usuario
  participant S as Streamlit
  participant LG as LangGraph
  participant HR as Hybrid Retriever
  participant VS as Vector Store
  participant BM as BM25
  participant CR as Cohere Rerank (opt)
  participant LLM as Generator
  participant UI as Render UI

  U->>S: Ingresa pregunta + (Jina Key) + (Cohere Key opcional)
  S->>LG: run(query, settings, keys)
  LG->>HR: retrieve(normalized_query, alpha, k)
  HR->>VS: vector_search(query, k_vec)
  HR->>BM: bm25_search(query, k_bm25)
  HR->>HR: fusionar resultados (Weighted RRF)
  HR-->>LG: candidates (topN)
  alt rerank habilitado y Cohere Key disponible
    LG->>CR: rerank(query, candidates)
    CR-->>LG: reranked candidates (topK)
  else sin rerank
    LG-->>LG: usar candidates fusionados
  end
  LG->>LG: sufficiency_check(candidates)
  alt evidencia suficiente
    LG->>LLM: generate(answer grounded + citas)
    LLM-->>LG: answer + citations
  else evidencia insuficiente
    LG-->>LG: respuesta "no hay soporte suficiente" + preguntas aclaratorias
  end
  LG->>UI: format(answer, sources)
  UI-->>S: render respuesta + fuentes
  S-->>U: muestra respuesta y evidencia
```

---

## 6. LangGraph: grafo y estado

### 6.1 Estado (State)

El estado es un objeto serializable (dict/dataclass) que fluye entre nodos.

Campos mínimos:

* `user_query: str`
* `normalized_query: str`
* `settings: RetrievalSettings`
* `keys: ApiKeys`
* `candidates: list[RetrievalHit]`
* `final_hits: list[RetrievalHit]`
* `sufficiency: SufficiencyResult`
* `answer: str`
* `citations: list[Citation]`
* `ui_payload: UiPayload`

### 6.2 Grafo (Mermaid)

```mermaid
flowchart TD
  A[NormalizeQuery] --> B[HybridRetrieve]
  B --> C{Rerank enabled<br/>and Cohere key?}
  C -->|Yes| D[CohereRerank]
  C -->|No| E[SufficiencyCheck]
  D --> E[SufficiencyCheck]
  E --> F{Sufficient?}
  F -->|Yes| G[GenerateAnswer]
  F -->|No| H[NoEvidenceResponse]
  G --> I[FormatForUI]
  H --> I[FormatForUI]
```

### 6.3 Nodos (responsabilidades)

* **NormalizeQuery**: limpieza, detección de “Artículo X”, normalización de espacios, (opcional) condensar query.
* **HybridRetrieve**: vector + BM25 + fusión.
* **CohereRerank**: rerank sobre candidatos (fallback a sin rerank si falla).
* **SufficiencyCheck**: decide si hay evidencia mínima para generar.
* **GenerateAnswer**: prompt grounded; extrae citas.
* **NoEvidenceResponse**: respuesta segura (no soporte) + preguntas de aclaración.
* **FormatForUI**: empaqueta respuesta y fuentes (snippets + metadata) para Streamlit.

---

## 7. Índice híbrido (Vector + BM25)

### 7.1 Vector Search

* Embeddings: Jina (modelo configurable).
* Unidad recomendada: **1 artículo** por chunk; si muy largo, split por inciso manteniendo `articulo` en metadata.
* Vector store: Chroma (PoC local) o Qdrant (si se prefiere servicio).

### 7.2 BM25 Search

* Indexación lexical sobre `texto` + campos de encabezado (libro/título/capítulo).
* Implementación PoC:

  * Local (p.ej. `rank-bm25`) o
  * Motor (Elastic/OpenSearch) si ya existe infraestructura.

### 7.3 Fusión (Fusion)

Se recomienda **Weighted Reciprocal Rank Fusion** por robustez:

* Para cada lista (vector y bm25), asignar score por rank: `1 / (k + rank)`.
* Score final: `alpha * score_vector + (1-alpha) * score_bm25`.
* Ordenar descendente y truncar.

Parámetros:

* `alpha ∈ [0,1]` (default 0.6)
* `k_fusion` (constante RRF, default 60)
* `k_vec`, `k_bm25`, `k_final`

---

## 8. Reranking (Cohere) — Opcional

* Se activa si:

  * usuario habilita toggle `use_rerank = true`, y
  * existe `COHERE_API_KEY` en la sesión.

Comportamiento:

* Input: `query` + lista de `candidate_texts`.
* Output: reordenamiento y selección de topK final.
* **Fallback**: si falla la API, log de error (sin exponer key) y continuar con resultados fusionados.

---

## 9. Contratos de interfaces (especificación)

> Nota: se asume implementación en Python. Las siguientes firmas son contratos recomendados (no código definitivo).

### 9.1 Modelos de datos (tipos)

```python
from dataclasses import dataclass
from typing import Optional, Dict, Any, List, Literal

@dataclass(frozen=True)
class ApiKeys:
    jina_api_key: Optional[str] = None
    cohere_api_key: Optional[str] = None

@dataclass(frozen=True)
class RetrievalSettings:
    alpha: float = 0.6               # peso vector vs bm25
    k_vector: int = 20               # candidatos vectoriales
    k_bm25: int = 20                 # candidatos lexicales
    k_fused: int = 30                # pool fusionado antes de rerank
    k_final: int = 8                 # contexto final para LLM
    rrf_k: int = 60                  # constante RRF
    strict_mode: bool = False        # no responde si evidencia insuficiente
    use_rerank: bool = True          # rerank si hay key
    min_docs: int = 2                # mínimo docs “buenos” para generar

@dataclass(frozen=True)
class DocumentChunk:
    id: str                          # CST-ART-64[-INC-1]
    norma: str                       # "CST"
    articulo: str                    # "64"
    estructura: Dict[str, str]       # libro/titulo/capitulo
    texto: str                       # chunk text
    source: Dict[str, str]           # nombre/version/url

@dataclass(frozen=True)
class RetrievalHit:
    chunk: DocumentChunk
    score: float                     # score normalizado o del sistema
    rank: int
    method: Literal["vector", "bm25", "fused", "reranked"]

@dataclass(frozen=True)
class Citation:
    chunk_id: str
    articulo: str
    quote: str                       # snippet corto usado (para UI)
    source_url: Optional[str] = None

@dataclass(frozen=True)
class SufficiencyResult:
    ok: bool
    reason: str
    signals: Dict[str, Any]          # e.g. top_score, num_distinct_articles
```

### 9.2 Interfaces de recuperación

```python
class VectorRetriever:
    def search(self, query: str, k: int) -> List[RetrievalHit]:
        """Devuelve top-k hits basados en similitud vectorial."""

class BM25Retriever:
    def search(self, query: str, k: int) -> List[RetrievalHit]:
        """Devuelve top-k hits basados en ranking lexical BM25."""

class HybridRetriever:
    def retrieve(self, query: str, settings: RetrievalSettings) -> List[RetrievalHit]:
        """
        Ejecuta vector_search + bm25_search y fusiona.
        Devuelve una lista 'fused' (method='fused') de tamaño settings.k_fused.
        """
```

### 9.3 Interfaz de reranking

```python
class Reranker:
    def rerank(self, query: str, candidates: List[RetrievalHit], k_final: int) -> List[RetrievalHit]:
        """
        Rerankea candidatos y retorna top k_final (method='reranked').
        Debe lanzar excepciones controladas o retornar fallback si falla.
        """
```

### 9.4 Interfaz de generación (LLM)

```python
class AnswerGenerator:
    def generate(self, query: str, context_hits: List[RetrievalHit], strict: bool) -> tuple[str, List[Citation]]:
        """
        Genera respuesta grounded.
        Retorna (answer_text, citations).
        Debe garantizar: no inventar artículos, citar evidencia real.
        """
```

### 9.5 Interfaz de sufficiency gate

```python
class SufficiencyChecker:
    def check(self, hits: List[RetrievalHit], settings: RetrievalSettings) -> SufficiencyResult:
        """
        Evalúa si hay suficiente evidencia para generar.
        Señales típicas:
        - num_hits >= min_docs
        - diversidad de artículos
        - score mínimo (si disponible)
        """
```

### 9.6 Interfaz de formateo para UI

```python
@dataclass(frozen=True)
class UiPayload:
    answer_markdown: str
    citations: List[Citation]
    sources: List[DocumentChunk]     # o hits completos

class UiFormatter:
    def format(self, answer: str, citations: List[Citation], hits: List[RetrievalHit]) -> UiPayload:
        """Construye payload para Streamlit (respuesta + fuentes + metadatos)."""
```

### 9.7 Interfaz del Orquestador (LangGraph)

```python
class RagGraph:
    def run(self, user_query: str, settings: RetrievalSettings, keys: ApiKeys, chat_history: Optional[list]=None) -> UiPayload:
        """
        Ejecuta el grafo completo y retorna el UiPayload listo para render.
        """
```

---

## 10. Gestión de API Keys (requisito: usuario las ingresa)

* La UI debe capturar:

  * `JINA_API_KEY` (requerida según el modo de operación; recomendado: indexado offline para reducir dependencia en runtime).
  * `COHERE_API_KEY` (opcional; activa rerank).
* Las keys se almacenan solo en memoria de sesión (`st.session_state`) por defecto.
* Nunca deben imprimirse en logs.
* Los errores de API no deben romper el flujo; se debe degradar a “sin rerank” o “sin embeddings runtime” según corresponda.

---

## 11. Manejo de errores (principios)

1. **Errores recuperables** (Cohere down / key inválida):

   * Registrar evento (sin secretos) + fallback a candidatos fusionados.
2. **Errores de índices** (vector store no disponible):

   * Responder con mensaje de operación incompleta; si BM25 disponible, degradar a lexical-only.
3. **Errores de parsing / datos**:

   * Fallar temprano en pipeline de indexado (no en runtime), con validación.

---

## 12. Observabilidad (PoC)

Registro por solicitud (structured logging):

* `request_id`
* `normalized_query`
* `settings` (sin keys)
* `num_vector_hits`, `num_bm25_hits`, `num_fused_hits`, `num_final_hits`
* `rerank_applied: bool`
* `sufficiency.ok`, `sufficiency.reason`
* artículos top citados (`[64, 62, ...]`)

---

## 13. Estructura recomendada del repositorio

```
repo/
  app/
    streamlit_app.py
    ui_components.py
  graph/
    rag_graph.py
    nodes/
      normalize.py
      retrieve_hybrid.py
      rerank.py
      sufficiency.py
      generate.py
      format_ui.py
  retrieval/
    vector_store.py
    bm25.py
    fusion.py
  data_pipeline/
    ingest_cst.py
    chunking.py
    build_bm25.py
    build_vector_index.py
    validate_corpus.py
  data/
    cst.jsonl
  configs/
    default.yaml
  docs/
    ARCHITECTURE.md
```

---

## 14. Decisiones de arquitectura (ADRs resumidas)

### ADR-001 — RAG con índice híbrido (vector + BM25)

**Decisión:** Implementar recuperación híbrida y fusión por Weighted RRF.
**Motivación:** En texto legal, BM25 captura términos exactos (“indemnización”, “artículo 64”) y vector captura semántica (“terminación sin justa causa”).
**Consecuencias:** Mayor complejidad y necesidad de calibrar `alpha`, pero mejor recall/precision en PoC.

### ADR-002 — Chunking por artículo como unidad primaria

**Decisión:** 1 chunk = 1 artículo; si es largo, subdividir en incisos manteniendo metadata del artículo.
**Motivación:** Facilita citas correctas y evita mezclar fundamentos.
**Consecuencias:** Puede reducir contexto global; se compensa con `k_final` y rerank.

### ADR-003 — Embeddings via Jina (API)

**Decisión:** Jina como proveedor de embeddings.
**Motivación:** Consistencia, calidad y facilidad de integración.
**Consecuencias:** Dependencia de API Key y disponibilidad. Recomendación: indexado offline cuando sea posible.

### ADR-004 — Reranking con Cohere como optimización opcional

**Decisión:** Cohere Rerank opcional controlado por toggle y presencia de API Key.
**Motivación:** Mejora significativamente la precisión del top-k en escenarios legales; mantener PoC operable sin key.
**Consecuencias:** Dos rutas de ejecución; se requiere fallback y UX clara.

### ADR-005 — Orquestación con LangGraph (estado explícito + gates)

**Decisión:** Usar LangGraph para controlar flujo, suficiencia y fallback.
**Motivación:** En legal, se requiere control determinista (no solo “chain”).
**Consecuencias:** Mayor estructura inicial, pero habilita extensión multi-corpus y evaluación.

### ADR-006 — “Sufficiency Gate” como control anti-alucinación

**Decisión:** No generar respuesta si no hay evidencia suficiente; en modo estricto, bloquear generación.
**Motivación:** Reduce riesgo de información errónea.
**Consecuencias:** Más “no encontrado”; se mitiga con prompts de clarificación y mejores índices.

---

## 15. Reglas de respuesta (grounding y citas)

* El generador debe:

  * Responder solo con evidencia recuperada.
  * Citar artículos: “(CST, Art. X)”.
  * Si no hay evidencia, decirlo y solicitar contexto.
* Mostrar disclaimer: “Información general, no asesoría legal.”

---

## 16. Parámetros por defecto recomendados (PoC)

* `alpha = 0.6`
* `k_vector = 20`
* `k_bm25 = 20`
* `k_fused = 30`
* `k_final = 8`
* `use_rerank = true` (si hay key)
* `strict_mode = false` (habilitable en UI)

---

## 17. Trabajo futuro (no bloqueante)

* Router multi-corpus (CST + Ley 50 + Ley 789 + jurisprudencia).
* Evaluación automática (dataset + métricas) integrada en CI.
* Persistencia segura de configuración/keys (opcional) y despliegue multiusuario.
