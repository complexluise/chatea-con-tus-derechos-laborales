from typing import List, Dict
from core.models import DocumentChunk, RetrievalHit, RetrievalSettings
from retrieval.bm25 import BM25Retriever
from retrieval.vector_store import VectorRetriever


class HybridRetriever:
    def __init__(
        self,
        bm25_retriever: BM25Retriever,
        vector_retriever: VectorRetriever,
        corpus: List[DocumentChunk],
    ):
        self.bm25_retriever = bm25_retriever
        self.vector_retriever = vector_retriever
        self.corpus = (
            corpus  # TODO: Corpus esa siendo sobreutilizado para inicializar objetos
        )

    def retrieve(self, query: str, settings: RetrievalSettings) -> List[RetrievalHit]:
        bm25_hits = self.bm25_retriever.search(query, k=settings.k_bm25)
        vector_hits = self.vector_retriever.search(query, k=settings.k_vector)

        # Weighted Reciprocal Rank Fusion
        fused_scores: Dict[str, float] = {}

        # Process BM25 hits
        for hit in bm25_hits:
            chunk_id = hit.chunk.id
            if chunk_id not in fused_scores:
                fused_scores[chunk_id] = 0.0
            fused_scores[chunk_id] += (1.0 - settings.alpha) * (
                1.0 / (settings.rrf_k + hit.rank)
            )

        # Process Vector hits
        for hit in vector_hits:
            chunk_id = hit.chunk.id
            if chunk_id not in fused_scores:
                fused_scores[chunk_id] = 0.0
            fused_scores[chunk_id] += settings.alpha * (
                1.0 / (settings.rrf_k + hit.rank)
            )

        # Sort by fused score
        sorted_chunk_ids = sorted(
            fused_scores.items(), key=lambda item: item[1], reverse=True
        )

        # Create fused RetrievalHit objects
        fused_hits = []
        chunk_map = {chunk.id: chunk for chunk in self.corpus}
        for rank, (chunk_id, score) in enumerate(sorted_chunk_ids[: settings.k_fused]):
            chunk = chunk_map.get(chunk_id)
            if chunk:
                fused_hits.append(
                    RetrievalHit(
                        chunk=chunk, score=score, rank=rank + 1, method="fused"
                    )
                )

        return fused_hits
