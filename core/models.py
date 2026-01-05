from typing import Optional, Dict, Any, List, Literal
from pydantic import BaseModel, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class ApiKeys(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore"
    )  # Allow extra fields in .env

    google_api_key: Optional[str] = None
    jina_api_key: Optional[str] = None
    cohere_api_key: Optional[str] = None

    @field_validator("google_api_key", "jina_api_key", "cohere_api_key", mode="before")
    @classmethod
    def empty_string_to_none(cls, v):
        if isinstance(v, str) and v == "":
            return None
        return v


class RetrievalSettings(BaseModel):
    alpha: float = 0.6
    k_vector: int = 20
    k_bm25: int = 20
    k_fused: int = 30
    k_final: int = 8
    rrf_k: int = 60
    strict_mode: bool = False
    use_rerank: bool = True
    min_docs: int = 2


class DocumentChunk(BaseModel):
    id: str
    norma: str
    articulo: str
    estructura: Dict[str, str]
    texto: str
    source: Dict[str, str]


class RetrievalHit(BaseModel):
    chunk: DocumentChunk
    score: float
    rank: int
    method: Literal["vector", "bm25", "fused", "reranked"]


class Citation(BaseModel):
    chunk_id: str
    articulo: str
    quote: str
    source_url: Optional[str] = None


class SufficiencyResult(BaseModel):
    ok: bool
    reason: str
    signals: Dict[str, Any]


class UiPayload(BaseModel):
    answer_markdown: str
    citations: List[Citation]
    sources: List[RetrievalHit]
