# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a RAG (Retrieval-Augmented Generation) application for answering questions about Colombia's Código Sustantivo del Trabajo (CST - Labor Code). The system uses a hybrid retrieval approach (Vector + BM25) orchestrated through LangGraph to provide grounded, cited responses.

**Key Architecture Principles:**
- **Test-Driven Development:** Write tests first, then implementation, then refactor
- **Grounded Responses:** All answers must cite specific articles from the CST
- **Anti-Hallucination:** "Sufficiency gate" prevents responses without adequate evidence
- **Hybrid Retrieval:** Combines semantic (vector) and lexical (BM25) search

## Development Commands

### Environment Setup
```bash
# Project uses uv for dependency management
uv sync

# Activate virtual environment
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows
```

### Running Tests
```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_integration.py

# Run with verbose output
uv run pytest -v
```

### Code Quality
```bash
# Run pre-commit hooks on specific file before committing
uv run pre-commit run <file>

# Run all pre-commit hooks
uv run pre-commit run --all-files
```

### Data Pipeline
```bash
# Convert markdown CST to JSONL format
python -m data_pipeline.markdown_to_jsonl

# Ingest CST data and build indices
python -m data_pipeline.ingest_cst
```

### API Keys
Set these in `.env` file:
- `GOOGLE_API_KEY` - For Gemini LLM
- `JINA_API_KEY` - For embeddings (jina-embeddings-v3)
- `COHERE_API_KEY` - Optional, for reranking

**Environment Variable Loading:**
The system uses Pydantic Settings with the following priority (highest to lowest):
1. System environment variables (always take precedence)
2. Variables from `.env` file (used as fallback)
3. Default values (None for all API keys)

This means:
- For local development: Copy `.env.example` to `.env` and configure your keys
- For production/deployment: Set environment variables in your hosting platform (Railway, Render, etc.)
- Environment variables will override `.env` values, allowing flexible configuration per environment

## Architecture

### Core Components

**1. Data Models (`core/models.py`)**
All data contracts use Pydantic for validation:
- `ApiKeys` - API key management with environment variable loading
- `RetrievalSettings` - Configurable retrieval parameters (alpha, k values, thresholds)
- `DocumentChunk` - Individual CST article/section with metadata
- `RetrievalHit` - Search result with score, rank, and method
- `Citation` - Article reference with quote snippet
- `SufficiencyResult` - Evidence quality assessment

**2. Hybrid Retrieval System (`retrieval/`)**
Three-tier retrieval strategy:
- `BM25Retriever` - Lexical search using rank-bm25
- `VectorRetriever` - Semantic search using Jina embeddings + FAISS
  - **Persistence:** FAISS index is saved/loaded from disk to avoid recomputing embeddings
  - Model: `jina-embeddings-v3`
- `HybridRetriever` - Fusion using Weighted Reciprocal Rank Fusion (RRF)
  - Alpha parameter (0-1) controls vector vs BM25 weight
  - Default alpha: 0.6 (favors semantic search)

**3. LangGraph Orchestration (`graph/`)**
State-driven workflow with conditional edges:
- `RagState` - Shared state across all nodes
- **Flow:** normalize → scope_check → retrieve → rerank → sufficiency_check → [generate | end]
- **Sufficiency Gate:** Blocks generation if evidence is insufficient
- Nodes in `graph/nodes/`:
  - `normalization.py` - Query cleaning and standardization
  - `scope_check.py` - Validates question is CST-related
  - `retrieval.py` - Calls hybrid retriever
  - `rerank.py` - Optional Cohere reranking (uses `rerank-multilingual-v3.0`)
  - `sufficiency.py` - Evaluates evidence quality
  - `generate.py` - LLM generation with grounding prompts

**4. Data Pipeline (`data_pipeline/`)**
- `markdown_to_jsonl.py` - Parses CST markdown into structured JSONL
  - Extracts article numbers, hierarchical structure (libro/título/capítulo)
  - Each article becomes a DocumentChunk
