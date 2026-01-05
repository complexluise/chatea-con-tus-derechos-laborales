import pytest
from core.models import DocumentChunk, RetrievalHit
from retrieval.bm25 import BM25Retriever


def test_bm25_retriever_search():
    # Sample DocumentChunks for testing
    chunk1 = DocumentChunk(
        id="CST-ART-1",
        norma="CST",
        articulo="1",
        estructura={},
        texto="Objeto del Código. El presente Código regula las relaciones de derecho individual del Trabajo de carácter particular y las de derecho colectivo del Trabajo, oficiales y particulares.",
        source={},
    )
    chunk2 = DocumentChunk(
        id="CST-ART-2",
        norma="CST",
        articulo="2",
        estructura={},
        texto="Aplicación territorial. El presente Código rige en todo el territorio de la República de Colombia, para todos sus habitantes, sin consideración a su nacionalidad.",
        source={},
    )
    chunk3 = DocumentChunk(
        id="CST-ART-3",
        norma="CST",
        articulo="3",
        estructura={},
        texto="Orden público. Las disposiciones de este Código son de orden público, y en consecuencia, los derechos y obligaciones que él consagra producen efecto general inmediato.",
        source={},
    )

    corpus = [chunk1, chunk2, chunk3]
    retriever = BM25Retriever(corpus=corpus)

    # Test case 1: search for a term present in one chunk
    query1 = "territorio Colombia"
    hits1 = retriever.search(query1, k=1)
    assert len(hits1) == 1
    assert hits1[0].chunk.id == "CST-ART-2"
    assert hits1[0].method == "bm25"

    # Test case 2: search for a term present in multiple chunks, expect ranked results
    query2 = "Código"
    hits2 = retriever.search(query2, k=3)
    assert len(hits2) == 3
    # The exact order might vary based on BM25 implementation, but all should be present
    assert {hit.chunk.id for hit in hits2} == {"CST-ART-1", "CST-ART-2", "CST-ART-3"}
    for hit in hits2:
        assert hit.method == "bm25"

    # Test case 3: search for a term not present
    query3 = "inexistente"
    hits3 = retriever.search(query3, k=1)
    assert len(hits3) == 0
