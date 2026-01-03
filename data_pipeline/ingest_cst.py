import json
from typing import List
from pathlib import Path
from core.models import DocumentChunk

def load_cst_chunks(file_path: Path) -> List[DocumentChunk]:
    chunks = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            data = json.loads(line)
            chunks.append(DocumentChunk(**data))
    return chunks
