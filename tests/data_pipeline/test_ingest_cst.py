import json
import pytest
from core.models import DocumentChunk


def test_document_chunk_from_jsonl_file(tmp_path):
    # Create a temporary cst.jsonl file for the test
    test_jsonl_content = '{"id": "CST-ART-64", "norma": "CST", "articulo": "64", "estructura": {"libro": "primero", "titulo": "I", "capitulo": "IV"}, "texto": "Contrato de trabajo a término indefinido. El contrato de trabajo a término indefinido es el que se pacta por tiempo indeterminado.", "source": {"nombre": "CST", "version": "1.0", "url": "http://www.secretariasenado.gov.co/senado/basedoc/codigo_sustantivo_trabajo_pr001.html"}}'
    jsonl_path = tmp_path / "cst.jsonl"
    jsonl_path.write_text(test_jsonl_content, encoding="utf-8")

    # This import will fail until data_pipeline/ingest_cst.py exists and has load_cst_chunks
    from data_pipeline.ingest_cst import load_cst_chunks

    chunks = load_cst_chunks(jsonl_path)

    assert len(chunks) == 1
    chunk = chunks[0]

    # Assertions to verify correct instantiation
    assert chunk.id == "CST-ART-64"
    assert chunk.norma == "CST"
    assert chunk.articulo == "64"
    assert chunk.estructura == {"libro": "primero", "titulo": "I", "capitulo": "IV"}
    assert (
        chunk.texto
        == "Contrato de trabajo a término indefinido. El contrato de trabajo a término indefinido es el que se pacta por tiempo indeterminado."
    )
    assert chunk.source == {
        "nombre": "CST",
        "version": "1.0",
        "url": "http://www.secretariasenado.gov.co/senado/basedoc/codigo_sustantivo_trabajo_pr001.html",
    }
