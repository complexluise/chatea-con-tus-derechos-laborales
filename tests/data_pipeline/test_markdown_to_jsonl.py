import json
import pytest
from pathlib import Path
from data_pipeline.markdown_to_jsonl import markdown_to_jsonl

def test_markdown_to_jsonl(tmp_path):
    # Create a sample markdown file for the test
    markdown_content = """
# CÓDIGO SUSTANTIVO DEL TRABAJO

## PRIMERA PARTE.
### DERECHO INDIVIDUAL DEL TRABAJO.

#### TITULO PRELIMINAR.
##### PRINCIPIOS GENERALES.

**ARTICULO 1. OBJETO.** La finalidad primordial de este Código es la de lograr la justicia en las relaciones que surgen entre {empleadores} y trabajadores, dentro de un espíritu de coordinación económica y equilibrio social.

**ARTICULO 2. APLICACION TERRITORIAL.** El presente Código rige en todo el territorio de la República para todos sus habitantes, sin consideración a su nacionalidad.

#### TITULO I.
##### CONTRATO INDIVIDUAL DE TRABAJO.

**ARTICULO 22. DEFINICION.** 1. Contrato de trabajo es aquél por el cual una persona natural se obliga a prestar un servicio personal a otra persona, natural o jurídica, bajo la continuada dependencia o subordinación de la segunda y mediante remuneración.
2. Quien presta el servicio se denomina trabajador, quien lo recibe y remunera, {empleador}, y la remuneración, cualquiera que sea su forma, salario.
"""
    md_file = tmp_path / "cst_sample.md"
    md_file.write_text(markdown_content, encoding="utf-8")

    jsonl_file = tmp_path / "cst.jsonl"
    
    # This will fail until markdown_to_jsonl is implemented
    markdown_to_jsonl(md_file, jsonl_file)

    assert jsonl_file.exists()

    with open(jsonl_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    assert len(lines) == 3 # Expecting 3 articles

    # Validate the content of each JSON object
    data1 = json.loads(lines[0])
    assert data1["articulo"] == "1"
    assert data1["texto"].startswith("La finalidad primordial")
    assert data1["estructura"]["TITULO PRELIMINAR."] == "PRINCIPIOS GENERALES."

    data2 = json.loads(lines[1])
    assert data2["articulo"] == "2"
    assert data2["texto"].startswith("El presente Código rige")
    
    data3 = json.loads(lines[2])
    assert data3["articulo"] == "22"
    assert data3["texto"].startswith("1. Contrato de trabajo")
    assert data3["estructura"]["TITULO I."] == "CONTRATO INDIVIDUAL DE TRABAJO."

