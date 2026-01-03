import argparse
from pathlib import Path
from data_pipeline.markdown_to_jsonl import markdown_to_jsonl

def main():
    """
    Main function to run the data ingestion pipeline.
    """
    parser = argparse.ArgumentParser(
        description="Convert the CST markdown file to a JSONL file."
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

    print(f"Converting {args.md_path} to {args.jsonl_path}...")
    markdown_to_jsonl(args.md_path, args.jsonl_path)
    print("Conversion complete.")

if __name__ == "__main__":
    main()