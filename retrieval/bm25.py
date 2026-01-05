from typing import List
from rank_bm25 import BM25Okapi
from core.models import DocumentChunk, RetrievalHit


class BM25Retriever:
    def __init__(self, corpus: List[DocumentChunk]):
        self.corpus = corpus
        self.texts = [chunk.texto for chunk in corpus]
        self.bm25 = BM25Okapi([text.split(" ") for text in self.texts])

    def search(self, query: str, k: int) -> List[RetrievalHit]:
        tokenized_query = query.split(" ")
        doc_scores = self.bm25.get_scores(tokenized_query)

        # Combine scores with original chunks and sort
        scored_chunks = []
        for i, score in enumerate(doc_scores):
            if score > 0:  # Only consider chunks with a positive score
                scored_chunks.append((score, self.corpus[i]))

        scored_chunks.sort(key=lambda x: x[0], reverse=True)

        # Create RetrievalHit objects
        hits = []
        for rank, (score, chunk) in enumerate(scored_chunks[:k]):
            hits.append(
                RetrievalHit(
                    chunk=chunk, score=float(score), rank=rank + 1, method="bm25"
                )
            )

        return hits
