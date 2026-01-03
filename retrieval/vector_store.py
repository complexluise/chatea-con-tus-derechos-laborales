import os
from typing import List
from langchain_community.embeddings import JinaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document as LCDocument # Alias to avoid conflict with DocumentChunk
from core.models import DocumentChunk, RetrievalHit

class VectorRetriever:
    def __init__(self, corpus: List[DocumentChunk], jina_api_key: str, model_name: str = "jina-embeddings-v2-base-es"):
        self.corpus = corpus
        self.jina_api_key = jina_api_key

        # Initialize Jina Embeddings
        self.embedding_model = JinaEmbeddings(
            jina_api_key=self.jina_api_key,
            model_name=model_name
        )

        # Convert DocumentChunk to LangChain Document
        lc_documents = []
        for chunk in corpus:
            lc_documents.append(LCDocument(
                page_content=chunk.texto,
                metadata={
                    "id": chunk.id,
                    "norma": chunk.norma,
                    "articulo": chunk.articulo,
                    "estructura": chunk.estructura,
                    "source_name": chunk.source.get("nombre"),
                    "source_version": chunk.source.get("version"),
                    "source_url": chunk.source.get("url")
                }
            ))
        
        # Create FAISS vector store
        self.vector_store = FAISS.from_documents(lc_documents, self.embedding_model)

    def search(self, query: str, k: int) -> List[RetrievalHit]:
        # Perform similarity search with score
        docs_with_scores = self.vector_store.similarity_search_with_score(query, k=k)

        hits = []
        for rank, (lc_doc, score) in enumerate(docs_with_scores):
            # Reconstruct DocumentChunk from LangChain Document metadata
            chunk = DocumentChunk(
                id=lc_doc.metadata["id"],
                norma=lc_doc.metadata["norma"],
                articulo=lc_doc.metadata["articulo"],
                estructura=lc_doc.metadata["estructura"],
                texto=lc_doc.page_content,
                source={
                    "nombre": lc_doc.metadata["source_name"],
                    "version": lc_doc.metadata["source_version"],
                    "url": lc_doc.metadata["source_url"]
                }
            )
            hits.append(RetrievalHit(chunk=chunk, score=float(score), rank=rank + 1, method="vector"))

        return hits