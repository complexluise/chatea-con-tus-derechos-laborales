import json
import re
from pathlib import Path
from typing import Dict, Any, List, Tuple
import uuid

from core.models import DocumentChunk
from data_pipeline.preprocessing import preprocess_text

def parse_structure_from_lines(lines: List[str]) -> Dict[str, str]:
    """
    Extracts the hierarchical structure from lines preceding an article
    using a stack-based approach to handle nested markdown headers.
    """
    structure = {}
    stack: List[Tuple[int, str]] = []  # Each item is a tuple of (level, title)
    heading_re = re.compile(r"^(#+)\s+(.*)$")

    for line in lines:
        line = line.strip()
        match = heading_re.match(line)
        if match:
            level = len(match.group(1))
            title = match.group(2).strip()

            # Pop from the stack until the top element is a parent of the current one
            while stack and stack[-1][0] >= level:
                stack.pop()
            
            stack.append((level, title))
            
            # Build the structure from the current stack
            # Pairs are formed by consecutive elements in the stack
            temp_structure = {}
            if len(stack) > 1:
                for i in range(len(stack) - 1):
                    parent_title = stack[i][1]
                    child_title = stack[i+1][1]
                    if parent_title.endswith('.'):
                        temp_structure[parent_title] = child_title
            structure = temp_structure
            
    return structure

def markdown_to_jsonl(md_path: Path, jsonl_path: Path) -> None:
    """
    Converts a markdown file with articles into a JSONL file, where each
    line is a JSON object representing a DocumentChunk.
    """
    raw_text = md_path.read_text(encoding="utf-8")
    preprocessed_text = preprocess_text(raw_text)
    
    # Split the document by articles. Each article starts with "## ARTICULO".
    # The first split will be content before the first article.
    chunks = re.split(r"(?=^##\s+ARTICULO)", preprocessed_text, flags=re.MULTILINE)
    
    articles: List[Dict[str, Any]] = []
    
    # Start from the second element, as the first is header content
    for i in range(1, len(chunks)):
        chunk_content = chunks[i]
        lines = chunk_content.split('\n')
        
        header_line = lines[0]
        body_lines = lines[1:]
        
        # Extract article number and title from the header
        match = re.match(r"^##\s+ARTICULO\s+(\w+)\.?\s*(.*)", header_line, re.IGNORECASE)
        if not match:
            continue
            
        article_num = match.group(1).strip()
        # title = match.group(2).strip()
        
        text = "\n".join(body_lines).strip()

        # To get the structure, we look at the content *before* this chunk
        content_before = chunks[i-1]
        structure = parse_structure_from_lines(content_before.split('\n'))

        # Create the DocumentChunk object
        doc = DocumentChunk(
            id=str(uuid.uuid4()),
            norma="CST",
            articulo=article_num,
            estructura=structure,
            texto=text,
            source={
                "type": "markdown",
                "path": str(md_path.resolve()),
                "filename": md_path.name,
            }
        )
        articles.append(doc.model_dump())

    # Write to JSONL file
    with jsonl_path.open("w", encoding="utf-8") as f:
        for article in articles:
            f.write(json.dumps(article, ensure_ascii=False) + "\n")
