import argparse
from pathlib import Path
from typing import List
import json
from core.models import DocumentChunk
from data_pipeline.markdown_to_jsonl import markdown_to_jsonl


def load_cst_chunks(jsonl_path: Path) -> List[DocumentChunk]:
    """
    Loads DocumentChunk objects from a JSONL file.

    Args:
        jsonl_path: Path to the JSONL file.

    Returns:
        A list of validated DocumentChunk objects.
    """
    chunks = []
    with jsonl_path.open("r", encoding="utf-8") as f:
        for line in f:
            data = json.loads(line)
            chunks.append(DocumentChunk.model_validate(data))
    return chunks


def run_ingestion_pipeline(md_path: Path, jsonl_path: Path) -> List[DocumentChunk]:
    """
    Orchestrates the full data ingestion pipeline:
    1. Converts markdown file to JSONL.
    2. Loads the JSONL file into a list of DocumentChunk objects.
    """
    print(f"Converting {md_path} to {jsonl_path}...")
    markdown_to_jsonl(md_path, jsonl_path)
    print("Conversion complete.")

    print(f"Loading chunks from {jsonl_path}...")
    chunks = load_cst_chunks(jsonl_path)
    print(f"Loaded {len(chunks)} chunks.")

    return chunks


def main():
    """
    Main function to run the data ingestion pipeline via CLI.
    """
    parser = argparse.ArgumentParser(
        description="Run the full data ingestion pipeline for the CST."
    )
    parser.add_argument(
        "--md-path",
        type=Path,
        default="data/codigo_sustantivo_del_trabajo.md",
        help="Path to the input markdown file.",
    )
    parser.add_argument(
        "--jsonl-path",
        type=Path,
        default="data/cst.jsonl",
        help="Path to the output JSONL file.",
    )
    args = parser.parse_args()

    run_ingestion_pipeline(md_path=args.md_path, jsonl_path=args.jsonl_path)


if __name__ == "__main__":
    main()
