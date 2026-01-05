import os
from typing import List, Dict, Optional
from pathlib import Path
from langchain_community.embeddings import JinaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import (
    Document as LCDocument,
)  # Alias to avoid conflict with DocumentChunk
from core.models import DocumentChunk, RetrievalHit


class VectorRetriever:
    def __init__(
        self,
        corpus: List[DocumentChunk],
        jina_api_key: str,
        faiss_index_path: Optional[Path] = None,
        model_name: str = "jina-embeddings-v3",
    ):
        self.corpus = corpus
        self.jina_api_key = jina_api_key
        self.faiss_index_path = faiss_index_path

        # Ensure Jina embeddings v3 is used
        self.embedding_model = JinaEmbeddings(
            jina_api_key=self.jina_api_key, model_name=model_name
        )

        self.faiss_index_file: Optional[Path] = None
        if self.faiss_index_path:
            # Assuming faiss_index_path is a directory, construct the full path to the .faiss file
            self.faiss_index_file = self.faiss_index_path / "index.faiss"

        if self.faiss_index_file and self.faiss_index_file.exists():
            print(f"Loading FAISS index from {self.faiss_index_file}...")
            self.vector_store = FAISS.load_local(
                str(self.faiss_index_path),
                self.embedding_model,
                allow_dangerous_deserialization=True,
            )
            print("FAISS index loaded.")
        else:
            print("Building FAISS index...")
            lc_documents = []
            for chunk in corpus:
                lc_documents.append(
                    LCDocument(
                        page_content=chunk.texto,
                        metadata={
                            "id": chunk.id,
                            "norma": chunk.norma,
                            "articulo": chunk.articulo,
                            "estructura": chunk.estructura,
                            "source_name": chunk.source.get("nombre", ""),
                            "source_version": chunk.source.get("version", ""),
                            "source_url": chunk.source.get("url", ""),
                        },
                    )
                )

            self.vector_store = FAISS.from_documents(lc_documents, self.embedding_model)
            if self.faiss_index_file:
                print(f"Saving FAISS index to {self.faiss_index_file}...")
                self.vector_store.save_local(str(self.faiss_index_path))
                print("FAISS index saved.")
            print("FAISS index built.")

    def add_documents(self, documents_to_add: List[DocumentChunk]) -> None:
        """
        Adds a list of DocumentChunk objects to the existing FAISS vector store.
        """
        if not documents_to_add:
            return

        lc_documents_to_add = []
        for chunk in documents_to_add:
            lc_documents_to_add.append(
                LCDocument(
                    page_content=chunk.texto,
                    metadata={
                        "id": chunk.id,
                        "norma": chunk.norma,
                        "articulo": chunk.articulo,
                        "estructura": chunk.estructura,
                        "source_name": chunk.source.get("nombre", ""),
                        "source_version": chunk.source.get("version", ""),
                        "source_url": chunk.source.get("url", ""),
                    },
                )
            )
        print(f"Adding {len(lc_documents_to_add)} documents to FAISS index...")
        self.vector_store.add_documents(lc_documents_to_add)
        print("Documents added.")

    def search(self, query: str, k: int) -> List[RetrievalHit]:
        docs_with_scores = self.vector_store.similarity_search_with_score(query, k=k)

        hits = []
        for rank, (lc_doc, score) in enumerate(docs_with_scores):
            chunk = DocumentChunk(
                id=lc_doc.metadata["id"],
                norma=lc_doc.metadata["norma"],
                articulo=lc_doc.metadata["articulo"],
                estructura=lc_doc.metadata["estructura"],
                texto=lc_doc.page_content,
                source={
                    "nombre": lc_doc.metadata.get("source_name", ""),
                    "version": lc_doc.metadata.get("source_version", ""),
                    "url": lc_doc.metadata.get("source_url", ""),
                },
            )
            hits.append(
                RetrievalHit(
                    chunk=chunk, score=float(score), rank=rank + 1, method="vector"
                )
            )

        return hits