- `ingest_cst.py` - Loads JSONL and builds search indices
- `preprocessing.py` - Text normalization utilities

### Key Design Patterns

**Retrieval Method Tracking:**
Each `RetrievalHit` has a `method` field: "vector", "bm25", "fused", or "reranked" to track its origin.

**FAISS Persistence:**
`VectorRetriever` accepts `faiss_index_path` parameter:
- If index exists at path, loads it (fast startup)
- If not, builds from corpus and saves to path
- Uses `allow_dangerous_deserialization=True` (local use only)

**Frozen Immutability:**
Most Pydantic models should use `frozen=True` where specified in ARCHITECHTURE.md.

**API Key Validation:**
`ApiKeys` model has validator that converts empty strings to None to prevent API errors.

## Testing Strategy

**Test Structure:**
- Unit tests in `tests/` mirror source structure
- `tests/test_integration.py` - End-to-end RAG flow with real LLM
- Fixtures for reusable components (corpus, retrievers)

**Integration Tests:**
- Load real CST data from `data/cst_sample.md`
- Use temporary FAISS index path via `tmp_path_factory`
- Verify full graph execution with sufficiency checks and citation extraction

**Running Single Test:**
```bash
pytest tests/retrieval/test_bm25.py::TestBM25Retriever::test_search_returns_hits
```

## Important Implementation Notes

**When Adding New Retrievers:**
1. Implement `search(query: str, k: int) -> List[RetrievalHit]`
2. Set appropriate `method` value in returned hits
3. Write unit tests with mock corpus first (TDD)

**When Modifying LangGraph Nodes:**
- Node functions receive and return `RagState` (typed dict)
- Update `graph/state.py` if adding new state fields
- Update conditional routing logic in `rag_graph.py` if needed
- Test graph compilation and state transitions

**When Working with FAISS:**
- Always provide `faiss_index_path` in tests using `tmp_path_factory`
- Index is stored as `faiss_index_path / "index.faiss"`
- Cleanup is automatic for temporary paths

**Citation Extraction:**
The LLM must return citations in format: "(CST, Art. X)" for parsing to work correctly.

## Code Organization Philosophy

**Separation of Concerns:**
- `core/` - Pure data models, no business logic
- `retrieval/` - Search implementations, no LLM calls
- `graph/` - Orchestration only, delegates to specialized modules
- `data_pipeline/` - Offline processing, separate from runtime

**Dependency Direction:**
- Models (core) ← Retrieval ← Graph ← App
- No circular dependencies
- Graph nodes import from retrieval, not vice versa

## Development Workflow (TDD)

For each new feature:
1. Write failing test that defines expected behavior
2. Implement minimal code to pass test
3. Refactor while keeping tests green
4. Update integration tests if needed

See `PLAN.md` for detailed sprint breakdown following this methodology.

## Common Gotchas

**1. Line Endings:**
Git will show CRLF warnings on Windows. This is expected and can be ignored for this project.

**2. FAISS Deserialization:**
Using `allow_dangerous_deserialization=True` is acceptable for this PoC as indices are locally generated. Do not use with untrusted index files.

**3. Empty API Keys:**
The `ApiKeys` validator converts empty strings to None. Always check `if api_keys.jina_api_key:` before use.

**4. Sufficiency Check:**
If all tests pass but integration fails with "insufficient documents", check:
- `min_docs` threshold in `RetrievalSettings`
- Score thresholds in `sufficiency_checker`
- Actual hit scores from retrievers

**5. UUID vs Sequential IDs:**
`DocumentChunk.id` uses UUID v4. For article-based IDs like "CST-ART-64", store in metadata or use a different field.

## Project Context Files

- `ARCHITECHTURE.md` - Detailed technical architecture and contracts
- `PRD.md` - Product requirements and user stories
- `PLAN.md` - Implementation plan with TDD sprints (current phase tracking)
- `pyproject.toml` - Dependencies managed via uv

# Memory hints
